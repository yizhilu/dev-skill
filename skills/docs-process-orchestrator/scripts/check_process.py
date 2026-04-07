#!/usr/bin/env python3
"""
Read a process-control.md file and print a stable workflow summary.

V2 version:
- Does not trust "file exists" as sufficient gate evidence
- Evaluates whether upstream documents are actually consumable
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from workflow_state import evaluate_consumption_gate, normalize_stage_name


FIELD_PATTERNS = {
    "需求名称": r"- \*\*需求名称\*\*：(.*)",
    "需求目录": r"- \*\*需求目录\*\*：(.*)",
    "任务类型": r"- \*\*任务类型\*\*：(.*)",
    "流程等级": r"- \*\*流程等级\*\*：(.*)",
    "当前阶段": r"- \*\*当前阶段\*\*：(.*)",
    "当前阶段状态": r"- \*\*当前阶段状态\*\*：(.*)",
    "当前可推进阶段": r"- \*\*当前可推进阶段\*\*：(.*)",
    "当前主要阻塞点": r"- \*\*当前主要阻塞点\*\*：(.*)",
    "本轮优先事项": r"- \*\*本轮优先事项\*\*：(.*)",
    "下一步建议命令": r"- \*\*下一步建议命令\*\*：(.*)",
    "是否允许进入下一阶段": r"- \*\*是否允许进入下一阶段\*\*：(.*)",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Print a stable summary from process-control.md",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory that contains 0-process-control/process-control.md",
    )
    return parser.parse_args()


def normalize(value: str) -> str:
    return value.strip() or "(empty)"


def extract_field(content: str, pattern: str) -> str:
    match = re.search(pattern, content)
    if not match:
        return "(missing)"
    return normalize(match.group(1))


def extract_blockers(content: str) -> list[str]:
    marker = "### 当前阻塞项"
    if marker not in content:
        return []

    segment = content.split(marker, 1)[1]
    if "### 解除条件" in segment:
        segment = segment.split("### 解除条件", 1)[0]

    blockers: list[str] = []
    for line in segment.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        item = stripped[2:].strip()
        if not item or item.endswith("："):
            continue
        value = item.split("：", 1)[1].strip() if "：" in item else item
        if not value:
            continue
        blockers.append(value)
    return blockers


def build_recommendation(
    fields: dict[str, str],
    blockers: list[str],
    gate_allowed: bool,
    gate_reason: str,
) -> tuple[str, str]:
    current_stage = fields["当前阶段"]
    next_command = fields["下一步建议命令"]

    if not gate_allowed:
        return (
            next_command,
            f"当前阶段 `{current_stage}` 的上游文档尚不可消费：{gate_reason}",
        )
    if blockers:
        return (
            next_command,
            "虽然上游文档已可消费，但当前阶段仍有显式阻塞项，需要先完成当前阶段闭环。",
        )
    return (
        next_command,
        f"当前阶段 `{current_stage}` 的上游文档已满足消费条件，可继续按建议命令推进。",
    )


def main() -> int:
    args = parse_args()
    requirement_dir = Path(args.requirement_dir).resolve()
    process_control = requirement_dir / "0-process-control" / "process-control.md"
    if not process_control.exists():
        raise FileNotFoundError(f"process-control.md not found: {process_control}")

    content = process_control.read_text(encoding="utf-8")
    fields = {name: extract_field(content, pattern) for name, pattern in FIELD_PATTERNS.items()}
    blockers = extract_blockers(content)
    current_stage = normalize_stage_name(fields["当前阶段"])

    gate_result = evaluate_consumption_gate(requirement_dir, current_stage)
    recommendation, rationale = build_recommendation(
        fields,
        blockers,
        gate_result.allowed,
        gate_result.reason,
    )

    print("# Process Summary")
    print(f"- 需求名称: {fields['需求名称']}")
    print(f"- 需求目录: {fields['需求目录']}")
    print(f"- 任务类型: {fields['任务类型']}")
    print(f"- 流程等级: {fields['流程等级']}")
    print(f"- 当前阶段: {fields['当前阶段']}")
    print(f"- 当前阶段状态: {fields['当前阶段状态']}")
    print(f"- 当前可推进阶段: {fields['当前可推进阶段']}")
    print(f"- 下一步建议命令: {fields['下一步建议命令']}")
    print("")
    print("# Consumption Gate")
    print(f"- 是否满足文档消费门禁: {'是' if gate_result.allowed else '否'}")
    print(f"- 门禁摘要: {gate_result.gate_summary}")
    print(f"- 门禁结论: {gate_result.reason}")
    print(f"- 当前阶段消费依据: {gate_result.consumed_inputs}")
    print(f"- 解除建议: {gate_result.resolution_hint}")
    print("")
    print("# Status")
    print(f"- 当前主要阻塞点: {fields['当前主要阻塞点']}")
    print(f"- 本轮优先事项: {fields['本轮优先事项']}")
    print("")
    print("# Recommendation")
    print(f"- 推荐动作: {recommendation}")
    print(f"- 推荐理由: {rationale}")
    print("")
    print("# Blockers")
    if blockers:
        for blocker in blockers:
            print(f"- {blocker}")
    elif gate_result.blocker != "无":
        print(f"- {gate_result.blocker}")
    else:
        print("- None")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
