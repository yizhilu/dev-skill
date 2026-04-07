#!/usr/bin/env python3
"""
Prepare frontend task execution by confirming the implementation directory and
updating workflow state with V2 semantics.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from ai_writer import write_prompt_bundle
from prompt_builders import build_frontend_execution_prompt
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
        description="Prepare frontend task execution and update workflow state.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
    )
    parser.add_argument(
        "--frontend-dir",
        required=True,
        help="Existing frontend implementation directory path.",
    )
    parser.add_argument(
        "--owner",
        default="",
        help="Optional executor or owner name.",
    )
    return parser.parse_args()


def parse_frontend_task_list(task_list_path: Path) -> tuple[list[str], list[str]]:
    p0_tasks: list[str] = []
    all_tasks: list[str] = []

    for raw_line in task_list_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("| FT-"):
            cells = [cell.strip() for cell in line.strip("|").split("|")]
            if len(cells) < 3:
                continue
            task_id = cells[0]
            priority = cells[1]
            task_name = cells[2]
            task_desc = f"{task_id} {priority} {task_name}".strip()
            all_tasks.append(task_desc)
            if priority == "P0":
                p0_tasks.append(task_desc)
            continue
        if line.startswith("- FT-"):
            task_desc = line[2:].strip()
            all_tasks.append(task_desc)
            if " P0 " in f" {task_desc} ":
                p0_tasks.append(task_desc)
            continue

    return p0_tasks, all_tasks


def write_execution_prompt_bundle(
    *,
    requirement_dir: Path,
    frontend_dir: str,
    owner: str,
    frontend_task_doc: Path,
    frontend_task_list: Path,
) -> tuple[Path, Path]:
    p0_tasks, all_tasks = parse_frontend_task_list(frontend_task_list)
    output_dir = requirement_dir / "7-frontend-task"
    prompt_path = output_dir / "frontend-exec-prompt.md"
    metadata_path = output_dir / "frontend-exec-prompt.json"
    prompt = build_frontend_execution_prompt(
        requirement_dir=requirement_dir,
        requirement_name=requirement_dir.name,
        frontend_dir=frontend_dir,
        owner=owner,
        task_breakdown="\n".join(f"- {task}" for task in all_tasks) if all_tasks else "- 无任务拆分结果",
        p0_focus="\n".join(f"- {task}" for task in p0_tasks) if p0_tasks else "- 未识别到 P0 任务，请先补齐前端任务清单优先级",
        output_path_hint=str(frontend_task_doc.relative_to(requirement_dir.parent.parent)),
    )
    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "execution",
            "stage": "7-frontend-task",
            "frontend_dir": frontend_dir,
            "owner": owner or "待确认",
        },
    )
    return prompt_path, metadata_path


def update_frontend_task_doc(doc_path: Path, frontend_dir: str, owner: str) -> None:
    content = doc_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    content = replace_field(content, "任务负责人", owner or "待确认")
    content = replace_field(content, "现有前端实现目录路径", frontend_dir)
    content = replace_field(content, "代码目录/页面模块", frontend_dir)
    content = replace_field(content, "当前仍需注意但不阻塞开发的事项", "编码过程中需同步准备 `chrome-devtools` 页面验证。")
    content = replace_field(content, "前端任务是否完成", "否")
    content = replace_field(content, "P0 任务是否全部完成", "否")
    content = replace_field(content, "自测是否通过", "否")
    content = replace_field(content, "`chrome-devtools` 测试是否通过", "否")
    content = replace_field(content, "是否允许进入下一阶段", "否")
    content = replace_field(content, "若不允许，阻塞项有哪些", "前端页面尚未完成，`chrome-devtools` 测试尚未执行。")

    lines = content.splitlines()
    marker = "|  |  |  |  |  |"
    record = f"| {now} | 初始化前端执行准备 | {owner or '待确认'} | 进行中 | 已确认目录并开始执行 |"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            lines[index] = record
            break
    content = "\n".join(lines) + "\n"
    doc_path.write_text(content, encoding="utf-8")


def update_process_control(
    process_control_path: Path,
    requirement_dir: Path,
    frontend_dir: str,
    p0_tasks: list[str],
) -> None:
    content = process_control_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "frontend_task")
    gate_summary = build_consumption_gate_summary(requirement_dir, "frontend_task")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "frontend_task")
    p0_focus = "；".join(p0_tasks) if p0_tasks else "未识别到 P0 任务，请补齐前端任务清单优先级"

    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="7-frontend-task",
            current_status="进行中",
            next_stage="`7-frontend-task`",
            blocker="前端页面尚未完成，`chrome-devtools` 测试尚未执行",
            priority=f"优先完成 P0 页面任务：{p0_focus}",
            entered_by="`EXEC_FRONTEND_TASK`",
            reason="前端任务文档和清单已就绪，进入真实执行阶段",
            goal=f"在 `{frontend_dir}` 中完成前端页面改动并准备页面验证",
            inputs="`7-frontend-task/前端任务文档-待执行.md`, `7-frontend-task/前端任务清单.md`, 现有前端实现目录",
            outputs="真实前端代码改动、页面验证记录、执行期 AI prompt bundle",
            progress="50%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="`COMPLETE_FRONTEND_TASK`",
            stage_block_reason="前端页面和 `chrome-devtools` 验证尚未完成",
            execution_command="`EXEC_FRONTEND_TASK`",
            execution_result="已确认前端目录并初始化执行准备",
            produced_files="`7-frontend-task/前端任务文档-待执行.md`, `7-frontend-task/前端任务清单.md`, `7-frontend-task/frontend-exec-prompt.md`",
            blocker_resolution="完成 P0 页面任务并通过 `chrome-devtools` 测试",
            table_row="| 前端任务 | `7-frontend-task` | 是 / 否 | 进行中 | 是 | 否 | 编码与页面验证准备中 |",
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
    frontend_dir = Path(args.frontend_dir).resolve()
    process_control_path = requirement_dir / "0-process-control" / "process-control.md"
    frontend_doc = requirement_dir / "7-frontend-task" / "前端任务文档-待执行.md"
    frontend_list = requirement_dir / "7-frontend-task" / "前端任务清单.md"

    for path in [process_control_path, frontend_doc, frontend_list]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if not frontend_dir.exists():
        raise FileNotFoundError(f"Frontend implementation directory not found: {frontend_dir}")

    prompt_path, metadata_path = write_execution_prompt_bundle(
        requirement_dir=requirement_dir,
        frontend_dir=str(frontend_dir),
        owner=args.owner,
        frontend_task_doc=frontend_doc,
        frontend_task_list=frontend_list,
    )
    p0_tasks, _ = parse_frontend_task_list(frontend_list)
    update_frontend_task_doc(frontend_doc, str(frontend_dir), args.owner)
    update_process_control(process_control_path, requirement_dir, str(frontend_dir), p0_tasks)

    print(f"[OK] Prepared frontend execution in: {frontend_dir}")
    print(f"[OK] Wrote execution prompt: {prompt_path}")
    print(f"[OK] Wrote execution metadata: {metadata_path}")
    print(f"[OK] Updated: {frontend_doc}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: implement page changes and verify them, then use COMPLETE_FRONTEND_TASK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
