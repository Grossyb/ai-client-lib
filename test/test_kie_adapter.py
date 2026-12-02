"""Unit tests for cli/kie.py without network access."""

from __future__ import annotations

from cli.kie import Kie


def test_poll_passes_pinned_api_key_as_keyword(monkeypatch):
    client = Kie(api_key="default-key")
    record = client.resources.stats.start("submit")
    request_args = {}

    def fake_request(method, path, correlation_id, body=None, api_key=None, operation="submit"):
        request_args.update(
            method=method,
            path=path,
            correlation_id=correlation_id,
            body=body,
            api_key=api_key,
            operation=operation,
        )
        return {"status": "completed"}

    monkeypatch.setattr(client, "_request", fake_request)
    monkeypatch.setattr(client, "_status", lambda _: "completed")
    monkeypatch.setattr(client, "_normalize", lambda response, *_args, **_kwargs: response)

    try:
        result = client._poll("task-id", record.correlation_id, "pinned-key")  # pylint: disable=protected-access
    finally:
        client.close()

    assert result == {"status": "completed"}
    assert request_args == {
        "method": "GET",
        "path": "/api/v1/jobs/recordInfo?taskId=task-id",
        "correlation_id": record.correlation_id,
        "body": None,
        "api_key": "pinned-key",
        "operation": "status",
    }
