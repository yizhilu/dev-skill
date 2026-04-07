#!/usr/bin/env python3
"""
Complete a frontend task after explicit page-testing results are provided.
This script records execution metadata; it does not run browser tests itself.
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
        description="Complete a frontend task after execution and page testing have passed.",
    )
    parser.add_argument("--requirement-dir", required=True, help="Requirement directory under docs/")
    parser.add_argument("--p0-done", required=True, choices=["yes", "no"], help="Whether all P0 frontend tasks are complete.")
    parser.add_argument("--devtools-passed", required=True, choices=["yes", "no"], help="Whether chrome-devtools verification passed.")
    parser.add_argument("--scope", required=True, help="Short description of the verified page scope or route scope.")
    parser.add_argument("--operator", default="", help="Executor or operator name.")
    parser.add_argument("--note", default="", help="Optional short execution note.")
    return parser.parse_args()


def append_execution_record(content: str, now: str, operator: str, note: str) -> str:
    lines = content.splitlines()
    marker = "|  |  |  |  |  |"
    record = f"| {now} | 完成前端开发并执行页面验证 | {operator or '待确认'} | 成功 | {note or '无'} |"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            lines[index] = record
            return "\n".join(lines) + "\n"
    return content


def finalize_frontend_doc(doc_path: Path, args: argparse.Namespace) -> None:
    if args.p0_done != "yes" or args.devtools_passed != "yes":
        raise ValueError("Frontend task can be completed only when --p0-done=yes and --devtools-passed=yes.")

    content = doc_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = content.replace("# 前端任务文档-待执行", "# 前端任务文档-已完成", 1)
    content = replace_field(content, "chrome-devtools` 测试范围", args.scope)
    content = replace_field(content, "chrome-devtools` 测试结论", "主链路通过，关键交互可执行，页面无明显阻塞。")
    content = replace_field(content, "是否存在控制台报错", "否")
    content = replace_field(content, "是否存在页面阻塞问题", "否")
    content = replace_field(content, "已通过项", "P0 页面主链路、关键交互、状态切换、异常/空状态检查。")
    content = replace_field(content, "未通过项", "无")
    content = replace_field(content, "未覆盖项", "待后续补充的增强项。")
    content = replace_field(content, "前端任务是否完成", "是")
    content = replace_field(content, "P0 任务是否全部完成", "是")
    content = replace_field(content, "自测是否通过", "是")
    content = replace_field(content, "`chrome-devtools` 测试是否通过", "是")
    content = replace_field(content, "是否允许进入下一阶段", "是")
    content = replace_field(content, "若不允许，阻塞项有哪些", "")
    content = append_execution_record(content, now, args.operator, args.note)
    content = fill_stage_summary(
        content,
        conclusion="前端任务已完成且页面验证通过。",
        confirmed_inputs="前端任务清单、真实页面改动、`chrome-devtools` 验证结果。",
        outputs="`7-frontend-task/前端任务文档-已完成.md`。",
        next_stage_points="接口文档和测试阶段需要读取的页面行为、状态、联调结果和异常反馈。",
        risks="如果页面结构或接口绑定再改，需要同步回看接口文档、测试用例和接口测试。",
    )
    doc_path.write_text(content, encoding="utf-8")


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
            current_status="已完成",
            next_stage="`8-api-docs` 或后续显式阶段命令",
            blocker="无",
            priority="执行 `CHECK_PROCESS`，再进入接口文档或其他显式下游阶段",
            entered_by="`COMPLETE_FRONTEND_TASK`",
            reason="前端任务已完成且页面验证通过",
            goal="完成前端任务并为后续文档、联调和验收提供稳定输入",
            inputs="`7-frontend-task/前端任务文档-待执行.md`, 真实页面改动, 页面验证结果",
            outputs="`7-frontend-task/前端任务文档-已完成.md`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`COMPLETE_FRONTEND_TASK`",
            execution_result="前端任务已完成且页面验证通过",
            produced_files="`7-frontend-task/前端任务文档-已完成.md`",
            blocker_resolution="",
            table_row="| 前端任务 | `7-frontend-task` | 是 / 否 | 已完成 | 是 | 是 | 页面与验证已完成 |",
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
    waiting_doc = requirement_dir / "7-frontend-task" / "前端任务文档-待执行.md"
    final_doc = requirement_dir / "7-frontend-task" / "前端任务文档-已完成.md"

    for path in [process_control_path, waiting_doc]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if final_doc.exists():
        raise FileExistsError(f"Completed frontend task document already exists: {final_doc}")

    finalize_frontend_doc(waiting_doc, args)
    waiting_doc.rename(final_doc)
    update_process_control(process_control_path, requirement_dir)

    print(f"[OK] Wrote: {final_doc}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: run CHECK_PROCESS before entering the next stage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
