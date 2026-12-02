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


def test_multiple_reference_images_are_uploaded_and_forwarded(monkeypatch):
    client = Kie(api_key="test-key")
    monkeypatch.setattr(
        client,
        "_upload_file",
        lambda path, _correlation_id, _api_key: f"https://files.example/{path.rsplit('/', maxsplit=1)[-1]}",
    )
    try:
        images, video = client._prepare_media(  # pylint: disable=protected-access
            ["reference-one.jpg", "reference-two.png"],
            None,
            "correlation-123",
            "pinned-key",
        )
        body = client._body(  # pylint: disable=protected-access
            "pixverse-v6/image-to-video",
            "Animate these references",
            images,
            video,
            "i2v",
            {"duration": 5},
        )
    finally:
        client.close()

    assert body["input"]["image_urls"] == [
        "https://files.example/reference-one.jpg",
        "https://files.example/reference-two.png",
    ]


def test_wan_3_video_uses_reference_image_urls():
    body = Kie._body(  # pylint: disable=protected-access
        "wan/3-0-video",
        "Animate Image1 and Image2",
        ["https://files.example/one.jpg", "https://files.example/two.jpg"],
        None,
        "i2v",
        {"duration": 5},
    )

    assert body["input"]["reference_image_urls"] == [
        "https://files.example/one.jpg",
        "https://files.example/two.jpg",
    ]
    assert "image_urls" not in body["input"]
