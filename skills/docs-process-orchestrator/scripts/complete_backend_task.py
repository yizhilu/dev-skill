#!/usr/bin/env python3
"""
Complete a backend task after explicit execution and test results are provided.
This script records execution metadata; it does not run tests itself.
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
        description="Complete a backend task after execution and testing have passed.",
    )
    parser.add_argument("--requirement-dir", required=True, help="Requirement directory under docs/")
    parser.add_argument("--p0-done", required=True, choices=["yes", "no"], help="Whether all P0 backend tasks are complete.")
    parser.add_argument("--tested", required=True, choices=["yes", "no"], help="Whether backend tests have been executed and passed.")
    parser.add_argument("--command", required=True, help="Actual test execution command.")
    parser.add_argument("--report-path", default="", help="Optional report file path.")
    parser.add_argument("--operator", default="", help="Executor or operator name.")
    parser.add_argument("--note", default="", help="Optional short execution note.")
    return parser.parse_args()


def append_execution_record(content: str, now: str, operator: str, note: str) -> str:
    lines = content.splitlines()
    marker = "|  |  |  |  |  |"
    record = f"| {now} | 完成后端开发并执行测试 | {operator or '待确认'} | 成功 | {note or '无'} |"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            lines[index] = record
            return "\n".join(lines) + "\n"
    return content


def finalize_backend_doc(doc_path: Path, args: argparse.Namespace) -> None:
    if args.p0_done != "yes" or args.tested != "yes":
        raise ValueError("Backend task can be completed only when --p0-done=yes and --tested=yes.")

    content = doc_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = content.replace("# 后端任务文档-待执行", "# 后端任务文档-已完成", 1)
    content = replace_field(content, "实际执行命令", args.command)
    content = replace_field(content, "执行结果摘要", "P0 任务完成，测试脚本已执行并通过。")
    content = replace_field(content, "报告文件路径", args.report_path or "无")
    content = replace_field(content, "已通过项", "P0 主流程、关键异常、参数校验与联动验证。")
    content = replace_field(content, "未通过项", "无")
    content = replace_field(content, "未覆盖项", "待后续补充的增强项。")
    content = replace_field(content, "后端任务是否完成", "是")
    content = replace_field(content, "P0 任务是否全部完成", "是")
    content = replace_field(content, "自测是否通过", "是")
    content = replace_field(content, "是否允许进入下一阶段", "是")
    content = replace_field(content, "若不允许，阻塞项有哪些", "")
    content = append_execution_record(content, now, args.operator, args.note)
    content = fill_stage_summary(
        content,
        conclusion="后端任务已完成且测试通过。",
        confirmed_inputs="后端任务清单、真实代码改动、`Pytest + Requests` 执行结果。",
        outputs="`6-backend-task/后端任务文档-已完成.md` 与测试脚手架目录。",
        next_stage_points="前端联调所需的接口字段、状态规则、错误处理和限制条件。",
        risks="如果后端接口、字段或错误码再改，需要同步回看前端任务、接口文档和测试用例。",
    )
    doc_path.write_text(content, encoding="utf-8")


def update_process_control(process_control_path: Path, requirement_dir: Path) -> None:
    content = process_control_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "backend_task")
    gate_summary = build_consumption_gate_summary(requirement_dir, "backend_task")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "backend_task")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="6-backend-task",
            current_status="已完成",
            next_stage="`7-frontend-task` 或后续显式阶段命令",
            blocker="无",
            priority="执行 `CHECK_PROCESS`，再进入前端任务或其他显式下游阶段",
            entered_by="`COMPLETE_BACKEND_TASK`",
            reason="后端任务已完成且测试通过",
            goal="完成后端任务并为前端联调与后续阶段提供稳定输入",
            inputs="`6-backend-task/后端任务文档-待执行.md`, 真实代码改动, 测试脚本结果",
            outputs="`6-backend-task/后端任务文档-已完成.md`, `10-api-test/tests/`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`COMPLETE_BACKEND_TASK`",
            execution_result="后端任务已完成且测试通过",
            produced_files="`6-backend-task/后端任务文档-已完成.md`, `10-api-test/tests/`",
            blocker_resolution="",
            table_row="| 后端任务 | `6-backend-task` | 是 / 否 | 已完成 | 是 | 是 | 代码与测试已完成 |",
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
    waiting_doc = requirement_dir / "6-backend-task" / "后端任务文档-待执行.md"
    final_doc = requirement_dir / "6-backend-task" / "后端任务文档-已完成.md"
    tests_dir = requirement_dir / "10-api-test" / "tests"

    for path in [process_control_path, waiting_doc, tests_dir]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if final_doc.exists():
        raise FileExistsError(f"Completed backend task document already exists: {final_doc}")

    finalize_backend_doc(waiting_doc, args)
    waiting_doc.rename(final_doc)
    update_process_control(process_control_path, requirement_dir)

    print(f"[OK] Wrote: {final_doc}")
    print(f"[OK] Kept: {tests_dir}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: run CHECK_PROCESS before entering the next stage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
