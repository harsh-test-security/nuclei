"""Low-level TCP helpers for the integration test harness."""

import socket


def connect(host: str, port: int) -> socket.socket:
    """Open a TCP connection to *host*:*port* and return the connected socket.

    The socket is configured with:
    - a 5-second connect timeout (cleared after the connection is established
      so subsequent reads/writes are blocking by default)
    - TCP_NODELAY to disable Nagle's algorithm

    Raises ``OSError`` (or a subclass such as ``ConnectionRefusedError``,
    ``TimeoutError``) on any failure; nothing is swallowed.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.settimeout(5)
        sock.connect((host, port))
        sock.settimeout(None)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except Exception:
        sock.close()
        raise
    return sock
