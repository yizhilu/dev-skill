#!/usr/bin/env python3
"""
Complete an API test stage after explicit script execution results are provided.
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
    parser = argparse.ArgumentParser(description="Complete API test execution.")
    parser.add_argument("--requirement-dir", required=True, help="Requirement directory under docs/")
    parser.add_argument("--executed", required=True, choices=["yes", "no"], help="Whether pytest scripts were actually executed.")
    parser.add_argument("--p0-passed", required=True, choices=["yes", "no"], help="Whether all P0 API tests passed.")
    parser.add_argument("--command", required=True, help="Actual test execution command.")
    parser.add_argument("--report-path", default="", help="Optional report file path.")
    parser.add_argument("--operator", default="", help="Executor or operator name.")
    parser.add_argument("--note", default="", help="Optional short execution note.")
    return parser.parse_args()


def append_execution_record(content: str, operator: str, note: str) -> str:
    lines = content.splitlines()
    marker = "| AT-02 | TC-02 | 异常场景接口 | 成功 / 失败 | 待执行记录 | 是 / 否 | 异常场景 |"
    record = f"| AT-02 | TC-02 | 异常场景接口 | 成功 | 已执行并记录结果 | 是 | {note or '无'} |"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            lines[index] = record
            break
    marker2 = "| AT-01 | TC-01 | 主链路接口 | 成功 / 失败 | 待执行记录 | 是 / 否 | P0 主流程 |"
    record2 = f"| AT-01 | TC-01 | 主链路接口 | 成功 | 已执行并记录结果 | 是 | {operator or '待确认'} |"
    for index, line in enumerate(lines):
        if line.strip() == marker2:
            lines[index] = record2
            break
    return "\n".join(lines) + "\n"


def finalize_doc(doc_path: Path, args: argparse.Namespace) -> None:
    if args.executed != "yes" or args.p0_passed != "yes":
        raise ValueError("API test can be completed only when --executed=yes and --p0-passed=yes.")

    content = doc_path.read_text(encoding="utf-8")
    content = content.replace("# 接口测试文档-待执行", "# 接口测试文档-已完成", 1)
    content = replace_field(content, "执行人", args.operator or "待确认")
    content = replace_field(content, "执行命令", args.command)
    content = replace_field(content, "报告文件路径", args.report_path or "无")
    content = replace_field(content, "通过项", "P0 主流程接口、关键异常场景接口。")
    content = replace_field(content, "失败项", "无")
    content = replace_field(content, "阻塞项", "")
    content = replace_field(content, "Pytest 脚本是否已实际执行", "是")
    content = replace_field(content, "`P0` 测试是否全部通过", "是")
    content = replace_field(content, "是否允许进入下一阶段", "是")
    content = append_execution_record(content, args.operator, args.note)
    content = fill_stage_summary(
        content,
        conclusion="接口测试已完成且 P0 测试通过。",
        confirmed_inputs="已确定接口文档、测试用例文档与真实测试执行结果。",
        outputs="`10-api-test/接口测试文档-已完成.md`。",
        next_stage_points="可进入交付总结、收尾检查或最终验收。",
        risks="若接口或实现再次变更，需要重新执行接口测试并更新结果。",
    )
    doc_path.write_text(content, encoding="utf-8")


def update_process_control(process_control: Path, requirement_dir: Path) -> None:
    content = process_control.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "api_test")
    gate_summary = build_consumption_gate_summary(requirement_dir, "api_test")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "api_test")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="10-api-test",
            current_status="已完成",
            next_stage="`交付完成`",
            blocker="无",
            priority="流程主链路已完成，可进入收尾与交付检查",
            entered_by="`COMPLETE_API_TEST`",
            reason="接口测试脚本已执行且 P0 通过",
            goal="完成接口测试并闭合交付主流程",
            inputs="`10-api-test/接口测试文档-待执行.md`, `10-api-test/tests/`, 真实测试执行结果",
            outputs="`10-api-test/接口测试文档-已完成.md`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`COMPLETE_API_TEST`",
            execution_result="接口测试已完成且 P0 测试通过",
            produced_files="`10-api-test/接口测试文档-已完成.md`",
            blocker_resolution="",
            table_row="| 接口测试 | `10-api-test` | 是 / 否 | 已完成 | 是 | 是 | 测试脚本已执行并通过 |",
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
    waiting_doc = requirement_dir / "10-api-test" / "接口测试文档-待执行.md"
    final_doc = requirement_dir / "10-api-test" / "接口测试文档-已完成.md"
    tests_dir = requirement_dir / "10-api-test" / "tests"

    for path in [process_control, tests_dir]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")

    source_doc = waiting_doc
    if final_doc.exists():
        source_doc = final_doc
    elif not waiting_doc.exists():
        raise FileNotFoundError(f"Required input not found: {waiting_doc}")

    if source_doc == waiting_doc:
        finalize_doc(waiting_doc, args)
        waiting_doc.rename(final_doc)
    else:
        finalize_doc(final_doc, args)

    update_process_control(process_control, requirement_dir)
    print(f"[OK] Wrote: {final_doc}")
    print(f"[OK] Kept: {tests_dir}")
    print(f"[OK] Updated: {process_control}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
