from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from stage_contracts import StageContract, UpstreamInput, get_stage_contract


@dataclass
class ProcessControlUpdate:
    current_stage: str
    current_status: str
    next_stage: str
    blocker: str
    priority: str
    entered_by: str
    reason: str
    goal: str
    inputs: str
    outputs: str
    progress: str
    stage_done: str
    stage_next_allowed: str
    next_command: str
    stage_block_reason: str
    execution_command: str
    execution_result: str
    produced_files: str
    blocker_resolution: str
    table_row: str
    consumed_inputs: str = ""
    gate_summary: str = ""
    gate_resolution: str = ""


@dataclass(frozen=True)
class ArtifactStatus:
    stage: str
    artifact: str
    summary_path: Path | None
    body_path: Path | None
    summary_exists: bool
    body_exists: bool
    body_required: bool
    key_sections: tuple[str, ...]
    missing_sections: tuple[str, ...]


@dataclass(frozen=True)
class ConsumptionGateResult:
    stage: str
    allowed: bool
    blocker: str
    reason: str
    consumed_inputs: str
    gate_summary: str
    resolution_hint: str
    artifact_statuses: tuple[ArtifactStatus, ...]


@dataclass(frozen=True)
class DocumentReadinessResult:
    stage: str
    allowed: bool
    blocker: str
    summary: str
    missing_headings: tuple[str, ...]
    placeholder_issues: tuple[str, ...]
    unresolved_items: tuple[str, ...]


ARTIFACT_FILE_NAMES: dict[str, tuple[str, ...]] = {
    "requirement": ("需求文档-已确定.md", "需求文档-待评审.md"),
    "prototype": ("原型文档-已确定.md", "原型文档-待评审.md"),
    "architecture": ("架构文档-已确定.md", "架构文档-待评审.md"),
    "detailed_design": ("详细设计文档-已确定.md", "详细设计文档-待评审.md"),
    "db_task": ("数据库任务文档-已完成.md", "数据库任务文档-待执行.md"),
    "backend_task": ("后端任务文档-已完成.md", "后端任务文档-待执行.md"),
    "frontend_task": ("前端任务文档-已完成.md", "前端任务文档-待执行.md"),
    "api_docs": ("接口文档-已确定.md", "接口文档-待评审.md"),
    "test_case": ("测试用例文档-已确定.md", "测试用例文档-待评审.md"),
    "api_test": ("接口测试文档-已完成.md", "接口测试文档-待执行.md"),
    "delivery_summary": ("交付总结.md",),
}

SUMMARY_FILE_CANDIDATES: dict[str, tuple[str, ...]] = {
    "requirement": ("stage-summary.md", "requirement-summary.md"),
    "prototype": ("stage-summary.md", "prototype-summary.md"),
    "architecture": ("stage-summary.md", "architecture-summary.md"),
    "detailed_design": ("stage-summary.md", "detailed-design-summary.md"),
    "db_task": ("stage-summary.md", "db-task-summary.md"),
    "backend_task": ("stage-summary.md", "backend-task-summary.md"),
    "frontend_task": ("stage-summary.md", "frontend-task-summary.md"),
    "api_docs": ("stage-summary.md", "api-docs-summary.md"),
    "test_case": ("stage-summary.md", "test-case-summary.md"),
    "api_test": ("stage-summary.md", "api-test-summary.md"),
    "delivery_summary": ("stage-summary.md",),
}

DOCUMENT_REQUIRED_HEADINGS: dict[str, tuple[str, ...]] = {
    "requirement": (
        "## 2. 本次需求范围",
        "## 3. 角色与使用场景",
        "## 4. 功能理解",
        "## 5. 业务对象与关键数据",
        "## 6. 业务规则理解",
        "## 9. 假设与边界",
        "## 10. 待确认问题",
        "## 11. 建议验收标准",
        "## Stage Summary",
    ),
    "prototype": (
        "## 2. 页面清单",
        "## 3. 页面入口与导航关系",
        "## 4. 页面详细设计",
        "## 7. 交互与状态设计",
        "## 8. 角色差异与权限展示",
        "## 9. 与后续设计的衔接",
        "## 10. 待确认项",
        "## 11. 评审结论",
        "## Stage Summary",
    ),
    "architecture": (
        "## 2. 总体方案概览",
        "## 3. 模块划分与职责",
        "## 4. 核心流程设计",
        "## 6. 数据模型设计",
        "## 7. 接口与服务设计",
        "## 9. 风险与边界",
        "## 10. 评审结论",
        "## Stage Summary",
    ),
    "detailed_design": (
        "## 2. 模块落地设计",
        "## 3. 流程图设计",
        "## 4. 时序图设计",
        "## 5. 数据库详细设计",
        "## 6. 接口详细设计",
        "## 7. 事务与一致性设计",
        "## 8. 异常与错误码设计",
        "## 9. 测试与验证设计",
        "## 11. 评审结论",
        "## Stage Summary",
    ),
    "api_docs": (
        "## 2. 通用约定",
        "## 3. 接口清单",
        "## 4. 接口详细定义",
        "## 5. 联调说明",
        "## 6. 评审结论",
        "## Stage Summary",
    ),
    "test_case": (
        "## 1. 测试范围",
        "## 2. 用例覆盖策略",
        "## 3. 测试用例清单",
        "## 4. 重点场景",
        "## 5. 测试数据与环境",
        "## 6. 评审结论",
        "## Stage Summary",
    ),
}


