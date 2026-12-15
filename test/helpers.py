"""Common helper functions for test scripts."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

from srv.logger import log

if TYPE_CHECKING:
    import os


def parse_kwargs(raw: str | None) -> dict[str, Any]:
    """Parse a JSON string of additional keyword arguments."""
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as err:
        raise argparse.ArgumentTypeError(f"Invalid JSON string for --kwargs: {err}") from err
    if not isinstance(parsed, dict):
        raise argparse.ArgumentTypeError(f"--kwargs must be a JSON object (dict), got {type(parsed).__name__}")
    return parsed


def video_prompt_name(value: str) -> str:
    """Derive a single filename component from a prompt file or inline prompt."""
    prompt_file = Path(value)
    if prompt_file.is_file():
        name = prompt_file.stem
        if name.startswith("prompt-"):
            name = name.removeprefix("prompt-")
    else:
        words = value.strip().split(maxsplit=1)
        if not words:
            raise ValueError("prompt must include a filename-safe word")
        name = words[0]

    name = re.sub(r"[^A-Za-z0-9._-]+", "-", name).strip("-._")
    if not name:
        raise ValueError("prompt must include a filename-safe word")
    return name


def reserve_video_output_path(
    output_dir: Path,
    model: str,
    prompt_name: str,
    workflow: str,
    provider: str,
) -> Path:
    """Reserve a numbered MP4 path using prompt-model-workflow-provider order."""
    output_dir.mkdir(parents=True, exist_ok=True)
    components = []
    for value in (prompt_name, model, workflow, provider):
        component = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")
        if not component:
            raise ValueError("output path components must include filename-safe characters")
        components.append(component)

    stem = "-".join(components)
    index = 1
    while True:
        suffix = "" if index == 1 else f"-{index}"
        output = output_dir / f"{stem}{suffix}.mp4"
        try:
            with output.open("xb"):
                return output
        except FileExistsError:
            index += 1


def save_images(images: list[Any], output_path: str | os.PathLike[str]) -> None:
    """Save PIL images to an output path or indexed paths if multiple images."""
    if not images:
        return
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if len(images) == 1:
        images[0].save(out_path)
        log.info(f'Output: path="{out_path}"')
        return
    for idx, img in enumerate(images):
        indexed_path = out_path.parent / f"{out_path.stem}_{idx}{out_path.suffix}"
        img.save(indexed_path)
        log.info(f'Output: path="{indexed_path}" index={idx} ')


def save_media_bytes(items: list[bytes], output_path: str | os.PathLike[str]) -> None:
    """Save raw media bytes to an output path or indexed paths if multiple items."""
    if not items:
        return
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if len(items) == 1:
        out_path.write_bytes(items[0])
        log.info(f'Output: path="{out_path}"')
        return
    for idx, item in enumerate(items):
        indexed_path = out_path.parent / f"{out_path.stem}_{idx}{out_path.suffix}"
        indexed_path.write_bytes(item)
        log.info(f'Output: path="{indexed_path}" index={idx} ')


def process_response(client: Any, response: Any, output_path: str | os.PathLike[str] | None) -> None:
    log.info(f"Response: {response}")
    log.info(f"Media URL: {response.media_url}")
    if response.media_url and response.status == "completed":
        _bytes = response.bytes
        _images = response.images
        log.info(f'Media: items={len(_bytes)} bytes={[len(b) for b in _bytes]} images={_images} save={output_path is not None}')
        if output_path:
            if _images:
                save_images(_images, output_path)
            else:
                save_media_bytes(_bytes, output_path)

    log.debug(f"Response JSON: {json.dumps(response.as_dict(), indent=2)}")

    stats = client.resources.stats.records()
    log.debug(f"Stats JSON: {json.dumps(stats, indent=2)}")
