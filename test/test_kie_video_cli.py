"""Tests for the standalone KIE video CLI."""

# pylint: disable=protected-access

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

CLI_SPEC = importlib.util.spec_from_file_location("kie_video_cli", Path(__file__).with_name("test-kie-video.py"))
assert CLI_SPEC is not None and CLI_SPEC.loader is not None
CLI = importlib.util.module_from_spec(CLI_SPEC)
sys.modules[CLI_SPEC.name] = CLI
CLI_SPEC.loader.exec_module(CLI)


@pytest.mark.parametrize(
    ("options", "prompt_file_content", "expected_prompt", "expected"),
    [
        ([], None, "A test", ("720p", "16:9")),
        (
            ["--resolution", "1080p", "--ar", "auto", "--image", "https://example.test/one.jpg",
             "--image", "https://example.test/two.jpg"],
            "A prompt\nfrom a file\n",
            "A prompt\nfrom a file\n",
            ("1080p", "auto"),
        ),
    ],
)
def test_prompt_and_video_options_are_forwarded(
    monkeypatch, tmp_path, options, prompt_file_content, expected_prompt, expected
):
    request = {}

    class FakeResponse:
        status = "completed"
        request_id = "task-123"
        error = None

    class FakeClient:
        def __init__(self):
            pass

        def submit(self, **kwargs):
            request.update(kwargs)
            return FakeResponse()

        def close(self):
            pass

    def save_output(_client, _response, output):
        output.write_bytes(b"video")

    prompt_argument = "A test"
    if prompt_file_content is not None:
        prompt_file = tmp_path / "prompt.txt"
        prompt_file.write_text(prompt_file_content, encoding="utf-8")
        prompt_argument = str(prompt_file)
    monkeypatch.setattr(
        sys,
        "argv",
        ["test-kie-video.py", "--model", "wan/3-0-video", "--prompt", prompt_argument, *options],
    )
    monkeypatch.setenv("KIE_API_KEY", "test-key")
    monkeypatch.setattr(CLI, "REPOSITORY_ROOT", tmp_path)
    monkeypatch.setattr(CLI, "Kie", FakeClient)
    monkeypatch.setattr(CLI, "init", lambda: None)
    monkeypatch.setattr(CLI, "process_response", save_output)

    CLI.main()

    assert request["prompt"] == expected_prompt
    assert request["workflow"] == ("i2v" if "--image" in options else "t2v")
    assert request["duration"] == 5
    assert request["resolution"] == expected[0]
    assert request["aspect_ratio"] == expected[1]
    assert request.get("image") == (
        ["https://example.test/one.jpg", "https://example.test/two.jpg"] if "--image" in options else None
    )
    assert (tmp_path / "tmp" / "kie-wan-3-0-video-1.mp4").read_bytes() == b"video"


def test_output_path_uses_next_available_number(tmp_path):
    (tmp_path / "kie-kling-3.0-1.mp4").touch()

    output = CLI._reserve_output_path(tmp_path, "kling-3.0")  # pylint: disable=protected-access

    assert output.name == "kie-kling-3.0-2.mp4"
    assert output.is_file()