def replace_field(text: str, field_name: str, value: str, start_marker: str | None = None) -> str:
    lines = text.splitlines()
    start_index = 0
    if start_marker:
        for index, line in enumerate(lines):
            if line.strip() == start_marker:
                start_index = index + 1
                break
    prefix = f"- **{field_name}**："
    for index in range(start_index, len(lines)):
        if lines[index].startswith(prefix):
            lines[index] = f"{prefix}{value}"
            break
    return "\n".join(lines) + "\n"


def replace_field_any_section(text: str, field_name: str, value: str, markers: list[str]) -> str:
    updated = text
    for marker in markers:
        candidate = replace_field(updated, field_name, value, marker)
        if candidate != updated:
            return candidate
    return replace_field(updated, field_name, value)


def replace_plain_prefixed_line(text: str, prefix: str, value: str) -> str:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if lines[index].startswith(prefix):
            lines[index] = f"{prefix}{value}"
            break
    return "\n".join(lines) + "\n"


def replace_table_row(text: str, stage_dir: str, replacement: str) -> str:
    lines = text.splitlines()
    needle = f"| `{stage_dir}` |"
    for index, line in enumerate(lines):
        if needle in line:
            lines[index] = replacement
            break
    return "\n".join(lines) + "\n"


def normalize_stage_name(stage: str) -> str:
    stage = stage.strip().strip("`")
    mapping = {
        "1-requirements": "requirement",
        "2-prototype": "prototype",
        "3-architecture": "architecture",
        "4-detailed-design": "detailed_design",
        "5-db-task": "db_task",
        "6-backend-task": "backend_task",
        "7-frontend-task": "frontend_task",
        "8-api-docs": "api_docs",
        "9-test-case": "test_case",
        "10-api-test": "api_test",
        "11-delivery-summary": "delivery_summary",
    }
    return mapping.get(stage, stage)


def get_stage_dir_name(stage: str) -> str:
    contract = get_stage_contract(normalize_stage_name(stage))
    return contract.stage_dir


def find_existing_file(directory: Path, names: tuple[str, ...]) -> Path | None:
    for name in names:
        candidate = directory / name
        if candidate.exists():
            return candidate
    return None


def read_markdown(path: Path | None) -> str:
    if path is None or not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def detect_missing_sections(content: str, sections: tuple[str, ...]) -> tuple[str, ...]:
    if not content.strip():
        return sections
    missing = [section for section in sections if section and section not in content]
    return tuple(missing)


def detect_placeholder_issues(content: str) -> tuple[str, ...]:
    issues: list[str] = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("- ") and line.endswith("："):
            issues.append(line)
        elif line[:2].isdigit() and line.endswith("."):
            issues.append(line)
    return tuple(dict.fromkeys(issues))


def extract_section(content: str, heading: str) -> str:
    if heading not in content:
        return ""
    segment = content.split(heading, 1)[1]
    for prefix in ("\n## ", "\n### "):
        if prefix in segment:
            segment = segment.split(prefix, 1)[0]
            break
    return segment


def detect_requirement_unresolved_items(content: str) -> tuple[str, ...]:
    issues: list[str] = []

    decision_line = "- **可以进入下一阶段的结论**："
    if decision_line in content:
        decision_value = content.split(decision_line, 1)[1].splitlines()[0].strip()
        if decision_value not in {"是", "`是`"}:
            issues.append("用户确认结论尚未明确允许进入下一阶段")

    pending_section = extract_section(content, "## 10. 待确认问题")
    for raw_line in pending_section.splitlines():
        line = raw_line.strip()
        if not line.startswith("- "):
            continue
        item = line[2:].strip()
        if not item:
            continue
        if item.endswith("："):
            continue
        if "无" == item or item.endswith("：无"):
            continue
        if "不阻塞" in item:
            continue
        issues.append(f"待确认问题未清空：{item}")

    return tuple(dict.fromkeys(issues))


