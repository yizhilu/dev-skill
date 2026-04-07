#!/usr/bin/env python3
"""
AI-first API docs draft generation entry.

This script prepares a prompt bundle for AI generation and can optionally
write externally generated Markdown into the API docs output path.
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from ai_writer import write_generated_markdown, write_prompt_bundle
from prompt_builders import build_api_docs_prompt
from template_utils import extract_ai_instructions, extract_output_template
from workflow_state import (
    ProcessControlUpdate,
    apply_process_control_update,
    build_consumption_gate_summary,
    build_consumption_inputs_text,
    build_consumption_resolution_hint,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Prepare or write an AI-generated API docs draft.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
    )
    parser.add_argument(
        "--base-path",
        default="/api",
        help="Base path for the API docs draft.",
    )
    parser.add_argument(
        "--auth",
        default="Bearer Token",
        help="Authentication description for the API docs draft.",
    )
    parser.add_argument(
        "--write-from-file",
        default="",
        help="Optional path to externally generated Markdown to write into the draft output path.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite prompt bundle or output doc if they already exist",
    )
    return parser.parse_args()


def load_process_values(process_control_path: Path) -> dict[str, str]:
    content = process_control_path.read_text(encoding="utf-8")
    keys = ["需求名称", "需求目录", "负责人", "任务类型", "流程等级"]
    result: dict[str, str] = {}
    for key in keys:
        match = re.search(rf"- \*\*{re.escape(key)}\*\*：(.*)", content)
        result[key] = match.group(1).strip() if match else ""
    return result


def update_process_control(process_control_path: Path, requirement_dir: Path) -> None:
    content = process_control_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "api_docs")
    gate_summary = build_consumption_gate_summary(requirement_dir, "api_docs")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "api_docs")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="8-api-docs",
            current_status="待评审",
            next_stage="`8-api-docs`",
            blocker="接口文档仍待评审确认",
            priority="评审接口文档并补充真实字段与示例",
            entered_by="`START_API_DOCS_AI`",
            reason="进入 AI 驱动的接口文档正文生成流程",
            goal="通过 AI 生成接口文档草稿并沉淀联调依据",
            inputs="已确定详细设计、已完成前后端任务、接口文档输出模板",
            outputs="`8-api-docs/接口文档-待评审.md`, `8-api-docs/api-docs-prompt.md`",
            progress="30%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="`CONFIRM_API_DOCS` 或继续补充接口文档草稿",
            stage_block_reason="接口文档仍处于 `-待评审` 状态",
            execution_command="`START_API_DOCS_AI`",
            execution_result="已准备 AI 生成输入，待写入正文或人工复核",
            produced_files="`8-api-docs/接口文档-待评审.md`, `8-api-docs/api-docs-prompt.md`",
            blocker_resolution="补齐接口字段、示例和评审结论",
            table_row="| 接口文档 | `8-api-docs` | 是 / 否 | 待评审 | 是 | 否 | AI 驱动生成 |",
            consumed_inputs=consumed_inputs,
            gate_summary=gate_summary,
            gate_resolution=gate_resolution,
        ),
        now,
    )
    process_control_path.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    requirement_dir = Path(args.requirement_dir).resolve()
    process_control_path = requirement_dir / "0-process-control" / "process-control.md"
    detailed_doc = requirement_dir / "4-detailed-design" / "详细设计文档-已确定.md"
    backend_doc = requirement_dir / "6-backend-task" / "后端任务文档-已完成.md"
    frontend_doc = requirement_dir / "7-frontend-task" / "前端任务文档-已完成.md"
    for path in [process_control_path, detailed_doc, backend_doc, frontend_doc]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    template_path = requirement_dir.parent / "0-template" / "api-docs-template.md"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    output_dir = requirement_dir / "8-api-docs"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "接口文档-待评审.md"
    prompt_path = output_dir / "api-docs-prompt.md"
    metadata_path = output_dir / "api-docs-prompt.json"

    for path in [prompt_path, metadata_path]:
        if path.exists() and not args.force:
            raise FileExistsError(f"{path} already exists. Use --force to overwrite it.")

    process_values = load_process_values(process_control_path)
    template = template_path.read_text(encoding="utf-8")
    output_template = extract_output_template(template)
    ai_instructions = extract_ai_instructions(template)
    prompt = build_api_docs_prompt(
        requirement_dir=requirement_dir,
        requirement_name=process_values.get("需求名称") or requirement_dir.name,
        base_path=args.base_path,
        auth=args.auth,
        output_template=output_template,
        ai_instructions=ai_instructions,
    )

    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "ai-first",
            "stage": "8-api-docs",
            "output_doc": str(output_path.relative_to(requirement_dir.parent.parent)),
            "requirement_name": process_values.get("需求名称") or requirement_dir.name,
        },
    )

    if args.write_from_file:
        source_path = Path(args.write_from_file).resolve()
        if not source_path.exists():
            raise FileNotFoundError(f"Generated Markdown source not found: {source_path}")
        generated_markdown = source_path.read_text(encoding="utf-8")
        write_generated_markdown(generated_markdown=generated_markdown, output_path=output_path)

    update_process_control(process_control_path, requirement_dir)

    print(f"[OK] Wrote prompt bundle: {prompt_path}")
    print(f"[OK] Wrote metadata: {metadata_path}")
    if output_path.exists():
        print(f"[OK] Wrote draft output: {output_path}")
    else:
        print(f"[OK] Draft output path reserved: {output_path}")
    print("[OK] Next action: use the prompt bundle with AI to generate正文, then write it back and review")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
