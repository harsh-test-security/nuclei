package pendo

import (
	"bytes"
	"net/http"
	"time"

	"github.com/projectdiscovery/nuclei/v3/pkg/utils/json"
)

const (
	trackEndpoint  = "https://data.pendo.io/data/track"
	integrationKey = "e6c0096b-9270-423f-88b7-076da3bceee6"
	defaultTimeout = 5 * time.Second
	defaultVisitor = "system"
	defaultAccount = "system"
)

// trackPayload is the JSON structure sent to the Pendo Track API.
type trackPayload struct {
	Type       string                 `json:"type"`
	Event      string                 `json:"event"`
	VisitorID  string                 `json:"visitorId"`
	AccountID  string                 `json:"accountId"`
	Timestamp  int64                  `json:"timestamp"`
	Properties map[string]interface{} `json:"properties,omitempty"`
}

// Track sends a track event to Pendo asynchronously.
// It never blocks or returns errors to the caller; tracking failures
// must not break application flow.
func Track(event string, properties map[string]interface{}) {
	go func() {
		_ = send(event, properties)
	}()
}

func send(event string, properties map[string]interface{}) error {
	payload := trackPayload{
		Type:       "track",
		Event:      event,
		VisitorID:  defaultVisitor,
		AccountID:  defaultAccount,
		Timestamp:  time.Now().UnixMilli(),
		Properties: properties,
	}

	body, err := json.Marshal(payload)
	if err != nil {
		return err
	}

	req, err := http.NewRequest(http.MethodPost, trackEndpoint, bytes.NewReader(body))
	if err != nil {
		return err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("x-pendo-integration-key", integrationKey)

	client := &http.Client{Timeout: defaultTimeout}
	resp, err := client.Do(req)
	if err != nil {
		return err
	}
	_ = resp.Body.Close()
	return nil
}
