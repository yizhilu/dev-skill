#!/usr/bin/env python3
"""
AI-first detailed design draft generation entry.

This script prepares a prompt bundle for AI generation and can optionally
write externally generated Markdown into the detailed design doc path.
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from ai_writer import write_generated_markdown, write_prompt_bundle
from prompt_builders import build_detailed_design_prompt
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
        description="Prepare or write an AI-generated detailed design draft.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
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
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "detailed_design")
    gate_summary = build_consumption_gate_summary(requirement_dir, "detailed_design")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "detailed_design")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="4-detailed-design",
            current_status="待评审",
            next_stage="`4-detailed-design`",
            blocker="详细设计文档仍待评审确认",
            priority="评审详细设计文档，后续执行 `CONFIRM_DETAILED_DESIGN`",
            entered_by="`START_DETAILED_DESIGN_AI`",
            reason="进入 AI 驱动的详细设计正文生成流程",
            goal="通过 AI 生成详细设计草稿并细化实现方案",
            inputs="已确定需求、原型、架构文档与详细设计输出模板",
            outputs="`4-detailed-design/详细设计文档-待评审.md`, `4-detailed-design/detailed-design-prompt.md`",
            progress="30%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="`CONFIRM_DETAILED_DESIGN` 或继续补充详细设计草稿",
            stage_block_reason="详细设计文档仍处于 `-待评审` 状态",
            execution_command="`START_DETAILED_DESIGN_AI`",
            execution_result="已准备 AI 生成输入，待写入正文或人工复核",
            produced_files="`4-detailed-design/详细设计文档-待评审.md`, `4-detailed-design/detailed-design-prompt.md`",
            blocker_resolution="补齐数据库、接口、事务和评审结论",
            table_row="| 详细设计 | `4-detailed-design` | 是 | 待评审 | 是 | 否 | AI 驱动生成 |",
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
    requirement_doc = requirement_dir / "1-requirements" / "需求文档-已确定.md"
    prototype_doc = requirement_dir / "2-prototype" / "原型文档-已确定.md"
    architecture_doc = requirement_dir / "3-architecture" / "架构文档-已确定.md"
    for path in [process_control_path, requirement_doc, prototype_doc, architecture_doc]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    template_path = requirement_dir.parent / "0-template" / "detailed-design-template.md"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    output_dir = requirement_dir / "4-detailed-design"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "详细设计文档-待评审.md"
    prompt_path = output_dir / "detailed-design-prompt.md"
    metadata_path = output_dir / "detailed-design-prompt.json"

    for path in [prompt_path, metadata_path]:
        if path.exists() and not args.force:
            raise FileExistsError(f"{path} already exists. Use --force to overwrite it.")

    process_values = load_process_values(process_control_path)
    template = template_path.read_text(encoding="utf-8")
    output_template = extract_output_template(template)
    ai_instructions = extract_ai_instructions(template)
    prompt = build_detailed_design_prompt(
        requirement_dir=requirement_dir,
        requirement_name=process_values.get("需求名称") or requirement_dir.name,
        level=process_values.get("流程等级") or "Level-1",
        output_template=output_template,
        ai_instructions=ai_instructions,
    )

    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "ai-first",
            "stage": "4-detailed-design",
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
