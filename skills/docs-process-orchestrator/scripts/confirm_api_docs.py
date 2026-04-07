#!/usr/bin/env python3
"""
Confirm an API docs draft only after validating that it is consumable by
test-case and api-test stages.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from summary_utils import fill_stage_summary
from workflow_state import ProcessControlUpdate, apply_process_control_update, evaluate_document_readiness


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Confirm an API docs draft only when it can support downstream stages.",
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
        raise ValueError("API docs document does not contain `## Stage Summary`.")
    summary_path.write_text(summary_content, encoding="utf-8")
    return summary_path


def finalize_doc(draft_path: Path, final_path: Path) -> tuple[Path, str]:
    content = draft_path.read_text(encoding="utf-8")
    readiness = evaluate_document_readiness("api_docs", draft_path)
    if not readiness.allowed:
        raise ValueError(
            "API docs document is not ready for confirmation: "
            f"{readiness.blocker}"
        )

    content = content.replace("# 接口文档-待评审", "# 接口文档-已确定", 1)
    content = content.replace("- **是否允许作为测试和联调依据**：否", "- **是否允许作为测试和联调依据**：是", 1)
    content = fill_stage_summary(
        content,
        conclusion="接口文档已定稿，可作为联调和接口测试的正式依据。",
        confirmed_inputs="已确定详细设计、后端实现结果与接口评审结论。",
        outputs="`8-api-docs/接口文档-已确定.md`, `8-api-docs/stage-summary.md`。",
        next_stage_points="接口路径、请求参数、响应断言、错误码、鉴权方式和联调注意事项。",
        risks="若接口字段、错误码或鉴权方式变化，需要回退接口文档并同步回看测试用例和接口测试。",
    )
    final_path.write_text(content, encoding="utf-8")
    draft_path.unlink()
    summary_path = write_stage_summary(final_path.parent, content)
    return summary_path, readiness.summary


def update_process_control(process_control_path: Path, readiness_summary: str) -> None:
    content = process_control_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="8-api-docs",
            current_status="已完成",
            next_stage="`9-test-case` 或后续显式阶段命令",
            blocker="无",
            priority="执行 `CHECK_PROCESS`，再进入测试用例或其他显式下游阶段",
            entered_by="`CONFIRM_API_DOCS`",
            reason="接口文档已通过可消费性校验并确认定稿",
            goal="将接口文档冻结为联调和接口测试的正式依据",
            inputs="`8-api-docs/接口文档-待评审.md`",
            outputs="`8-api-docs/接口文档-已确定.md`, `8-api-docs/stage-summary.md`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`CONFIRM_API_DOCS`",
            execution_result="接口文档已通过下游消费校验并确认定稿",
            produced_files="`8-api-docs/接口文档-已确定.md`, `8-api-docs/stage-summary.md`",
            blocker_resolution="",
            table_row="| 接口文档 | `8-api-docs` | 是 / 否 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
            consumed_inputs="详细设计文档与后端任务文档已用于接口文档评审收口。",
            gate_summary=readiness_summary,
            gate_resolution="无",
        ),
        now,
    )
    content = content.replace(
        "| 接口文档 | `8-api-docs` | 是 / 否 | 待评审 | 是 | 否 | AI 驱动生成 |",
        "| 接口文档 | `8-api-docs` | 是 / 否 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
        1,
    )
    content = content.replace(
        "| 测试用例 | `9-test-case` | 是 / 否 | 未开始 / 已跳过 | 否 | 否 |  |",
        "| 测试用例 | `9-test-case` | 是 / 否 | 未开始 / 已跳过 | 是 | 否 | 等待显式命令 |",
        1,
    )

    process_control_path.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    requirement_dir = Path(args.requirement_dir).resolve()
    draft_path = requirement_dir / "8-api-docs" / "接口文档-待评审.md"
    final_path = requirement_dir / "8-api-docs" / "接口文档-已确定.md"
    process_control_path = requirement_dir / "0-process-control" / "process-control.md"

    for path in [draft_path, process_control_path]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if final_path.exists():
        raise FileExistsError(f"Final API docs already exist: {final_path}")

    summary_path, readiness_summary = finalize_doc(draft_path, final_path)
    update_process_control(process_control_path, readiness_summary)

    print(f"[OK] Wrote: {final_path}")
    print(f"[OK] Wrote: {summary_path}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: run CHECK_PROCESS before entering the next stage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