def detect_prototype_unresolved_items(content: str) -> tuple[str, ...]:
    issues: list[str] = []

    decision_line = "- **是否允许作为架构和详细设计输入**："
    if decision_line in content:
        decision_value = content.split(decision_line, 1)[1].splitlines()[0].strip()
        if decision_value not in {"是", "`是`"}:
            issues.append("原型评审结论尚未明确允许作为架构和详细设计输入")

    html_line = "- **静态原型页面是否已同步更新**："
    if html_line in content:
        html_value = content.split(html_line, 1)[1].splitlines()[0].strip()
        if html_value not in {"是", "`是`"}:
            issues.append("静态原型页面尚未同步更新")

    pending_section = extract_section(content, "## 10. 待确认项")
    for raw_line in pending_section.splitlines():
        line = raw_line.strip()
        if not line.startswith("- "):
            continue
        item = line[2:].strip()
        if not item:
            continue
        if item.endswith("："):
            continue
        if "无" == item or item.endswith("：无"):
            continue
        if "不阻塞" in item:
            continue
        if "当前处理方式" in item or "不确认会带来的影响" in item:
            continue
        issues.append(f"待确认项未清空：{item}")

    return tuple(dict.fromkeys(issues))


def detect_architecture_unresolved_items(content: str) -> tuple[str, ...]:
    issues: list[str] = []

    decision_line = "- 是否可以进入开发："
    if decision_line in content:
        decision_value = content.split(decision_line, 1)[1].splitlines()[0].strip()
        if decision_value not in {"是", "`是`"}:
            issues.append("架构评审结论尚未明确允许进入开发")

    block_line = "- 若不能，阻塞项有哪些："
    if block_line in content:
        block_value = content.split(block_line, 1)[1].splitlines()[0].strip()
        if block_value and block_value not in {"无", "无。"}:
            issues.append(f"仍有阻塞项：{block_value}")

    return tuple(dict.fromkeys(issues))


def detect_detailed_design_unresolved_items(content: str) -> tuple[str, ...]:
    issues: list[str] = []

    decision_line = "- 是否可以开始开发："
    if decision_line in content:
        decision_value = content.split(decision_line, 1)[1].splitlines()[0].strip()
        if decision_value not in {"是", "`是`"}:
            issues.append("详细设计评审结论尚未明确允许开始开发")

    block_line = "- 如不能开始开发，阻塞项有哪些："
    if block_line in content:
        block_value = content.split(block_line, 1)[1].splitlines()[0].strip()
        if block_value and block_value not in {"无", "无。"}:
            issues.append(f"仍有阻塞项：{block_value}")

    return tuple(dict.fromkeys(issues))


def detect_api_docs_unresolved_items(content: str) -> tuple[str, ...]:
    issues: list[str] = []
    decision_line = "- **是否允许作为测试和联调依据**："
    if decision_line in content:
        decision_value = content.split(decision_line, 1)[1].splitlines()[0].strip()
        if decision_value not in {"是", "`是`"}:
            issues.append("接口文档评审结论尚未明确允许作为测试和联调依据")
    return tuple(dict.fromkeys(issues))


def detect_test_case_unresolved_items(content: str) -> tuple[str, ...]:
    issues: list[str] = []
    decision_line = "- **是否允许作为测试执行依据**："
    if decision_line in content:
        decision_value = content.split(decision_line, 1)[1].splitlines()[0].strip()
        if decision_value not in {"是", "`是`"}:
            issues.append("测试用例评审结论尚未明确允许作为测试执行依据")
    return tuple(dict.fromkeys(issues))


def resolve_artifact_status(requirement_dir: Path, upstream: UpstreamInput) -> ArtifactStatus:
    stage_key = normalize_stage_name(upstream.stage)
    stage_dir = requirement_dir / get_stage_dir_name(stage_key)
    summary_path = find_existing_file(stage_dir, SUMMARY_FILE_CANDIDATES.get(stage_key, ("stage-summary.md",)))
    body_path = find_existing_file(stage_dir, ARTIFACT_FILE_NAMES.get(stage_key, ()))
    body_content = read_markdown(body_path)
    missing_sections = detect_missing_sections(body_content, upstream.key_sections)
    return ArtifactStatus(
        stage=stage_key,
        artifact=upstream.artifact,
        summary_path=summary_path,
        body_path=body_path,
        summary_exists=summary_path is not None,
        body_exists=body_path is not None,
        body_required=upstream.body_required,
        key_sections=upstream.key_sections,
        missing_sections=missing_sections,
    )


