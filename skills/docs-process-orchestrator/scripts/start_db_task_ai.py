#!/usr/bin/env python3
"""
AI-first DB task draft generation entry.

This script prepares a prompt bundle for AI generation and can optionally
write externally generated Markdown into the DB task doc path.
"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from ai_writer import write_generated_markdown, write_prompt_bundle
from prompt_builders import build_db_task_prompt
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
        description="Prepare or write an AI-generated DB task draft.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
    )
    parser.add_argument(
        "--db-name",
        default="",
        help="Optional database name for the DB task draft.",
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
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "db_task")
    gate_summary = build_consumption_gate_summary(requirement_dir, "db_task")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "db_task")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="5-db-task",
            current_status="待执行",
            next_stage="`5-db-task`",
            blocker="数据库任务仍待执行和校验",
            priority="补齐 `task-db.sql` 与执行说明，后续执行 `COMPLETE_DB_TASK`",
            entered_by="`START_DB_TASK_AI`",
            reason="进入 AI 驱动的数据库任务正文生成流程",
            goal="通过 AI 生成数据库任务草稿并沉淀执行依据",
            inputs="已确定详细设计文档、数据库规范、数据库任务输出模板",
            outputs="`5-db-task/数据库任务文档-待执行.md`, `5-db-task/db-task-prompt.md`",
            progress="30%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="`COMPLETE_DB_TASK` 或继续补充数据库任务草稿",
            stage_block_reason="数据库任务仍处于 `-待执行` 状态",
            execution_command="`START_DB_TASK_AI`",
            execution_result="已准备 AI 生成输入，待写入正文或人工复核",
            produced_files="`5-db-task/数据库任务文档-待执行.md`, `5-db-task/db-task-prompt.md`",
            blocker_resolution="补齐 SQL、执行说明和校验结论",
            table_row="| 数据库任务 | `5-db-task` | 是 / 否 | 待执行 | 是 | 否 | AI 驱动生成 |",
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
    db_spec = requirement_dir.parent / "spec" / "db-spec.md"
    for path in [process_control_path, detailed_doc, db_spec]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    template_path = requirement_dir.parent / "0-template" / "db-task-split-template.md"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    output_dir = requirement_dir / "5-db-task"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "数据库任务文档-待执行.md"
    prompt_path = output_dir / "db-task-prompt.md"
    metadata_path = output_dir / "db-task-prompt.json"

    for path in [prompt_path, metadata_path]:
        if path.exists() and not args.force:
            raise FileExistsError(f"{path} already exists. Use --force to overwrite it.")

    process_values = load_process_values(process_control_path)
    template = template_path.read_text(encoding="utf-8")
    output_template = extract_output_template(template)
    ai_instructions = extract_ai_instructions(template)
    prompt = build_db_task_prompt(
        requirement_dir=requirement_dir,
        requirement_name=process_values.get("需求名称") or requirement_dir.name,
        db_name=args.db_name,
        output_template=output_template,
        ai_instructions=ai_instructions,
    )

    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "ai-first",
            "stage": "5-db-task",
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
