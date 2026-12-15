"""Tests for model-specific Fal video input fields."""

# pylint: disable=protected-access

import pytest

from cli.fal import Fal


@pytest.mark.parametrize(
    "model",
    [
        "kling/v4.5-preview/image-to-video",
        "fal-ai/kling/v4.5-preview/image-to-video",
    ],
)
def test_kling_45_preview_maps_image_to_start_image_url(model):
    payload = Fal._payload(model, "animate the frame", "https://example.com/start.jpg", None, {})

    assert payload == {
        "prompt": "animate the frame",
        "start_image_url": "https://example.com/start.jpg",
    }


def test_other_video_models_keep_image_url():
    payload = Fal._payload("fal-ai/model/image-to-video", "animate", "https://example.com/start.jpg", None, {})

    assert payload["image_url"] == "https://example.com/start.jpg"
    assert "start_image_url" not in payload
