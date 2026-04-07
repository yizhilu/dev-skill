#!/usr/bin/env python3
"""
Confirm a detailed design draft only after validating that it is consumable by
development and testing stages.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from summary_utils import fill_stage_summary
from workflow_state import ProcessControlUpdate, apply_process_control_update, evaluate_document_readiness


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Confirm a detailed design draft only when it can support downstream stages.",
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
        raise ValueError("Detailed design document does not contain `## Stage Summary`.")
    summary_path.write_text(summary_content, encoding="utf-8")
    return summary_path


def confirm_doc(draft_path: Path, final_path: Path) -> tuple[Path, str]:
    content = draft_path.read_text(encoding="utf-8")
    readiness = evaluate_document_readiness("detailed_design", draft_path)
    if not readiness.allowed:
        raise ValueError(
            "Detailed design document is not ready for confirmation: "
            f"{readiness.blocker}"
        )

    content = content.replace("# 详细设计文档-待评审", "# 详细设计文档-已确定", 1)
    content = content.replace("- 是否可以开始开发：否", "- 是否可以开始开发：是", 1)
    content = content.replace("- 如不能开始开发，阻塞项有哪些：详细设计文档仍待评审确认。", "- 如不能开始开发，阻塞项有哪些：", 1)
    content = fill_stage_summary(
        content,
        conclusion="详细设计阶段已定稿，可作为 DB、后端、前端和测试任务的正式依据。",
        confirmed_inputs="已确定需求、原型、架构与详细设计评审结论。",
        outputs="`4-detailed-design/详细设计文档-已确定.md`, `4-detailed-design/stage-summary.md`",
        next_stage_points="数据库设计、接口细节、事务边界、异常处理、测试验证和实现落点。",
        risks="若实现过程中影响接口、数据结构或事务边界，需要回退详细设计并同步回看架构。",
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
            current_stage="4-detailed-design",
            current_status="已完成",
            next_stage="`5-db-task` 或后续显式阶段命令",
            blocker="无",
            priority="执行 `CHECK_PROCESS`，再进入 DB、后端、前端或其他显式下游阶段",
            entered_by="`CONFIRM_DETAILED_DESIGN`",
            reason="详细设计文档已通过可消费性校验并确认定稿",
            goal="将详细设计冻结为开发与测试阶段的正式依据",
            inputs="`4-detailed-design/详细设计文档-待评审.md`",
            outputs="`4-detailed-design/详细设计文档-已确定.md`, `4-detailed-design/stage-summary.md`",
            progress="100%",
            stage_done="是",
            stage_next_allowed="是",
            next_command="`CHECK_PROCESS`",
            stage_block_reason="",
            execution_command="`CONFIRM_DETAILED_DESIGN`",
            execution_result="详细设计文档已通过下游消费校验并确认定稿",
            produced_files="`4-detailed-design/详细设计文档-已确定.md`, `4-detailed-design/stage-summary.md`",
            blocker_resolution="",
            table_row="| 详细设计 | `4-detailed-design` | 是 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
            consumed_inputs="需求文档、原型文档和架构文档已用于详细设计评审收口。",
            gate_summary=readiness_summary,
            gate_resolution="无",
        ),
        now,
    )
    content = content.replace(
        "| 详细设计 | `4-detailed-design` | 是 | 未开始 | 是 | 否 | 等待显式命令 |",
        "| 详细设计 | `4-detailed-design` | 是 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
        1,
    )
    content = content.replace(
        "| 详细设计 | `4-detailed-design` | 是 | 待评审 | 是 | 否 | AI 驱动生成 |",
        "| 详细设计 | `4-detailed-design` | 是 | 已完成 | 是 | 是 | 已通过下游消费校验 |",
        1,
    )
    content = content.replace(
        "| 数据库任务 | `5-db-task` | 是 / 否 | 未开始 / 已跳过 | 否 | 否 |  |",
        "| 数据库任务 | `5-db-task` | 是 / 否 | 未开始 / 已跳过 | 是 | 否 | 等待显式命令 |",
        1,
    )

    process_control_path.write_text(content, encoding="utf-8")


def main() -> int:
    args = parse_args()
    requirement_dir = Path(args.requirement_dir).resolve()
    draft_path = requirement_dir / "4-detailed-design" / "详细设计文档-待评审.md"
    final_path = requirement_dir / "4-detailed-design" / "详细设计文档-已确定.md"
    process_control_path = requirement_dir / "0-process-control" / "process-control.md"

    if not process_control_path.exists():
        raise FileNotFoundError(f"process-control.md not found: {process_control_path}")
    if not draft_path.exists():
        raise FileNotFoundError(f"Draft detailed design document not found: {draft_path}")
    if final_path.exists():
        raise FileExistsError(f"Finalized detailed design document already exists: {final_path}")

    summary_path, readiness_summary = confirm_doc(draft_path, final_path)
    update_process_control(process_control_path, readiness_summary)

    print(f"[OK] Wrote: {final_path}")
    print(f"[OK] Wrote: {summary_path}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: run CHECK_PROCESS before entering the next stage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
