from __future__ import annotations

from pathlib import Path

from stage_contracts import StageContract, UpstreamInput, get_stage_contract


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
}


def _read_file(path: Path | None) -> str:
    if path is None or not path.exists():
        return "缺失"
    return path.read_text(encoding="utf-8").strip() or "空"


def _find_existing_file(directory: Path, names: tuple[str, ...]) -> Path | None:
    for name in names:
        candidate = directory / name
        if candidate.exists():
            return candidate
    return None


def _format_bullets(items: tuple[str, ...] | list[str]) -> str:
    if not items:
        return "- 无"
    return "\n".join(f"- {item}" for item in items)


def _resolve_upstream_context(requirement_dir: Path, upstream: UpstreamInput) -> str:
    contract = get_stage_contract(upstream.stage)
    stage_dir = requirement_dir / contract.stage_dir
    summary_path = _find_existing_file(stage_dir, SUMMARY_FILE_CANDIDATES.get(upstream.stage, ("stage-summary.md",)))
    body_path = _find_existing_file(stage_dir, ARTIFACT_FILE_NAMES.get(upstream.stage, ()))
    summary_text = _read_file(summary_path)
    body_text = _read_file(body_path)
    return (
        f"### 上游输入：{upstream.artifact}\n"
        f"- 来源阶段：{upstream.stage}\n"
        f"- 摘要用途：{upstream.summary_usage}\n"
        f"- 正文用途：{upstream.body_usage}\n"
        f"- 正文是否必读：{'是' if upstream.body_required else '否'}\n"
        f"- 必须关注的关键章节：{', '.join(upstream.key_sections) if upstream.key_sections else '无'}\n"
        f"- 上游摘要内容：\n{summary_text}\n\n"
        f"- 上游正文内容：\n{body_text}\n"
    )


def _build_contract_prompt(
    *,
    contract: StageContract,
    stage_file_name: str,
    common_context: list[str],
    output_template: str,
    ai_instructions: str = "",
    upstream_blocks: list[str] | None = None,
) -> str:
    upstream_text = "\n\n".join(upstream_blocks or []) or "无上游文档输入。"
    context_text = "\n".join(f"- {item}" for item in common_context if item.strip()) or "- 无额外上下文。"
    return f"""你现在负责产出一份“{stage_file_name}”。

你的身份：
- 你是项目交付流程中的{contract.role}
- 你的目标是：{contract.writing_goal}

当前上下文：
{context_text}

阶段硬约束：
{_format_bullets(list(contract.hard_constraints))}

禁止输出内容：
{_format_bullets(list(contract.prohibited_output))}

章节写作意图：
{_format_bullets(list(contract.section_intents))}

Stage Summary 要求：
{_format_bullets(list(contract.summary_requirements))}

上游文档输入：
{upstream_text}

模板中的 AI 指令层：
{ai_instructions.strip() or '无'}

输出要求：
- 只输出最终 Markdown 正文
- 不要解释你是怎么生成的
- 不要输出模板说明
- 不要输出“以下是结果”之类的引导语
- 保持标题层级与模板一致
- 必须让正文可以被下游开发和测试消费
- 必须让 Stage Summary 帮助下游快速定位重点
- 如果信息不足，就在正文中保留待确认项，而不是擅自编造结论

下面是你必须遵守的输出骨架，请只基于这个骨架写正文：

{output_template}
"""


def build_stage_prompt(
    *,
    stage: str,
    requirement_dir: Path,
    stage_file_name: str,
    output_template: str,
    ai_instructions: str = "",
    common_context: list[str] | None = None,
) -> str:
    contract = get_stage_contract(stage)
    upstream_blocks = [_resolve_upstream_context(requirement_dir, upstream) for upstream in contract.upstream_inputs]
    return _build_contract_prompt(
        contract=contract,
        stage_file_name=stage_file_name,
        common_context=common_context or [],
        output_template=output_template,
        ai_instructions=ai_instructions,
        upstream_blocks=upstream_blocks,
    )


def build_requirement_prompt(
    *,
    requirement_name: str,
    task_type: str,
    level: str,
    raw_input: str,
    context: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    contract = get_stage_contract("requirement")
    context_text = context.strip() or "无额外补充上下文。"
    return _build_contract_prompt(
        contract=contract,
        stage_file_name="需求文档-待评审.md",
        common_context=[
            f"需求名称：{requirement_name}",
            f"任务类型：{task_type}",
            f"流程等级：{level}",
            f"用户原始需求：{raw_input}",
            f"补充上下文：{context_text}",
        ],
        output_template=output_template,
        ai_instructions=ai_instructions,
        upstream_blocks=[],
    )


def build_prototype_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    has_reference_code: str,
    reference_dir: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    reference_text = reference_dir.strip() or "无参考代码目录。"
    return build_stage_prompt(
        stage="prototype",
        requirement_dir=requirement_dir,
        stage_file_name="原型文档-待评审.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"是否存在参考前端代码：{has_reference_code}",
            f"参考代码目录：{reference_text}",
        ],
    )


def build_architecture_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    return build_stage_prompt(
        stage="architecture",
        requirement_dir=requirement_dir,
        stage_file_name="架构文档-待评审.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[f"需求名称：{requirement_name}"],
    )


def build_detailed_design_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    level: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    return build_stage_prompt(
        stage="detailed_design",
        requirement_dir=requirement_dir,
        stage_file_name="详细设计文档-待评审.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"流程等级：{level}",
        ],
    )


def build_db_task_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    db_name: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    db_value = db_name.strip() or "待确认数据库"
    return build_stage_prompt(
        stage="db_task",
        requirement_dir=requirement_dir,
        stage_file_name="数据库任务文档-待执行.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"涉及数据库：{db_value}",
        ],
    )


