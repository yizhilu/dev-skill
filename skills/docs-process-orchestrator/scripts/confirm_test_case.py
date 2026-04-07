#!/usr/bin/env python3
"""
Confirm a test case draft only after validating that it is consumable by
the api-test stage.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from summary_utils import fill_stage_summary
from workflow_state import ProcessControlUpdate, apply_process_control_update, evaluate_document_readiness


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Confirm a test case draft only when it can support downstream stages.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
    )
    return parser.parse_args()


def extract_stage_summary(content: str) -> str:
    heading = "## Stage Summary"
    if heading not in content:
        return ""
    summary = content.split(heading, 1)[1].strip()
    return f"{heading}\n\n{summary}\n"


def write_stage_summary(stage_dir: Path, content: str) -> Path:
    summary_path = stage_dir / "stage-summary.md"
    summary_content = extract_stage_summary(content)
    if not summary_content:
        raise ValueError("Test-case document does not contain `## Stage Summary`.")
    summary_path.write_text(summary_content, encoding="utf-8")
    return summary_path


def finalize_doc(draft: Path, final: Path) -> tuple[Path, str]:
    content = draft.read_text(encoding="utf-8")
    readiness = evaluate_document_readiness("test_case", draft)
    if not readiness.allowed:
        raise ValueError(
            "Test-case document is not ready for confirmation: "
            f"{readiness.blocker}"
        )

    content = content.replace("# 测试用例文档-待评审", "# 测试用例文档-已确定", 1)
    content = content.replace("- **是否允许作为测试执行依据**：否", "- **是否允许作为测试执行依据**：是", 1)
    content = fill_stage_summary(
        content,
        conclusion="测试用例文档已定稿，可作为接口测试与回归验证的正式依据。",
        confirmed_inputs="已确定需求、设计、接口文档和测试评审结论。",
        outputs="`9-test-case/测试用例文档-已确定.md`, `9-test-case/stage-summary.md`。",
        next_stage_points="P0 用例映射、执行步骤、预期结果、测试数据、环境和报告输出。",
        risks="若接口或实现变更，需要回退测试用例并同步回看接口测试文档。",
    )
    final.write_text(content, encoding="utf-8")
    draft.unlink()
    summary_path = write_stage_summary(final.parent, content)
    return summary_path, readiness.summary


def update_process_control(process_control: Path, readiness_summary: str) -> None:
    content = process_control.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="9-test-case",
            current_status="已完成",
            next_stage="`10-api-test` 或后续显式阶段命令",
            blocker="无",
            priority="执行 `CHECK_PROCESS`，再进入接口测试或其他显式下游阶段",
            entered_by="`CONFIRM_TEST_CASE`",
            reason="测试用例文档已通过可消费性校验并确认定稿",
            goal="将测试用例冻结为接口测试与回归验证的正式依据",
            inputs="`9-test-case/测试用例文档-待评审.md`",
            outputs="`9-test-case/测试用例文档-已确定.md`, `9-test-case/stage-summary.md`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`CONFIRM_TEST_CASE`",
            execution_result="测试用例文档已通过下游消费校验并确认定稿",
            produced_files="`9-test-case/测试用例文档-已确定.md`, `9-test-case/stage-summary.md`",
            blocker_resolution="",
            table_row="| 测试用例 | `9-test-case` | 是 / 否 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
            consumed_inputs="需求文档、详细设计文档和接口文档已用于测试用例评审收口。",
            gate_summary=readiness_summary,
            gate_resolution="无",
        ),
        now,
    )
    content = content.replace(
        "| 测试用例 | `9-test-case` | 是 / 否 | 待评审 | 是 | 否 | AI 驱动生成 |",
        "| 测试用例 | `9-test-case` | 是 / 否 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
        1,
    )
    content = content.replace(
        "| 接口测试 | `10-api-test` | 是 / 否 | 未开始 / 已跳过 | 否 | 否 |  |",
        "| 接口测试 | `10-api-test` | 是 / 否 | 未开始 / 已跳过 | 是 | 否 | 等待显式命令 |",
        1,
    )
    process_control.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    requirement_dir = Path(args.requirement_dir).resolve()
    draft = requirement_dir / "9-test-case" / "测试用例文档-待评审.md"
    final = requirement_dir / "9-test-case" / "测试用例文档-已确定.md"
    process_control = requirement_dir / "0-process-control" / "process-control.md"
    for path in [draft, process_control]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if final.exists():
        raise FileExistsError(f"Final test case doc already exists: {final}")

    summary_path, readiness_summary = finalize_doc(draft, final)
    update_process_control(process_control, readiness_summary)
    print(f"[OK] Wrote: {final}")
    print(f"[OK] Wrote: {summary_path}")
    print(f"[OK] Updated: {process_control}")
    print("[OK] Next action: run CHECK_PROCESS before entering the next stage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
