#!/usr/bin/env python3
"""
AI-first frontend task split generation entry.

This script prepares a prompt bundle for AI generation and can optionally
write externally generated Markdown into the frontend task doc path.
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from ai_writer import write_generated_markdown, write_prompt_bundle
from prompt_builders import build_frontend_task_prompt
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
        description="Prepare or write an AI-generated frontend task split.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
    )
    parser.add_argument(
        "--frontend-dir",
        default="",
        help="Confirmed frontend implementation directory path.",
    )
    parser.add_argument(
        "--write-from-file",
        default="",
        help="Optional path to externally generated Markdown to write into the task doc output path.",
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
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "frontend_task")
    gate_summary = build_consumption_gate_summary(requirement_dir, "frontend_task")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "frontend_task")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="7-frontend-task",
            current_status="待执行",
            next_stage="`7-frontend-task`",
            blocker="前端任务仍待执行和页面测试验证",
            priority="确认前端目录并按任务清单执行，后续进入前端开发完成校验",
            entered_by="`SPLIT_FRONTEND_TASK_AI`",
            reason="进入 AI 驱动的前端任务正文生成流程",
            goal="通过 AI 生成前端任务草稿和任务拆分结果",
            inputs="已确定原型、详细设计、已完成后端任务、前端规范、前端任务输出模板",
            outputs="`7-frontend-task/前端任务文档-待执行.md`, `7-frontend-task/frontend-task-prompt.md`",
            progress="30%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="`EXEC_FRONTEND_TASK` 或继续补充前端任务清单",
            stage_block_reason="前端任务仍处于 `-待执行` 状态",
            execution_command="`SPLIT_FRONTEND_TASK_AI`",
            execution_result="已准备 AI 生成输入，待写入正文或人工复核",
            produced_files="`7-frontend-task/前端任务文档-待执行.md`, `7-frontend-task/frontend-task-prompt.md`",
            blocker_resolution="确认前端目录、完成页面实现并通过页面测试",
            table_row="| 前端任务 | `7-frontend-task` | 是 / 否 | 待执行 | 是 | 否 | AI 驱动生成 |",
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
    prototype_doc = requirement_dir / "2-prototype" / "原型文档-已确定.md"
    detailed_doc = requirement_dir / "4-detailed-design" / "详细设计文档-已确定.md"
    backend_doc = requirement_dir / "6-backend-task" / "后端任务文档-已完成.md"
    for path in [process_control_path, prototype_doc, detailed_doc, backend_doc]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    template_path = requirement_dir.parent / "0-template" / "frontend-task-split-template.md"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    output_dir = requirement_dir / "7-frontend-task"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "前端任务文档-待执行.md"
    prompt_path = output_dir / "frontend-task-prompt.md"
    metadata_path = output_dir / "frontend-task-prompt.json"

    for path in [prompt_path, metadata_path]:
        if path.exists() and not args.force:
            raise FileExistsError(f"{path} already exists. Use --force to overwrite it.")

    process_values = load_process_values(process_control_path)
    template = template_path.read_text(encoding="utf-8")
    output_template = extract_output_template(template)
    ai_instructions = extract_ai_instructions(template)
    prompt = build_frontend_task_prompt(
        requirement_dir=requirement_dir,
        requirement_name=process_values.get("需求名称") or requirement_dir.name,
        frontend_dir=args.frontend_dir,
        output_template=output_template,
        ai_instructions=ai_instructions,
    )

    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "ai-first",
            "stage": "7-frontend-task",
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
