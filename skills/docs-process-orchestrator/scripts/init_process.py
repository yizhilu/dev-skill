#!/usr/bin/env python3
"""
Initialize a docs workflow requirement directory from the project templates.

Example:
    python3 skills/docs-process-orchestrator/scripts/init_process.py \
        --name "意见反馈" \
        --type NEW_FEATURE
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path


STAGE_DIRS = [
    "0-process-control",
    "1-requirements",
    "2-prototype",
    "3-architecture",
    "4-detailed-design",
    "5-db-task",
    "6-backend-task",
    "7-frontend-task",
    "8-api-docs",
    "9-test-case",
    "10-api-test",
]


TYPE_TO_LEVEL = {
    "NEW_FEATURE": "Level-1",
    "HOTFIX_BUG": "Level-2",
    "MINOR_CHANGE": "Level-2",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a docs workflow requirement directory.",
    )
    parser.add_argument("--name", required=True, help="Requirement directory name")
    parser.add_argument(
        "--type",
        required=True,
        choices=sorted(TYPE_TO_LEVEL.keys()),
        help="Requirement task type",
    )
    parser.add_argument("--owner", default="", help="Optional owner name")
    parser.add_argument(
        "--docs-root",
        default="docs",
        help="Project docs root directory (default: docs)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite process-control.md if it already exists",
    )
    return parser.parse_args()


def render_process_control(
    template_path: Path,
    requirement_name: str,
    requirement_dir: str,
    owner: str,
    task_type: str,
) -> str:
    content = template_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    level = TYPE_TO_LEVEL[task_type]

    replacements = {
        "- **需求名称**：": f"- **需求名称**：{requirement_name}",
        "- **需求目录**：": f"- **需求目录**：{requirement_dir}",
        "- **负责人**：": f"- **负责人**：{owner}",
        "- **任务类型**：`NEW_FEATURE` / `HOTFIX_BUG` / `MINOR_CHANGE`": f"- **任务类型**：`{task_type}`",
        "- **流程等级**：`Level-1` / `Level-2`": f"- **流程等级**：`{level}`",
        "- **当前阶段状态**：未开始 / 进行中 / 待评审 / 待执行 / 已完成 / 已阻塞 / 已跳过": "- **当前阶段状态**：进行中",
        "- **创建时间**：": f"- **创建时间**：{now}",
        "- **最近更新时间**：": f"- **最近更新时间**：{now}",
        "- **当前任务类型**：": f"- **当前任务类型**：`{task_type}`",
        "- **当前流程等级**：": f"- **当前流程等级**：`{level}`",
        "- **是否允许裁剪**：是 / 否": f"- **是否允许裁剪**：{'否' if level == 'Level-1' else '是'}",
        "- **当前可推进阶段**：": "- **当前可推进阶段**：`1-requirements`",
        "- **当前主要阻塞点**：": "- **当前主要阻塞点**：需求尚未开始",
        "- **本轮优先事项**：": "- **本轮优先事项**：执行 `START_REQUIREMENT`",
        "- **进入本阶段的命令**：": "- **进入本阶段的命令**：`INIT_PROCESS [TYPE:NEW/BUG]`",
        "- **进入本阶段的原因**：": "- **进入本阶段的原因**：初始化流程",
        "- **本阶段目标**：": "- **本阶段目标**：建立目录、初始化状态、确定流程等级",
        "- **本阶段输入**：": "- **本阶段输入**：需求名称、任务类型、项目默认流程配置",
        "- **本阶段输出**：": "- **本阶段输出**：目录结构、`process-control.md`、下一步建议",
        "- **当前完成度**：": "- **当前完成度**：100%",
        "- **是否完成本阶段**：是 / 否": "- **是否完成本阶段**：是",
        "- **是否允许进入下一阶段**：是 / 否": "- **是否允许进入下一阶段**：是",
        "- **下一步建议命令**：": "- **下一步建议命令**：`START_REQUIREMENT`",
        "- **若不允许进入，原因**：": "- **若不允许进入，原因**：",
        "- **操作时间**：": f"- **操作时间**：{now}",
        "- **执行命令**：": "- **执行命令**：`INIT_PROCESS [TYPE:NEW/BUG]`",
        "- **执行结论**：": "- **执行结论**：已完成流程初始化",
        "- **产出文件**：": "- **产出文件**：`0-process-control/process-control.md`",
        "- **是否更新状态表**：是 / 否": "- **是否更新状态表**：是",
    }

    for source, target in replacements.items():
        content = content.replace(source, target, 1)

    content = content.replace(
        "## 2. 当前状态机\n\n- **当前阶段**：\n- **当前阶段状态**：",
        "## 2. 当前状态机\n\n- **当前阶段**：`0-process-control`\n- **当前阶段状态**：",
        1,
    )
    content = content.replace(
        "## 5. 当前阶段控制\n\n- **当前阶段**：\n- **进入本阶段的命令**：",
        "## 5. 当前阶段控制\n\n- **当前阶段**：`0-process-control`\n- **进入本阶段的命令**：",
        1,
    )
    if "## 6. 当前阶段控制" in content:
        content = content.replace(
            "## 6. 当前阶段控制\n\n- **当前阶段**：\n- **进入本阶段的命令**：",
            "## 6. 当前阶段控制\n\n- **当前阶段**：`0-process-control`\n- **进入本阶段的命令**：",
            1,
        )
    content = content.replace(
        "- **是否允许进入下一阶段**：是 / 否\n- **下一步建议命令**：\n- **若不允许进入，原因**：",
        "- **是否允许进入下一阶段**：是\n- **下一步建议命令**：`START_REQUIREMENT`\n- **若不允许进入，原因**：",
        1,
    )
    content = content.replace(
        "| 流程控制 | `0-process-control` | 是 | 进行中 | 是 | 否 |  |",
        "| 流程控制 | `0-process-control` | 是 | 已完成 | 是 | 是 | 已初始化 |",
        1,
    )
    content = content.replace(
        "| 需求确认 | `1-requirements` | 是 | 未开始 | 否 | 否 |  |",
        "| 需求确认 | `1-requirements` | 是 | 未开始 | 是 | 否 | 下一步阶段 |",
        1,
    )

    return content


def main() -> int:
    args = parse_args()

    docs_root = Path(args.docs_root).resolve()
    template_path = docs_root / "0-template" / "process-control-template.md"
    if not template_path.exists():
        raise FileNotFoundError(f"Template not found: {template_path}")

    requirement_root = docs_root / args.name
    requirement_root.mkdir(parents=True, exist_ok=True)
    for stage_dir in STAGE_DIRS:
        (requirement_root / stage_dir).mkdir(exist_ok=True)

    process_control_path = requirement_root / "0-process-control" / "process-control.md"
    if process_control_path.exists() and not args.force:
        raise FileExistsError(
            f"{process_control_path} already exists. Use --force to overwrite it."
        )

    content = render_process_control(
        template_path=template_path,
        requirement_name=args.name,
        requirement_dir=str(requirement_root.relative_to(Path.cwd())),
        owner=args.owner,
        task_type=args.type,
    )
    process_control_path.write_text(content, encoding="utf-8")

    print(f"[OK] Initialized requirement: {requirement_root}")
    print(f"[OK] Wrote: {process_control_path}")
    print(f"[OK] Next command: START_REQUIREMENT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
