#!/usr/bin/env python3
"""
Prepare backend task execution by confirming the implementation directory,
initializing test scaffolding, and updating workflow state with V2 semantics.
"""

from __future__ import annotations

import argparse
import shutil
from datetime import datetime
from pathlib import Path

from ai_writer import write_prompt_bundle
from prompt_builders import build_backend_execution_prompt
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
        description="Prepare backend task execution and initialize test scaffolding.",
    )
    parser.add_argument(
        "--requirement-dir",
        required=True,
        help="Requirement directory under docs/",
    )
    parser.add_argument(
        "--backend-dir",
        required=True,
        help="Existing backend implementation directory path.",
    )
    parser.add_argument(
        "--owner",
        default="",
        help="Optional executor or owner name.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite generated test scaffolding if it already exists",
    )
    return parser.parse_args()


def copy_test_template(template_dir: Path, target_dir: Path, force: bool) -> None:
    if target_dir.exists():
        if not force:
            return
        shutil.rmtree(target_dir)
    shutil.copytree(template_dir, target_dir)


def parse_backend_task_list(task_list_path: Path) -> tuple[list[str], list[str]]:
    p0_tasks: list[str] = []
    all_tasks: list[str] = []

    for raw_line in task_list_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("| BT-"):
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
        if line.startswith("- BT-"):
            task_desc = line[2:].strip()
            all_tasks.append(task_desc)
            if " P0 " in f" {task_desc} ":
                p0_tasks.append(task_desc)
            continue

    return p0_tasks, all_tasks


def write_execution_prompt_bundle(
    *,
    requirement_dir: Path,
    backend_dir: str,
    owner: str,
    backend_task_doc: Path,
    backend_task_list: Path,
) -> tuple[Path, Path]:
    p0_tasks, all_tasks = parse_backend_task_list(backend_task_list)
    output_dir = requirement_dir / "6-backend-task"
    prompt_path = output_dir / "backend-exec-prompt.md"
    metadata_path = output_dir / "backend-exec-prompt.json"
    prompt = build_backend_execution_prompt(
        requirement_dir=requirement_dir,
        requirement_name=requirement_dir.name,
        backend_dir=backend_dir,
        owner=owner,
        task_breakdown="\n".join(f"- {task}" for task in all_tasks) if all_tasks else "- 无任务拆分结果",
        p0_focus="\n".join(f"- {task}" for task in p0_tasks) if p0_tasks else "- 未识别到 P0 任务，请先补齐任务清单优先级",
        output_path_hint=str(backend_task_doc.relative_to(requirement_dir.parent.parent)),
    )
    write_prompt_bundle(
        prompt=prompt,
        prompt_path=prompt_path,
        metadata_path=metadata_path,
        metadata={
            "mode": "execution",
            "stage": "6-backend-task",
            "backend_dir": backend_dir,
            "owner": owner or "待确认",
        },
    )
    return prompt_path, metadata_path


def update_backend_task_doc(doc_path: Path, backend_dir: str, owner: str) -> None:
    content = doc_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    content = replace_field(content, "任务负责人", owner or "待确认")
    content = replace_field(content, "现有后端实现目录路径", backend_dir)
    content = replace_field(content, "代码目录/模块", backend_dir)
    content = replace_field(content, "当前仍需注意但不阻塞开发的事项", "编码过程中需同步补齐 `Pytest + Requests` 测试脚本。")
    content = replace_field(content, "实际执行命令", "待编码完成后补充")
    content = replace_field(content, "执行结果摘要", "当前处于后端执行中，待补充真实执行结果。")
    content = replace_field(content, "后端任务是否完成", "否")
    content = replace_field(content, "P0 任务是否全部完成", "否")
    content = replace_field(content, "自测是否通过", "否")
    content = replace_field(content, "是否允许进入下一阶段", "否")
    content = replace_field(content, "若不允许，阻塞项有哪些", "后端代码尚未完成，测试脚本尚未执行。")

    lines = content.splitlines()
    marker = "|  |  |  |  |  |"
    record = f"| {now} | 初始化后端执行准备与测试脚手架 | {owner or '待确认'} | 进行中 | 已确认目录并开始执行 |"
    for index, line in enumerate(lines):
        if line.strip() == marker:
            lines[index] = record
            break
    content = "\n".join(lines) + "\n"
    doc_path.write_text(content, encoding="utf-8")