def describe_consumed_inputs(contract: StageContract, statuses: tuple[ArtifactStatus, ...]) -> str:
    if not statuses:
        return "无需上游文档输入。"
    lines: list[str] = []
    for upstream, status in zip(contract.upstream_inputs, statuses):
        summary_part = f"摘要：{'已就绪' if status.summary_exists else '缺失'}"
        body_part = f"正文：{'已就绪' if status.body_exists else '缺失'}"
        if not status.body_required:
            section_part = "关键章节按可选输入处理"
        else:
            section_part = (
                "关键章节完整"
                if not status.missing_sections
                else f"缺少章节：{', '.join(status.missing_sections)}"
            )
        lines.append(
            f"{status.artifact} -> {summary_part}；{body_part}；{section_part}；用途：{upstream.body_usage}"
        )
    return " | ".join(lines)


def build_gate_summary(statuses: tuple[ArtifactStatus, ...]) -> str:
    if not statuses:
        return "无上游依赖，默认可进入。"

    total = len(statuses)
    summary_ready = sum(1 for status in statuses if status.summary_exists)
    body_ready = sum(1 for status in statuses if status.body_exists)
    section_ready = sum(
        1 for status in statuses if (not status.body_required) or (not status.missing_sections)
    )
    return (
        f"上游输入 {total} 项；摘要就绪 {summary_ready}/{total}；"
        f"正文就绪 {body_ready}/{total}；关键章节完整 {section_ready}/{total}。"
    )


def evaluate_consumption_gate(requirement_dir: Path, stage: str) -> ConsumptionGateResult:
    stage_key = normalize_stage_name(stage)
    contract = get_stage_contract(stage_key)
    statuses = tuple(resolve_artifact_status(requirement_dir, upstream) for upstream in contract.upstream_inputs)

    missing_bodies = [status.artifact for status in statuses if status.body_required and not status.body_exists]
    missing_summaries = [status.artifact for status in statuses if not status.summary_exists]
    missing_sections = [
        f"{status.artifact} 缺少 {', '.join(status.missing_sections)}"
        for status in statuses
        if status.body_required and status.missing_sections
    ]

    blocker_parts: list[str] = []
    resolution_parts: list[str] = []
    if missing_bodies:
        blocker_parts.append(f"缺少正文：{', '.join(missing_bodies)}")
        resolution_parts.append("补齐上游正式文档正文。")
    if missing_summaries:
        blocker_parts.append(f"缺少摘要：{', '.join(missing_summaries)}")
        resolution_parts.append("补齐或生成上游 Stage Summary。")
    if missing_sections:
        blocker_parts.extend(missing_sections)
        resolution_parts.append("补齐正文中的关键章节和必填字段。")

    allowed = not blocker_parts
    blocker = "无" if allowed else "；".join(blocker_parts)
    reason = (
        "上游文档已满足可消费条件。"
        if allowed
        else "上游文档尚未满足下游消费条件，不能仅以文件存在作为推进依据。"
    )
    return ConsumptionGateResult(
        stage=stage_key,
        allowed=allowed,
        blocker=blocker,
        reason=reason,
        consumed_inputs=describe_consumed_inputs(contract, statuses),
        gate_summary=build_gate_summary(statuses),
        resolution_hint=" ".join(dict.fromkeys(resolution_parts)) if resolution_parts else "无",
        artifact_statuses=statuses,
    )