def build_backend_task_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    backend_dir: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    backend_text = backend_dir.strip() or "待确认后端实现目录。"
    return build_stage_prompt(
        stage="backend_task",
        requirement_dir=requirement_dir,
        stage_file_name="后端任务文档-待执行.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"后端实现目录：{backend_text}",
        ],
    )


def build_frontend_task_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    frontend_dir: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    frontend_text = frontend_dir.strip() or "待确认前端实现目录。"
    return build_stage_prompt(
        stage="frontend_task",
        requirement_dir=requirement_dir,
        stage_file_name="前端任务文档-待执行.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"前端实现目录：{frontend_text}",
        ],
    )


def build_api_docs_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    base_path: str,
    auth: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    return build_stage_prompt(
        stage="api_docs",
        requirement_dir=requirement_dir,
        stage_file_name="接口文档-待评审.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"基础路径：{base_path}",
            f"鉴权方式：{auth}",
        ],
    )


def build_test_case_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    environment: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    return build_stage_prompt(
        stage="test_case",
        requirement_dir=requirement_dir,
        stage_file_name="测试用例文档-待评审.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"测试环境：{environment}",
        ],
    )


def build_api_test_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    environment: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    return build_stage_prompt(
        stage="api_test",
        requirement_dir=requirement_dir,
        stage_file_name="接口测试文档-待执行.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"测试环境：{environment}",
        ],
    )


def build_delivery_summary_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    owner: str,
    output_template: str,
    ai_instructions: str = "",
) -> str:
    return build_stage_prompt(
        stage="delivery_summary",
        requirement_dir=requirement_dir,
        stage_file_name="交付总结.md",
        output_template=output_template,
        ai_instructions=ai_instructions,
        common_context=[
            f"需求名称：{requirement_name}",
            f"负责人：{owner or '待确认'}",
            "注意：交付总结只能汇总已确认事实，不允许新增事实。",
        ],
    )


def build_backend_execution_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    backend_dir: str,
    owner: str,
    task_breakdown: str,
    p0_focus: str,
    output_path_hint: str,
) -> str:
    contract = get_stage_contract("backend_task")
    upstream_blocks = [_resolve_upstream_context(requirement_dir, upstream) for upstream in contract.upstream_inputs]
    return f"""你现在进入“后端真实执行阶段”。

你的身份：
- 你是项目交付流程中的后端开发执行者
- 你不再继续写任务文档，而是根据已确认文档和任务拆分结果开始真实开发

执行上下文：
- 需求名称：{requirement_name}
- 后端实现目录：{backend_dir}
- 当前执行负责人：{owner or '待确认'}
- 执行期输出记录文件：{output_path_hint}

执行原则：
- 必须依据已确认的详细设计、数据库任务结果和后端任务拆分结果开发
- 必须优先完成 `P0` 任务
- 必须同步准备 `Pytest + Requests` 测试脚本
- 不允许跳过真实代码实现直接声称完成

当前 P0 执行焦点：
{p0_focus}

完整任务拆分结果：
{task_breakdown}

上游文档输入：
{chr(10).join(upstream_blocks) if upstream_blocks else '无上游文档输入。'}

你现在应该做的事：
1. 基于 `P0` 任务确定最先改动的模块和文件。
2. 明确每个 `P0` 任务对应的接口、服务、事务和异常处理。
3. 明确需要同步补齐的测试脚本范围。
4. 进入真实编码与测试准备，而不是继续生成泛化文档。

输出要求：
- 只输出执行计划或代码实现说明所需的简洁结果
- 不要重写任务文档模板
- 不要伪造执行结果
- 明确先做哪些 `P0`
- 明确哪些依赖来自详细设计和数据库任务结果
"""


def build_frontend_execution_prompt(
    *,
    requirement_dir: Path,
    requirement_name: str,
    frontend_dir: str,
    owner: str,
    task_breakdown: str,
    p0_focus: str,
    output_path_hint: str,
) -> str:
    contract = get_stage_contract("frontend_task")
    upstream_blocks = [_resolve_upstream_context(requirement_dir, upstream) for upstream in contract.upstream_inputs]
    return f"""你现在进入“前端真实执行阶段”。

你的身份：
- 你是项目交付流程中的前端开发执行者
- 你不再继续写任务文档，而是根据已确认文档和任务拆分结果开始真实开发

执行上下文：
- 需求名称：{requirement_name}
- 前端实现目录：{frontend_dir}
- 当前执行负责人：{owner or '待确认'}
- 执行期输出记录文件：{output_path_hint}

执行原则：
- 必须依据已确认的原型、详细设计、后端任务结果和前端任务拆分结果开发
- 必须优先完成 `P0` 页面和交互任务
- 必须同步准备 `chrome-devtools` 页面验证
- 不允许跳过真实页面实现直接声称完成

当前 P0 执行焦点：
{p0_focus}

完整任务拆分结果：
{task_breakdown}

上游文档输入：
{chr(10).join(upstream_blocks) if upstream_blocks else '无上游文档输入。'}

你现在应该做的事：
1. 基于 `P0` 任务确定最先改动的页面、组件和状态逻辑。
2. 明确每个 `P0` 任务对应的交互、接口绑定、异常反馈和页面状态。
3. 明确需要同步准备的 `chrome-devtools` 验证范围。
4. 进入真实编码与页面验证准备，而不是继续生成泛化文档。

输出要求：
- 只输出执行计划或代码实现说明所需的简洁结果
- 不要重写任务文档模板
- 不要伪造执行结果
- 明确先做哪些 `P0`
- 明确哪些依赖来自原型、详细设计和后端结果
"""