def update_process_control(
    process_control_path: Path,
    requirement_dir: Path,
    backend_dir: str,
    p0_tasks: list[str],
) -> None:
    content = process_control_path.read_text(encoding="utf-8")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    consumed_inputs = build_consumption_inputs_text(requirement_dir, "backend_task")
    gate_summary = build_consumption_gate_summary(requirement_dir, "backend_task")
    gate_resolution = build_consumption_resolution_hint(requirement_dir, "backend_task")
    p0_focus = "；".join(p0_tasks) if p0_tasks else "未识别到 P0 任务，请补齐后端任务清单优先级"

    content = apply_process_control_update(
        content,
        ProcessControlUpdate(
            current_stage="6-backend-task",
            current_status="进行中",
            next_stage="`6-backend-task`",
            blocker="后端代码尚未完成，测试脚本尚未执行",
            priority=f"优先完成 P0 任务：{p0_focus}",
            entered_by="`EXEC_BACKEND_TASK`",
            reason="后端任务文档和清单已就绪，进入真实执行阶段",
            goal=f"在 `{backend_dir}` 中完成后端代码改动并准备测试执行",
            inputs="`6-backend-task/后端任务文档-待执行.md`, `6-backend-task/后端任务清单.md`, 现有后端实现目录",
            outputs="真实代码改动、测试脚本目录、执行记录、执行期 AI prompt bundle",
            progress="50%",
            stage_done="否",
            stage_next_allowed="否",
            next_command="`COMPLETE_BACKEND_TASK`",
            stage_block_reason="后端代码和测试脚本尚未完成真实执行验证",
            execution_command="`EXEC_BACKEND_TASK`",
            execution_result="已确认后端目录并初始化执行准备",
            produced_files="`6-backend-task/后端任务文档-待执行.md`, `6-backend-task/后端任务清单.md`, `6-backend-task/backend-exec-prompt.md`, `10-api-test/tests/`",
            blocker_resolution="完成 P0 代码改动并实际执行测试脚本",
            table_row="| 后端任务 | `6-backend-task` | 是 / 否 | 进行中 | 是 | 否 | 编码与测试准备中 |",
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
    backend_dir = Path(args.backend_dir).resolve()
    process_control_path = requirement_dir / "0-process-control" / "process-control.md"
    backend_doc = requirement_dir / "6-backend-task" / "后端任务文档-待执行.md"
    backend_list = requirement_dir / "6-backend-task" / "后端任务清单.md"
    test_template_dir = requirement_dir.parent / "0-template" / "test-script-template"
    test_target_dir = requirement_dir / "10-api-test" / "tests"

    for path in [process_control_path, backend_doc, backend_list, test_template_dir]:
        if not path.exists():
            raise FileNotFoundError(f"Required input not found: {path}")
    if not backend_dir.exists():
        raise FileNotFoundError(f"Backend implementation directory not found: {backend_dir}")

    copy_test_template(test_template_dir, test_target_dir, args.force)
    prompt_path, metadata_path = write_execution_prompt_bundle(
        requirement_dir=requirement_dir,
        backend_dir=str(backend_dir),
        owner=args.owner,
        backend_task_doc=backend_doc,
        backend_task_list=backend_list,
    )
    p0_tasks, _ = parse_backend_task_list(backend_list)
    update_backend_task_doc(backend_doc, str(backend_dir), args.owner)
    update_process_control(process_control_path, requirement_dir, str(backend_dir), p0_tasks)

    print(f"[OK] Prepared backend execution in: {backend_dir}")
    print(f"[OK] Initialized test scaffolding: {test_target_dir}")
    print(f"[OK] Wrote execution prompt: {prompt_path}")
    print(f"[OK] Wrote execution metadata: {metadata_path}")
    print(f"[OK] Updated: {backend_doc}")
    print(f"[OK] Updated: {process_control_path}")
    print("[OK] Next action: implement code changes and run tests, then use COMPLETE_BACKEND_TASK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
