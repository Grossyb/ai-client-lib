"""Tests for naming manual video-generation outputs."""

from test.helpers import reserve_video_output_path, video_prompt_name


def test_video_prompt_name_from_file_stem(tmp_path):
    prompt_file = tmp_path / "samples" / "prompt-madmax.txt"
    prompt_file.parent.mkdir()
    prompt_file.write_text("A road chase.", encoding="utf-8")

    assert video_prompt_name(str(prompt_file)) == "madmax"


def test_video_prompt_name_from_inline_prompt():
    assert video_prompt_name("madmax road chase") == "madmax"


def test_video_output_path_order_and_collision_suffix(tmp_path):
    first = reserve_video_output_path(tmp_path, "v7", "madmax", "r2v", "pixverse")
    second = reserve_video_output_path(tmp_path, "v7", "madmax", "r2v", "pixverse")

    assert first.name == "madmax-v7-r2v-pixverse.mp4"
    assert second.name == "madmax-v7-r2v-pixverse-2.mp4"
