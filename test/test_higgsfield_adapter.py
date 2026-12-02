"""Unit tests for cli/higgsfield.py without network access."""

from __future__ import annotations

import json

import pytest

from cli.core import CapabilityError, ClientConfig
from cli.higgsfield import Higgsfield

# Match the existing adapter test conventions.
# pylint: disable=duplicate-code,redefined-outer-name


class FakeHttpResponse:
    def __init__(self, data, status=200):
        self.status = status
        self.data = json.dumps(data).encode() if not isinstance(data, bytes) else data
        self.headers = {}


class FakePool:
    def __init__(self):
        self.calls = []
        self.status_responses = []

    def request(self, method, url, body=None, headers=None, preload_content=True):
        del preload_content
        self.calls.append({"method": method, "url": url, "body": body, "headers": headers or {}})
        if url.endswith("/generate-upload-url"):
            return FakeHttpResponse(
                {
                    "public_url": "https://cdn.example/input.jpg",
                    "upload_url": "https://storage.example/presigned",
                    "upload_headers": {"Content-Type": "image/jpeg"},
                }
            )
        if url == "https://storage.example/presigned":
            return FakeHttpResponse(b"", status=200)
        if method == "POST" and "/cancel" not in url:
            return FakeHttpResponse({"request_id": "req-123", "status": "queued"}, status=202)
        if method == "POST":
            return FakeHttpResponse(b"", status=202)
        if self.status_responses:
            return FakeHttpResponse(self.status_responses.pop(0))
        return FakeHttpResponse(
            {
                "request_id": "req-123",
                "status": "completed",
                "status_url": "https://api.higgsfield.ai/requests/req-123/status",
                "cancel_url": "https://api.higgsfield.ai/requests/req-123/cancel",
                "images": [{"url": "https://cdn.example/output.png"}],
            }
        )


@pytest.fixture
def make(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)

    def _make():
        adapter = Higgsfield(
            api_key="key-id:key-secret",
            config=ClientConfig(max_attempts=1, poll_interval=0),
        )
        pool = FakePool()
        monkeypatch.setattr(adapter.resources, "pool", pool)
        return adapter, pool

    return _make


def _body(call):
    return json.loads(call["body"])


def test_sync_image_generation_polls_and_normalizes_output(make):
    adapter, pool = make()
    pool.status_responses = [
        {"request_id": "req-123", "status": "in_progress"},
        {
            "request_id": "req-123",
            "status": "completed",
            "status_url": "https://api.higgsfield.ai/requests/req-123/status",
            "cancel_url": "https://api.higgsfield.ai/requests/req-123/cancel",
            "images": [{"url": "https://cdn.example/final.png"}],
        },
    ]

    response = adapter.submit(
        "higgsfield-ai/soul/v2/standard",
        prompt="A red fox on a snowy ridge",
        workflow="t2i",
    )

    assert response.status == "completed"
    assert response.media_url == "https://cdn.example/final.png"
    assert pool.calls[0]["url"] == "https://api.higgsfield.ai/higgsfield-ai/soul/v2/standard"
    assert pool.calls[0]["headers"]["Authorization"] == "Key key-id:key-secret"
    assert pool.calls[0]["headers"]["Idempotency-Key"]
    assert _body(pool.calls[0]) == {"prompt": "A red fox on a snowy ridge"}


def test_async_reference_video_uses_webhook_and_image_url(make, tmp_path):
    adapter, pool = make()
    image_path = tmp_path / "input.jpg"
    image_path.write_bytes(b"jpeg-data")

    response = adapter.submit_async(
        "alibaba/wan-3.0/reference-to-video",
        webhook="https://example.test/higgsfield-callback?source=test",
        prompt="A coastline at sunset",
        image=image_path,
        workflow="r2v",
        duration=5,
        resolution="720p",
    )

    assert response.status == "queued"
    upload_url, upload, generation = pool.calls
    assert upload_url["url"] == "https://api.higgsfield.ai/files/generate-upload-url"
    assert _body(upload_url) == {"content_type": "image/jpeg"}
    assert upload["method"] == "PUT"
    assert upload["headers"] == {"Content-Type": "image/jpeg"}
    assert generation["url"].startswith(
        "https://api.higgsfield.ai/alibaba/wan-3.0/reference-to-video?"
    )
    assert "hf_webhook=https%3A%2F%2Fexample.test%2Fhiggsfield-callback%3Fsource%3Dtest" in generation["url"]
    assert _body(generation) == {
        "prompt": "A coastline at sunset",
        "duration": 5,
        "resolution": "720p",
        "image_urls": ["https://cdn.example/input.jpg"],
    }


def test_cancel_and_invalid_workflow(make):
    adapter, pool = make()

    response = adapter.cancel("req-123")

    assert response.status == "cancelled"
    assert pool.calls[0]["method"] == "POST"
    assert pool.calls[0]["url"] == "https://api.higgsfield.ai/requests/req-123/cancel"
    with pytest.raises(CapabilityError, match="requires an image"):
        adapter.submit(
            "alibaba/wan-3.0/reference-to-video",
            "A prompt",
            workflow="r2v",
        )
