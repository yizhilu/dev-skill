#!/usr/bin/env python3
"""
Complete a DB task after explicit execution and validation results are provided.
This script does not execute SQL by itself; it only records the result and
advances workflow state when the caller confirms execution success.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from summary_utils import fill_stage_summary
from workflow_state import (
    ProcessControlUpdate,
    apply_process_control_update,
    build_consumption_gate_summary,
    build_consumption_inputs_text,
    build_consumption_resolution_hint,
    replace_field,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Complete a DB task after execution and validation have passed.",
    )
    parser.add_argument("--requirement-dir", required=True, help="Requirement directory under docs/")
    parser.add_argument("--executed", required=True, choices=["yes", "no"], help="Whether task-db.sql was actually executed.")
    parser.add_argument("--validated", required=True, choices=["yes", "no"], help="Whether verification SQL passed.")
    parser.add_argument("--environment", default="开发", help="Execution environment label, e.g. 开发 / 测试")
    parser.add_argument("--operator", default="", help="Executor or operator name.")
    parser.add_argument("--note", default="", help="Optional short execution note.")
    return parser.parse_args()


def append_execution_record(content: str, now: str, environment: str, operator: str, result: str, note: str) -> str:
    lines = content.splitlines()
    marker = "|  |  |  |  |  |  |"
    record = f"| {now} | {environment} | 执行 task-db.sql | {operator or '待确认'} | {result} | {note or '无'} |"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            lines[index] = record
            return "\n".join(lines) + "\n"
    return content


def finalize_task_doc(doc_path: Path, args: argparse.Namespace) -> None:
    if args.executed != "yes" or args.validated != "yes":
        raise ValueError("DB task can be completed only when --executed=yes and --validated=yes.")

    content = doc_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = content.replace("# 数据库任务文档-待执行", "# 数据库任务文档-已完成", 1)
    content = replace_field(content, "是否通过数据库任务验收", "是")
    content = replace_field(content, "若未通过，原因", "")
    content = replace_field(content, "是否已根据 `task-db.sql` 的校验 SQL 完成验证", "是")
    content = replace_field(content, "数据库任务是否完成", "是")
    content = replace_field(content, "是否允许进入下一阶段", "是")
    content = replace_field(content, "若不允许，阻塞项有哪些", "")
    content = replace_field(content, "是否已调用 MySQL MCP 执行 `task-db.sql`", "是")
    content = replace_field(content, "执行结果", "成功")
    content = replace_field(content, "校验 SQL 是否通过", "是")
    content = replace_field(content, "若失败，失败原因", "")
    content = append_execution_record(content, now, args.environment, args.operator, "成功", args.note)
    content = fill_stage_summary(
        content,
        conclusion="数据库任务已执行并校验通过。",
        confirmed_inputs="已确定详细设计、`task-db.sql`、真实执行结果与校验结果。",
        outputs="`5-db-task/数据库任务文档-已完成.md` 与保留的 `task-db.sql`。",
        next_stage_points="后端实现依赖的表、字段、索引、约束和事务前提。",
        risks="如数据库结构再改动，需要重新执行数据库任务并再次校验。",
    )
    doc_path.write_text(content, encoding="utf-8")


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
            current_status="已完成",
            next_stage="`6-backend-task` 或后续显式阶段命令",
            blocker="无",
            priority="执行 `CHECK_PROCESS`，再进入后端任务或其他显式下游阶段",
            entered_by="`COMPLETE_DB_TASK`",
            reason="数据库任务已执行并校验通过",
            goal="完成数据库任务并为后端开发提供稳定输入",
            inputs="`5-db-task/数据库任务文档-待执行.md`, `5-db-task/task-db.sql`, 真实执行与校验结果",
            outputs="`5-db-task/数据库任务文档-已完成.md`, `5-db-task/task-db.sql`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`COMPLETE_DB_TASK`",
            execution_result="数据库任务已执行并校验通过",
            produced_files="`5-db-task/数据库任务文档-已完成.md`, `5-db-task/task-db.sql`",
            blocker_resolution="",
            table_row="| 数据库任务 | `5-db-task` | 是 / 否 | 已完成 | 是 | 是 | 已执行并校验通过 |",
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
    waiting_doc = requirement_dir / "5-db-task" / "数据库任务文档-待执行.md"
    final_doc = requirement_dir / "5-db-task" / "数据库任务文档-已完成.md"
    sql_path = requirement_dir / "5-db-task" / "task-db.sql"

    for path in [process_control_path, waiting_doc, sql_path]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if final_doc.exists():
        raise FileExistsError(f"Completed DB task document already exists: {final_doc}")

    finalize_task_doc(waiting_doc, args)
    waiting_doc.rename(final_doc)
    update_process_control(process_control_path, requirement_dir)

    print(f"[OK] Wrote: {final_doc}")
    print(f"[OK] Kept: {sql_path}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: run CHECK_PROCESS before entering the next stage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
