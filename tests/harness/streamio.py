"""TCP connect helper for the nuclei test harness.

Provides a small, dependency-free API for opening raw TCP connections,
sending/receiving bytes, and a CLI entry point for one-shot exchanges.

Public API
----------
connect(host, port, timeout)  -> socket.socket
send(sock, data)              -> int           (bytes sent)
recv(sock, size)              -> bytes
recv_until(sock, sentinel)    -> bytes
exchange(host, port, payload) -> bytes         (connect, send, recv, close)
"""

from __future__ import annotations

import socket
import sys

_DEFAULT_TIMEOUT: float = 5.0
_DEFAULT_RECV_SIZE: int = 4096


# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------


def connect(
    host: str,
    port: int,
    timeout: float = _DEFAULT_TIMEOUT,
) -> socket.socket:
    """Open a TCP connection to *host*:*port* and return the socket.

    The socket has *timeout* seconds set so that send/recv calls do not
    block indefinitely.  The caller is responsible for closing it.

    Raises:
        OSError: if the connection cannot be established.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, port))
    except OSError:
        sock.close()
        raise
    return sock


def send(sock: socket.socket, data: bytes | str) -> int:
    """Send *data* over *sock*, encoding str as UTF-8 if needed.

    Uses sendall so the full payload is always written.
    Returns the number of bytes sent.
    """
    if isinstance(data, str):
        data = data.encode()
    sock.sendall(data)
    return len(data)


def recv(sock: socket.socket, size: int = _DEFAULT_RECV_SIZE) -> bytes:
    """Receive up to *size* bytes from *sock*."""
    return sock.recv(size)


def recv_until(
    sock: socket.socket,
    sentinel: bytes,
    max_bytes: int = 65536,
) -> bytes:
    """Receive bytes from *sock* until *sentinel* appears or *max_bytes* are read.

    Returns all accumulated bytes including the sentinel (if found).
    Stops early on a closed connection.
    """
    buf = b""
    while len(buf) < max_bytes:
        chunk = sock.recv(_DEFAULT_RECV_SIZE)
        if not chunk:
            break
        buf += chunk
        if sentinel in buf:
            break
    return buf


def exchange(
    host: str,
    port: int,
    payload: bytes | str = b"",
    *,
    timeout: float = _DEFAULT_TIMEOUT,
    recv_size: int = _DEFAULT_RECV_SIZE,
) -> bytes:
    """Connect to *host*:*port*, optionally send *payload*, and return the response.

    Opens a connection, sends an optional payload, reads one response buffer,
    and closes the connection before returning.
    """
    with connect(host, port, timeout) as sock:
        if payload:
            send(sock, payload)
        return sock.recv(recv_size)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def _main(argv: list[str] | None = None) -> int:
    """Connect to a host:port, send an optional payload, and print the response.

    Usage:
        streamio.py <host> <port> [payload]

    Exits 0 on success, 1 on connection/IO error, 2 on bad arguments.
    The raw response bytes are written to stdout; errors go to stderr.
    """
    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 2:
        print(f"usage: {sys.argv[0]} <host> <port> [payload]", file=sys.stderr)
        return 2

    host = args[0]
    try:
        port = int(args[1])
    except ValueError:
        print(f"error: port must be an integer, got {args[1]!r}", file=sys.stderr)
        return 1

    payload: bytes = args[2].encode() if len(args) > 2 else b""

    try:
        response = exchange(host, port, payload)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    sys.stdout.buffer.write(response)
    return 0


if __name__ == "__main__":
    sys.exit(_main())
