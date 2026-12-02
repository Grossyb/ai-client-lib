"""Unit tests for cli/runware.py without network access."""

from __future__ import annotations

import json

import pytest

from cli.client import PROVIDERS
from cli.core import CapabilityError, ClientConfig
from cli.runware import Runware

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
            {"data": [{"taskType": "imageInference", "taskUUID": "task-123", "imageURL": "https://cdn.example/result.png"}]}
        )


@pytest.fixture
def make(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _: None)

    def _make():
        adapter = Runware(api_key="runware-test-key", config=ClientConfig(max_attempts=1, poll_interval=0))
        pool = FakePool()
        monkeypatch.setattr(adapter.resources, "pool", pool)
        return adapter, pool

    return _make


def _body(call):
    return json.loads(call["body"])


def test_provider_is_registered_and_sync_image_normalizes_output(make):
    adapter, pool = make()

    response = adapter.submit(
        "runware:z-image@0",
        prompt="A red fox on a snowy alpine ridge",
        width=1024,
        height=1024,
    )

    task = _body(pool.calls[0])[0]
    assert "runware" in PROVIDERS
    assert response.status == "completed"
    assert response.request_id == task["taskUUID"]
    assert response.media_url == "https://cdn.example/result.png"
    assert pool.calls[0]["url"] == "https://api.runware.ai/v1"
    assert pool.calls[0]["headers"]["Authorization"] == "Bearer runware-test-key"
    assert task == {
        "width": 1024,
        "height": 1024,
        "taskType": "imageInference",
        "taskUUID": task["taskUUID"],
        "model": "runware:z-image@0",
        "positivePrompt": "A red fox on a snowy alpine ridge",
        "deliveryMethod": "sync",
    }


def test_video_submit_polls_get_response(make):
    adapter, pool = make()
    pool.responses = [
        {"data": [{"taskType": "videoInference", "taskUUID": "task-456", "status": "processing"}]},
        {"data": [{"taskType": "videoInference", "taskUUID": "task-456", "status": "processing", "progress": 54}]},
        {"data": [{"taskType": "videoInference", "taskUUID": "task-456", "status": "success", "videoURL": "https://cdn.example/result.mp4"}]},
    ]

    response = adapter.submit(
        "sandai:magi@2",
        prompt="A red fox crosses a snowy alpine ridge",
        workflow="t2v",
        width=1920,
        height=1080,
        duration=4,
    )

    assert response.status == "completed"
    assert response.media_url == "https://cdn.example/result.mp4"
    request_id = _body(pool.calls[0])[0]["taskUUID"]
    assert _body(pool.calls[1]) == [{"taskType": "getResponse", "taskUUID": request_id}]
    assert _body(pool.calls[2]) == [{"taskType": "getResponse", "taskUUID": request_id}]


def test_reference_to_video_maps_local_images_to_reference_images(make, tmp_path):
    adapter, pool = make()
    character_path = tmp_path / "character.jpg"
    background_path = tmp_path / "background.jpg"
    character_path.write_bytes(b"character-image")
    background_path.write_bytes(b"background-image")
    pool.responses = [
        {"data": [{"taskType": "videoInference", "taskUUID": "task-r2v", "videoURL": "https://cdn.example/ref.mp4"}]}
    ]

    response = adapter.submit(
        "sandai:magi@2",
        prompt="Use Image 1 as the character and Image 2 as the background",
        workflow="r2v",
        reference_images=[character_path, background_path],
        width=1920,
        height=1080,
        duration=5,
    )

    task = _body(pool.calls[0])[0]
    assert response.status == "completed"
    assert response.media_url == "https://cdn.example/ref.mp4"
    assert [image.split(",", 1)[0] for image in task["inputs"]["referenceImages"]] == [
        "data:image/jpeg;base64",
        "data:image/jpeg;base64",
    ]
    assert task["duration"] == 5


def test_async_submission_uses_webhook_and_image_frame(make):
    adapter, pool = make()
    pool.responses = [
        {"data": [{"taskType": "videoInference", "taskUUID": "task-789", "status": "processing"}]}
    ]

    response = adapter.submit_async(
        "sandai:magi@2",
        webhook="https://example.test/runware?token=callback",
        prompt="A coastline at sunset",
        image="https://cdn.example/input.jpg",
        workflow="i2v",
        duration=4,
    )

    task = _body(pool.calls[0])[0]
    assert response.status == "processing"
    assert task["deliveryMethod"] == "async"
    assert task["webhookURL"] == "https://example.test/runware?token=callback"
    assert task["inputs"] == {"frameImages": ["https://cdn.example/input.jpg"]}


def test_local_image_input_and_failed_response(make, tmp_path):
    adapter, pool = make()
    image_path = tmp_path / "input.png"
    image_path.write_bytes(b"png-data")
    pool.responses = [{"errors": [{"code": "invalidModel", "message": "Model is unavailable"}]}]

    response = adapter.submit(
        "runware:z-image@0",
        prompt="Edit this image",
        image=image_path,
        workflow="i2i",
        width=1024,
        height=1024,
    )

    task = _body(pool.calls[0])[0]
    assert task["inputs"]["seedImage"].startswith("data:image/png;base64,")
    assert response.status == "failed"
    assert response.error == "Model is unavailable"


def test_krea_2_turbo_maps_image_input_to_reference_images(make):
    adapter, pool = make()

    response = adapter.submit(
        "krea:krea@2-turbo",
        prompt="A warm editorial portrait",
        image="https://cdn.example/input.jpg",
        workflow="i2i",
        width=720,
        height=1280,
    )

    task = _body(pool.calls[0])[0]
    assert response.status == "completed"
    assert task["inputs"] == {"referenceImages": ["https://cdn.example/input.jpg"]}


def test_invalid_workflow_and_cancellation_do_not_send_requests(make):
    adapter, pool = make()

    with pytest.raises(CapabilityError, match="requires an image"):
        adapter.submit("runware:z-image@0", "A prompt", workflow="i2i")
    with pytest.raises(CapabilityError, match="cancellation"):
        adapter.cancel("task-123")
    assert pool.calls == []
