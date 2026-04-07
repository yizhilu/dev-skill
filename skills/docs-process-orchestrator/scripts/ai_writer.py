from __future__ import annotations

import json
from pathlib import Path


def write_prompt_bundle(
    *,
    prompt: str,
    prompt_path: Path,
    metadata_path: Path,
    metadata: dict[str, str],
) -> None:
    prompt_path.write_text(prompt, encoding="utf-8")
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def write_generated_markdown(
    *,
    generated_markdown: str,
    output_path: Path,
) -> None:
    output_path.write_text(generated_markdown.rstrip() + "\n", encoding="utf-8")