def evaluate_document_readiness(stage: str, document_path: Path) -> DocumentReadinessResult:
    stage_key = normalize_stage_name(stage)
    content = read_markdown(document_path)
    if not content.strip():
        return DocumentReadinessResult(
            stage=stage_key,
            allowed=False,
            blocker="文档正文为空。",
            summary="文档为空，无法作为下游依据。",
            missing_headings=DOCUMENT_REQUIRED_HEADINGS.get(stage_key, ()),
            placeholder_issues=(),
            unresolved_items=(),
        )

    required_headings = DOCUMENT_REQUIRED_HEADINGS.get(stage_key, ())
    missing_headings = detect_missing_sections(content, required_headings)
    placeholder_issues = detect_placeholder_issues(content)
    unresolved_items: tuple[str, ...] = ()
    if stage_key == "requirement":
        unresolved_items = detect_requirement_unresolved_items(content)
    elif stage_key == "prototype":
        unresolved_items = detect_prototype_unresolved_items(content)
    elif stage_key == "architecture":
        unresolved_items = detect_architecture_unresolved_items(content)
    elif stage_key == "detailed_design":
        unresolved_items = detect_detailed_design_unresolved_items(content)
    elif stage_key == "api_docs":
        unresolved_items = detect_api_docs_unresolved_items(content)
    elif stage_key == "test_case":
        unresolved_items = detect_test_case_unresolved_items(content)

    blocker_parts: list[str] = []
    if missing_headings:
        blocker_parts.append(f"缺少关键章节：{', '.join(missing_headings)}")
    if placeholder_issues:
        blocker_parts.append(f"仍有未填写占位：{', '.join(placeholder_issues[:5])}")
    if unresolved_items:
        blocker_parts.append(f"仍有阻塞性待确认项：{'; '.join(unresolved_items)}")

    allowed = not blocker_parts
    summary = (
        "文档结构完整且无阻塞性待确认项，可作为下游依据。"
        if allowed
        else "文档尚未满足下游消费要求，不能确认定稿。"
    )
    blocker = "无" if allowed else "；".join(blocker_parts)
    return DocumentReadinessResult(
        stage=stage_key,
        allowed=allowed,
        blocker=blocker,
        summary=summary,
        missing_headings=missing_headings,
        placeholder_issues=placeholder_issues,
        unresolved_items=unresolved_items,
    )


def build_consumption_inputs_text(requirement_dir: Path, stage: str) -> str:
    return evaluate_consumption_gate(requirement_dir, stage).consumed_inputs


def build_consumption_gate_summary(requirement_dir: Path, stage: str) -> str:
    return evaluate_consumption_gate(requirement_dir, stage).gate_summary


def build_consumption_resolution_hint(requirement_dir: Path, stage: str) -> str:
    return evaluate_consumption_gate(requirement_dir, stage).resolution_hint


def apply_process_control_update(text: str, update: ProcessControlUpdate, now: str) -> str:
    text = replace_field(text, "当前阶段", f"`{update.current_stage}`")
    text = replace_field(text, "当前阶段状态", update.current_status)
    text = replace_field(text, "当前可推进阶段", update.next_stage)
    text = replace_field(text, "当前主要阻塞点", update.blocker)
    text = replace_field(text, "本轮优先事项", update.priority)

    control_markers = ["## 5. 当前阶段控制", "## 6. 当前阶段控制"]
    text = replace_field_any_section(text, "当前阶段", f"`{update.current_stage}`", control_markers)
    text = replace_field_any_section(text, "进入本阶段的命令", update.entered_by, control_markers)
    text = replace_field_any_section(text, "进入本阶段的原因", update.reason, control_markers)
    text = replace_field_any_section(text, "本阶段目标", update.goal, control_markers)
    text = replace_field_any_section(text, "本阶段输入", update.inputs, control_markers)
    text = replace_field_any_section(text, "本阶段输出", update.outputs, control_markers)
    text = replace_field_any_section(text, "当前完成度", update.progress, control_markers)
    if update.consumed_inputs:
        text = replace_field_any_section(text, "当前阶段消费了哪些上游文档依据", update.consumed_inputs, control_markers)
    if update.gate_summary:
        text = replace_field_any_section(text, "当前阶段门禁摘要", update.gate_summary, control_markers)

    text = replace_field_any_section(text, "是否完成本阶段", update.stage_done, control_markers)
    text = replace_field_any_section(text, "是否允许进入下一阶段", update.stage_next_allowed, control_markers)
    text = replace_field_any_section(text, "下一步建议命令", update.next_command, control_markers)
    text = replace_field_any_section(text, "若不允许进入，原因", update.stage_block_reason, control_markers)

    text = replace_field(text, "最近更新时间", now)
    text = replace_field(text, "操作时间", now)
    text = replace_field(text, "执行命令", update.execution_command)
    text = replace_field(text, "执行结论", update.execution_result)
    text = replace_field(text, "产出文件", update.produced_files)

    text = replace_plain_prefixed_line(text, "- 阻塞项 1：", update.blocker if update.blocker != "无" else "")
    text = replace_plain_prefixed_line(
        text,
        "- 条件 1：",
        update.gate_resolution or update.blocker_resolution,
    )
    text = replace_table_row(text, update.current_stage, update.table_row)
    return text
