#!/usr/bin/env python3
"""
V2 delivery-summary generation entry.

This script prepares a prompt bundle for AI generation and can optionally
write externally generated Markdown into the delivery-summary doc path.
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from ai_writer import write_generated_markdown, write_prompt_bundle
from prompt_builders import build_delivery_summary_prompt
from template_utils import extract_ai_instructions, extract_output_template
from workflow_state import (
    ProcessControlUpdate,
    apply_process_control_update,
    build_consumption_gate_summary,
    build_consumption_inputs_text,
    build_consumption_resolution_hint,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare or write an AI-generated delivery summary.")
    parser.add_argument("--requirement-dir", required=True, help="Requirement directory under docs/")
    parser.add_argument("--owner", default="", help="Optional owner name.")
    parser.add_argument(
        "--write-from-file",
        default="",
        help="Optional path to externally generated Markdown to write into the summary output path.",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite existing prompt bundle or summary if it already exists")
    return parser.parse_args()


def load_process_values(process_control_path: Path) -> dict[str, str]:
    content = process_control_path.read_text(encoding="utf-8")
    keys = ["需求名称", "需求目录", "负责人", "任务类型", "流程等级"]
    result: dict[str, str] = {}
    for key in keys:
        match = re.search(rf"- \*\*{re.escape(key)}\*\*：(.*)", content)
        result[key] = match.group(1).strip() if match else ""
    return result


def update_process_control(process_control: Path, requirement_dir: Path) -> None:
    content = process_control.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "delivery_summary")
    gate_summary = build_consumption_gate_summary(requirement_dir, "delivery_summary")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "delivery_summary")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="11-delivery-summary",
            current_status="待评审",
            next_stage="`11-delivery-summary`",
            blocker="交付总结仍待评审确认",
            priority="评审交付总结，确认其仅基于已完成事实汇总",
            entered_by="`START_DELIVERY_SUMMARY`",
            reason="流程主链路已完成，进入交付总结收口阶段",
            goal="基于已确认与已完成事实生成最终交付总结",
            inputs="已完成的需求、设计、开发、测试产物与交付总结模板",
            outputs="`11-delivery-summary/交付总结.md`, `11-delivery-summary/delivery-summary-prompt.md`",
            progress="90%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="人工评审交付总结并进行最终交付确认",
            stage_block_reason="交付总结仍处于待评审状态",
            execution_command="`START_DELIVERY_SUMMARY`",
            execution_result="已准备交付总结生成输入，待写入正文或人工复核",
            produced_files="`11-delivery-summary/交付总结.md`, `11-delivery-summary/delivery-summary-prompt.md`",
            blocker_resolution="确认总结未引入新事实，并完成最终评审",
            table_row="| 交付总结 | `11-delivery-summary` | 是 | 待评审 | 是 | 否 | AI 驱动生成 |",
            consumed_inputs=consumed_inputs,
            gate_summary=gate_summary,
            gate_resolution=gate_resolution,
        ),
        now,
    )
    process_control.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    requirement_dir = Path(args.requirement_dir).resolve()
    process_control = requirement_dir / "0-process-control" / "process-control.md"
    api_test_doc = requirement_dir / "10-api-test" / "接口测试文档-已完成.md"
    if not process_control.exists():
        raise FileNotFoundError(f"Required input not found: {process_control}")
    if not api_test_doc.exists():
        raise FileNotFoundError(f"Required input not found: {api_test_doc}")

    template_path = requirement_dir.parent / "0-template" / "delivery-summary-template.md"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    output_dir = requirement_dir / "11-delivery-summary"
    output_dir.mkdir(exist_ok=True)
    output_doc = output_dir / "交付总结.md"
    prompt_path = output_dir / "delivery-summary-prompt.md"
    metadata_path = output_dir / "delivery-summary-prompt.json"

    for path in [prompt_path, metadata_path]:
        if path.exists() and not args.force:
            raise FileExistsError(f"{path} already exists. Use --force to overwrite it.")
    if output_doc.exists() and not args.force and not args.write_from_file:
        raise FileExistsError(f"{output_doc} already exists. Use --force to overwrite it.")

    process_values = load_process_values(process_control)
    template = template_path.read_text(encoding="utf-8")
    output_template = extract_output_template(template)
    ai_instructions = extract_ai_instructions(template)
    prompt = build_delivery_summary_prompt(
        requirement_dir=requirement_dir,
        requirement_name=process_values.get("需求名称") or requirement_dir.name,
        owner=args.owner or process_values.get("负责人", ""),
        output_template=output_template,
        ai_instructions=ai_instructions,
    )

    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "ai-first",
            "stage": "11-delivery-summary",
            "output_doc": str(output_doc.relative_to(requirement_dir.parent.parent)),
            "requirement_name": process_values.get("需求名称") or requirement_dir.name,
        },
    )

    if args.write_from_file:
        source_path = Path(args.write_from_file).resolve()
        if not source_path.exists():
            raise FileNotFoundError(f"Generated Markdown source not found: {source_path}")
        generated_markdown = source_path.read_text(encoding="utf-8")
        write_generated_markdown(generated_markdown=generated_markdown, output_path=output_doc)

    update_process_control(process_control, requirement_dir)
    print(f"[OK] Wrote prompt bundle: {prompt_path}")
    print(f"[OK] Wrote metadata: {metadata_path}")
    if output_doc.exists():
        print(f"[OK] Wrote delivery summary: {output_doc}")
    else:
        print(f"[OK] Delivery summary path reserved: {output_doc}")
    print("[OK] Next action: review the delivery summary and confirm it contains only completed facts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
