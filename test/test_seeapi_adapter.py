"""Unit tests for cli/seeapi.py without network access."""

from __future__ import annotations

import json

import pytest

from cli.client import PROVIDERS
from cli.core import CapabilityError, ClientConfig
from cli.seeapi import SeeAPI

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
        self.responses = []

    def request(self, method, url, body=None, headers=None, preload_content=True):
        del preload_content
        self.calls.append({"method": method, "url": url, "body": body, "headers": headers or {}})
        if self.responses:
            return FakeHttpResponse(self.responses.pop(0))
        return FakeHttpResponse(
            {"generation": {"id": "task-123", "status": "processing"}}, status=202
        )


@pytest.fixture
def make(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)

    def _make():
        adapter = SeeAPI(
            api_key="seeapi-test-key",
            config=ClientConfig(max_attempts=1, poll_interval=0),
        )
        pool = FakePool()
        monkeypatch.setattr(adapter.resources, "pool", pool)
        return adapter, pool

    return _make


def _body(call):
    return json.loads(call["body"])


def test_provider_is_registered_and_sync_image_generation_polls(make):
    adapter, pool = make()
    pool.responses = [
        {"generation": {"id": "task-123", "status": "processing"}},
        {
            "generation": {
                "id": "task-123",
                "status": "succeeded",
                "result": {"assets": [{"type": "image", "url": "https://cdn.example/result.png"}]},
            }
        },
    ]

    response = adapter.submit(
        "z-image-turbo",
        prompt="A red fox on a snowy alpine ridge",
        aspect_ratio="16:9",
    )

    assert "seeapi" in PROVIDERS
    assert response.status == "completed"
    assert response.request_id == "task-123"
    assert response.media_url == "https://cdn.example/result.png"
    assert pool.calls[0]["url"] == "https://api.seeapi.com/v1/generations"
    assert pool.calls[0]["headers"]["Authorization"] == "Bearer seeapi-test-key"
    assert pool.calls[0]["headers"]["Idempotency-Key"]
    assert _body(pool.calls[0]) == {
        "model": "z-image-turbo",
        "endpoint": "text-to-image",
        "provider": "seeapi",
        "input": {
            "prompt": "A red fox on a snowy alpine ridge",
            "aspect_ratio": "16:9",
        },
    }
    assert pool.calls[1]["method"] == "GET"
    assert pool.calls[1]["url"] == "https://api.seeapi.com/v1/generations/task-123"


def test_flux_image_edit_uses_reference_images(make):
    adapter, pool = make()
    pool.responses = [
        {
            "generation": {
                "id": "task-edit",
                "status": "succeeded",
                "result": {"assets": [{"type": "image", "url": "https://cdn.example/edited.png"}]},
            }
        }
    ]

    response = adapter.submit(
        "flux-3-klein",
        prompt="Change the teapot to matte blue",
        image="https://cdn.example/input.png",
        workflow="i2i",
        width=1024,
        height=1024,
    )

    assert response.status == "completed"
    assert _body(pool.calls[0])["endpoint"] == "image-edit"
    assert _body(pool.calls[0])["input"] == {
        "prompt": "Change the teapot to matte blue",
        "width": 1024,
        "height": 1024,
        "input_images": ["https://cdn.example/input.png"],
    }


@pytest.mark.parametrize(
    ("model", "expected_endpoint", "video_field"),
    [
        ("wan-3-0", "reference-to-video", "reference_video_urls"),
        ("magi-2", "reference-to-video", "reference_video"),
    ],
)
def test_reference_to_video_accepts_public_image_and_video(
    make, model, expected_endpoint, video_field
):
    adapter, pool = make()
    pool.responses = [
        {
            "generation": {
                "id": "task-video",
                "status": "succeeded",
                "result": {"assets": [{"type": "video", "url": "https://cdn.example/result.mp4"}]},
            }
        }
    ]

    adapter.submit(
        model,
        prompt="Animate the scene using the references",
        image="https://cdn.example/character.png",
        video="https://cdn.example/motion.mp4",
        workflow="r2v",
        duration_seconds=5,
    )

    body = _body(pool.calls[0])
    assert body["endpoint"] == expected_endpoint
    assert body["input"]["reference_images"] == ["https://cdn.example/character.png"]
    expected_video = (
        ["https://cdn.example/motion.mp4"]
        if video_field.endswith("_urls")
        else "https://cdn.example/motion.mp4"
    )
    assert body["input"][video_field] == expected_video


def test_async_submission_uses_callback_and_custom_idempotency_key(make):
    adapter, pool = make()

    response = adapter.submit_async(
        "magi-2",
        webhook="https://example.test/seeapi-callback",
        prompt="A lighthouse at dusk",
        duration_seconds=5,
        idempotency_key="request-42",
    )

    assert response.status == "processing"
    assert response.request_id == "task-123"
    assert _body(pool.calls[0])["endpoint"] == "text-to-video"
    assert _body(pool.calls[0])["callback_url"] == "https://example.test/seeapi-callback"
    assert pool.calls[0]["headers"]["Idempotency-Key"] == "request-42"


def test_status_maps_failed_task_and_exposes_provider_error(make):
    adapter, pool = make()
    pool.responses = [
        {
            "generation": {
                "id": "task-failed",
                "status": "failed",
                "error": {"message": "Input image was rejected"},
            }
        }
    ]

    response = adapter.status("task-failed")

    assert response.status == "failed"
    assert response.error == "Input image was rejected"
    assert pool.calls[0]["url"] == "https://api.seeapi.com/v1/generations/task-failed"


def test_local_media_and_cancellation_are_rejected_without_requests(make, tmp_path):
    adapter, pool = make()
    image_path = tmp_path / "input.png"
    image_path.write_bytes(b"png-data")

    with pytest.raises(CapabilityError, match="publicly accessible"):
        adapter.submit("flux-3-klein", "Edit this image", image=image_path, workflow="i2i")
    with pytest.raises(CapabilityError, match="cancellation"):
        adapter.cancel("task-123")
    with pytest.raises(CapabilityError, match="requires at least one reference"):
        adapter.submit("magi-2", "Animate a scene", workflow="r2v")
    assert pool.calls == []
