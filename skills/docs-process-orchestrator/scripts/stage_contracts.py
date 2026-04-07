from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UpstreamInput:
    stage: str
    artifact: str
    summary_usage: str
    body_usage: str
    body_required: bool
    key_sections: tuple[str, ...]


@dataclass(frozen=True)
class DownstreamConsumer:
    stage: str
    purpose: str
    summary_usage: str
    body_usage: str
    body_required: bool
    required_fields: tuple[str, ...]


@dataclass(frozen=True)
class StageContract:
    stage: str
    stage_dir: str
    artifact: str
    role: str
    writing_goal: str
    hard_constraints: tuple[str, ...]
    prohibited_output: tuple[str, ...]
    section_intents: tuple[str, ...]
    summary_requirements: tuple[str, ...]
    upstream_inputs: tuple[UpstreamInput, ...]
    downstream_consumers: tuple[DownstreamConsumer, ...]


STAGE_CONTRACTS: dict[str, StageContract] = {
    "requirement": StageContract(
        stage="requirement",
        stage_dir="1-requirements",
        artifact="需求文档",
        role="需求文档编写者",
        writing_goal="产出可供原型、架构和测试范围消费的需求依据。",
        hard_constraints=(
            "需求范围、角色、核心流程、异常场景必须清楚。",
            "信息不足时保留待确认项，不得擅自补事实。",
            "正文必须能支撑下游原型和测试范围定义。",
        ),
        prohibited_output=(
            "模板说明",
            "写给 AI 的提示",
            "虚构的用户结论或业务规则",
        ),
        section_intents=(
            "说明业务目标和需求边界。",
            "说明角色、主流程、异常流程和验收口径。",
            "明确待确认项和风险点。",
        ),
        summary_requirements=(
            "概括目标、角色、核心流程、关键约束和待确认项。",
            "指出原型和测试阶段必须重点阅读的正文章节。",
        ),
        upstream_inputs=(),
        downstream_consumers=(
            DownstreamConsumer(
                stage="prototype",
                purpose="生成页面结构、交互流程和原型范围。",
                summary_usage="快速理解业务目标、角色和高优先级流程。",
                body_usage="阅读需求正文以获取页面场景、角色差异、异常流程和待确认项。",
                body_required=True,
                required_fields=("业务目标", "用户角色", "主流程", "异常流程", "验收要求"),
            ),
            DownstreamConsumer(
                stage="architecture",
                purpose="定义系统边界、模块职责和技术方案。",
                summary_usage="快速建立需求背景和范围。",
                body_usage="阅读需求正文以识别业务边界、规则约束和非功能要求。",
                body_required=True,
                required_fields=("业务边界", "业务规则", "约束条件", "非功能要求"),
            ),
            DownstreamConsumer(
                stage="test_case",
                purpose="确定测试范围和核心验收场景。",
                summary_usage="快速提取测试关注点和风险。",
                body_usage="阅读需求正文以获取验收条件、异常场景和角色差异。",
                body_required=True,
                required_fields=("验收标准", "异常场景", "角色权限", "范围说明"),
            ),
        ),
    ),
    "prototype": StageContract(
        stage="prototype",
        stage_dir="2-prototype",
        artifact="原型文档",
        role="原型文档编写者",
        writing_goal="产出可供架构、详细设计和前端任务消费的页面与交互依据。",
        hard_constraints=(
            "原型必须覆盖需求中定义的关键场景和角色路径。",
            "页面结构、交互动作、状态变化必须清楚。",
            "必须同时产出可直接预览的静态 `.html` 原型页面，不能只产出文档。",
            "不确定内容应显式保留待确认项。",
        ),
        prohibited_output=(
            "脱离需求正文的新业务规则",
            "模板说明",
            "写给 AI 的提示",
        ),
        section_intents=(
            "定义页面清单与信息架构。",
            "定义关键交互、状态变化和异常反馈。",
            "为前端任务提供可执行的页面依据。",
        ),
        summary_requirements=(
            "概括页面范围、关键交互、状态变化和未决问题。",
            "指出架构和前端任务必须重点阅读的正文章节。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="requirement",
                artifact="需求文档",
                summary_usage="快速获取业务目标、角色和主流程。",
                body_usage="阅读全文以获取页面场景、角色差异、异常流程和约束。",
                body_required=True,
                key_sections=("## 2. 本次需求范围", "## 3. 角色与使用场景", "## 4. 功能理解", "## 11. 建议验收标准"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="architecture",
                purpose="识别前后端边界、模块职责和交互链路。",
                summary_usage="快速理解页面范围和核心交互。",
                body_usage="阅读正文以获取页面状态、数据流和关键交互细节。",
                body_required=True,
                required_fields=("页面清单", "交互说明", "状态变化", "异常反馈"),
            ),
            DownstreamConsumer(
                stage="detailed_design",
                purpose="细化页面行为、接口交互和实现约束。",
                summary_usage="快速识别重点页面和高风险交互。",
                body_usage="阅读正文以获得页面字段、交互流程和联动细节。",
                body_required=True,
                required_fields=("页面结构", "交互流程", "字段展示", "状态联动"),
            ),
            DownstreamConsumer(
                stage="frontend_task",
                purpose="作为前端实现的直接页面依据。",
                summary_usage="快速建立页面优先级和重点交互上下文。",
                body_usage="阅读正文以执行页面搭建、状态处理和交互实现。",
                body_required=True,
                required_fields=("页面结构", "交互动作", "状态说明", "异常提示"),
            ),
        ),
    ),
    "architecture": StageContract(
        stage="architecture",
        stage_dir="3-architecture",
        artifact="架构文档",
        role="架构文档编写者",
        writing_goal="产出可供详细设计阶段拆解技术方案和边界的架构依据。",
        hard_constraints=(
            "必须基于需求和原型，而不是重新发明业务。",
            "需要明确系统边界、模块职责和关键交互路径。",
            "需要显式说明技术约束和风险。",
        ),
        prohibited_output=(
            "脱离需求和原型的新范围",
            "模板说明",
            "写给 AI 的提示",
        ),
        section_intents=(
            "定义系统边界与模块分层。",
            "定义关键数据流、调用链路和技术决策。",
            "为详细设计提供明确的拆解基础。",
        ),
        summary_requirements=(
            "概括总体方案、模块职责、关键链路和技术风险。",
            "指出详细设计阶段必须重点阅读的正文章节。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="requirement",
                artifact="需求文档",
                summary_usage="快速理解业务目标和范围。",
                body_usage="阅读正文以确认业务边界、规则和约束。",
                body_required=True,
                key_sections=("## 2. 本次需求范围", "## 6. 业务规则理解", "## 9. 假设与边界"),
            ),
            UpstreamInput(
                stage="prototype",
                artifact="原型文档",
                summary_usage="快速理解页面和交互重点。",
                body_usage="阅读正文以确认页面链路、状态变化和前后端交互需求。",
                body_required=True,
                key_sections=("## 2. 页面清单", "## 3. 页面入口与导航关系", "## 7. 交互与状态设计"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="detailed_design",
                purpose="细化数据库、接口、事务和模块设计。",
                summary_usage="快速把握总体方案和核心风险。",
                body_usage="阅读正文以细化模块职责、链路、依赖和边界。",
                body_required=True,
                required_fields=("模块职责", "系统边界", "关键链路", "技术约束"),
            ),
        ),
    ),
    "detailed_design": StageContract(
        stage="detailed_design",
        stage_dir="4-detailed-design",
        artifact="详细设计文档",
        role="详细设计文档编写者",
        writing_goal="产出可供 DB、后端、前端和测试直接执行的详细实现依据。",
        hard_constraints=(
            "必须将需求、原型、架构收敛为可执行设计。",
            "数据库、接口、事务、前端交互和异常处理需要明确。",
            "不允许只给抽象描述而缺少执行细节。",
        ),
        prohibited_output=(
            "仅停留在高层概念的描述",
            "模板说明",
            "写给 AI 的提示",
        ),
        section_intents=(
            "细化数据库设计、接口行为、模块实现和异常处理。",
            "定义前后端交互、状态变化和测试关注点。",
            "为开发与测试提供直接执行依据。",
        ),
        summary_requirements=(
            "概括数据库、接口、模块职责、异常处理和风险点。",
            "指出 DB、后端、前端、测试阶段必须重点阅读的正文章节。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="requirement",
                artifact="需求文档",
                summary_usage="快速回看业务目标和验收范围。",
                body_usage="阅读正文以对齐业务规则和验收要求。",
                body_required=True,
                key_sections=("## 6. 业务规则理解", "## 9. 假设与边界", "## 11. 建议验收标准"),
            ),
            UpstreamInput(
                stage="prototype",
                artifact="原型文档",
                summary_usage="快速回看页面范围和重点交互。",
                body_usage="阅读正文以落实页面行为、状态和展示逻辑。",
                body_required=True,
                key_sections=("## 4. 页面详细设计", "## 7. 交互与状态设计", "## 8. 角色差异与权限展示"),
            ),
            UpstreamInput(
                stage="architecture",
                artifact="架构文档",
                summary_usage="快速回看模块划分和技术边界。",
                body_usage="阅读正文以落实模块职责、链路和技术约束。",
                body_required=True,
                key_sections=("## 2. 总体方案概览", "## 3. 模块划分与职责", "## 4. 核心流程设计"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="db_task",
                purpose="产出数据库变更和执行方案。",
                summary_usage="快速识别表设计与高风险变更。",
                body_usage="阅读正文以获取表结构、字段、索引、约束和迁移策略。",
                body_required=True,
                required_fields=("表设计", "字段定义", "约束", "数据迁移", "事务要求"),
            ),
            DownstreamConsumer(
                stage="backend_task",
                purpose="产出后端实现任务和代码改造依据。",
                summary_usage="快速识别模块和接口范围。",
                body_usage="阅读正文以获取接口行为、模块职责、事务和异常处理要求。",
                body_required=True,
                required_fields=("接口定义", "模块职责", "事务规则", "异常处理", "权限规则"),
            ),
            DownstreamConsumer(
                stage="frontend_task",
                purpose="产出前端实现任务和页面联调依据。",
                summary_usage="快速识别页面影响面和重点交互。",
                body_usage="阅读正文以获取字段展示、状态交互、接口调用和异常反馈规则。",
                body_required=True,
                required_fields=("页面交互", "字段展示", "接口调用", "状态逻辑", "异常反馈"),
            ),
            DownstreamConsumer(
                stage="api_docs",
                purpose="生成正式接口文档。",
                summary_usage="快速识别接口范围和关键变更。",
                body_usage="阅读正文以获取请求响应、错误码、鉴权和边界条件。",
                body_required=True,
                required_fields=("接口定义", "请求参数", "响应结构", "错误码", "鉴权说明"),
            ),
            DownstreamConsumer(
                stage="test_case",
                purpose="生成测试用例与回归范围。",
                summary_usage="快速识别关键流程和高风险点。",
                body_usage="阅读正文以获取正常流程、异常流程、边界条件和验收条件。",
                body_required=True,
                required_fields=("正常流程", "异常流程", "边界条件", "验收条件"),
            ),
        ),
    ),
    "db_task": StageContract(
        stage="db_task",
        stage_dir="5-db-task",
        artifact="数据库任务文档",
        role="数据库任务文档编写者",
        writing_goal="产出可执行、可验证、可回填的数据库任务依据。",
        hard_constraints=(
            "必须直接引用详细设计中的数据库相关内容。",
            "必须说明执行前提、回滚思路和验证方式。",
            "完成状态必须依赖真实执行结果。",
        ),
        prohibited_output=("伪造执行结果", "模板说明", "写给 AI 的提示"),
        section_intents=(
            "列出数据库变更点、执行顺序和验证方式。",
            "明确回滚方案和风险点。",
        ),
        summary_requirements=(
            "概括数据库变更范围、风险和执行验证要求。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="detailed_design",
                artifact="详细设计文档",
                summary_usage="快速识别数据库相关章节和高风险点。",
                body_usage="阅读正文以落实表、字段、约束、事务和迁移要求。",
                body_required=True,
                key_sections=("## 5. 数据库详细设计", "### 表 1", "### DDL 设计", "## 7. 事务、锁与一致性设计"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="backend_task",
                purpose="确认后端依赖的数据库结果和约束。",
                summary_usage="快速确认变更是否完成及风险。",
                body_usage="阅读正文以获取表结构、字段和执行影响范围。",
                body_required=True,
                required_fields=("执行结果", "表结构变化", "字段变化", "约束变化"),
            ),
        ),
    ),
    "backend_task": StageContract(
        stage="backend_task",
        stage_dir="6-backend-task",
        artifact="后端任务文档",
        role="后端任务文档编写者",
        writing_goal="产出可执行、可测试、可回填的后端实现依据。",
        hard_constraints=(
            "必须基于详细设计和 DB 结果，不得脱离上游实现。",
            "必须明确接口、模块、事务和测试要求。",
            "完成状态必须依赖真实代码与测试结果。",
        ),
        prohibited_output=("伪造实现完成", "伪造测试通过", "模板说明", "写给 AI 的提示"),
        section_intents=(
            "拆分后端实现任务和交付范围。",
            "明确接口改造、模块职责、事务和验证要求。",
        ),
        summary_requirements=(
            "概括后端任务范围、关键改造点、依赖和测试要求。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="detailed_design",
                artifact="详细设计文档",
                summary_usage="快速定位接口和模块范围。",
                body_usage="阅读正文以落实接口行为、模块职责、事务和异常处理。",
                body_required=True,
                key_sections=("## 2. 模块落地设计", "## 6. 接口详细设计", "## 7. 事务、锁与一致性设计", "## 10. 异常码、日志与可观测性设计"),
            ),
            UpstreamInput(
                stage="db_task",
                artifact="数据库任务文档",
                summary_usage="快速确认数据库依赖是否就绪。",
                body_usage="阅读正文以获取数据结构变化和执行影响。",
                body_required=True,
                key_sections=("## 3. 表结构变更设计", "## 8. 校验与验收", "## 12. 执行记录与结论"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="api_docs",
                purpose="生成正式接口文档。",
                summary_usage="快速了解接口改造范围。",
                body_usage="阅读正文以确认真实实现的接口、参数、错误处理和限制。",
                body_required=True,
                required_fields=("接口实现", "参数约束", "响应结构", "错误处理"),
            ),
            DownstreamConsumer(
                stage="frontend_task",
                purpose="前端联调与接口消费。",
                summary_usage="快速了解可用接口与改造范围。",
                body_usage="阅读正文以确认接口能力、错误处理和联调边界。",
                body_required=True,
                required_fields=("接口实现", "联调说明", "错误处理", "限制条件"),
            ),
        ),
    ),
    "frontend_task": StageContract(
        stage="frontend_task",
        stage_dir="7-frontend-task",
        artifact="前端任务文档",
        role="前端任务文档编写者",
        writing_goal="产出可执行、可验证、可回填的前端实现依据。",
        hard_constraints=(
            "必须基于原型、详细设计和后端结果。",
            "必须明确页面实现、交互、状态和联调要求。",
            "完成状态必须依赖真实页面验证结果。",
        ),
        prohibited_output=("伪造页面完成", "伪造验证通过", "模板说明", "写给 AI 的提示"),
        section_intents=(
            "拆分页面实现任务与交互任务。",
            "明确联调依赖、状态逻辑和验证方式。",
        ),
        summary_requirements=(
            "概括页面范围、关键交互、接口依赖和验证要求。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="prototype",
                artifact="原型文档",
                summary_usage="快速定位页面范围和高优先级交互。",
                body_usage="阅读正文以获取页面结构、交互动作和状态变化。",
                body_required=True,
                key_sections=("## 4. 页面详细设计", "## 7. 交互与状态设计", "## 8. 角色差异与权限展示"),
            ),
            UpstreamInput(
                stage="detailed_design",
                artifact="详细设计文档",
                summary_usage="快速定位前端实现重点。",
                body_usage="阅读正文以获取字段展示、接口调用和状态逻辑。",
                body_required=True,
                key_sections=("## 6. 接口详细设计", "## 8. 状态机与规则落地", "## 9. 页面与前端交互详细设计（如适用）"),
            ),
            UpstreamInput(
                stage="backend_task",
                artifact="后端任务文档",
                summary_usage="快速确认联调接口和后端限制。",
                body_usage="阅读正文以获取真实接口能力和错误处理规则。",
                body_required=True,
                key_sections=("## 3. 接口实现任务", "## 7. 异常、权限与一致性实现", "## 9. 对其他任务的影响"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="api_test",
                purpose="在前后端完成后进行联调和验证。",
                summary_usage="快速了解页面影响面。",
                body_usage="阅读正文以理解页面端需要验证的联动行为和异常反馈。",
                body_required=False,
                required_fields=("关键交互", "联调说明", "异常反馈"),
            ),
        ),
    ),
    "api_docs": StageContract(
        stage="api_docs",
        stage_dir="8-api-docs",
        artifact="接口文档",
        role="接口文档编写者",
        writing_goal="产出可供联调和接口测试直接消费的正式接口依据。",
        hard_constraints=(
            "必须以详细设计和真实后端实现为依据。",
            "接口路径、参数、响应、错误码、鉴权必须明确。",
            "不允许只写抽象说明而缺失可测细节。",
        ),
        prohibited_output=("模板说明", "写给 AI 的提示", "脱离实现的虚构接口"),
        section_intents=(
            "定义接口路径、参数、响应、错误码和鉴权规则。",
            "为联调和接口测试提供正式依据。",
        ),
        summary_requirements=(
            "概括接口范围、关键变更、鉴权与错误处理重点。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="detailed_design",
                artifact="详细设计文档",
                summary_usage="快速定位接口范围和重点变更。",
                body_usage="阅读正文以获取接口行为、参数、边界和错误处理要求。",
                body_required=True,
                key_sections=("## 6. 接口详细设计", "## 10. 异常码、日志与可观测性设计"),
            ),
            UpstreamInput(
                stage="backend_task",
                artifact="后端任务文档",
                summary_usage="快速确认真实实现状态和差异。",
                body_usage="阅读正文以对齐接口实际能力和实现约束。",
                body_required=True,
                key_sections=("## 3. 接口实现任务", "## 7. 异常、权限与一致性实现", "## 11. 执行记录与结论"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="test_case",
                purpose="编制接口相关测试用例。",
                summary_usage="快速识别关键接口与高风险点。",
                body_usage="阅读正文以编写参数、响应、错误码和鉴权测试。",
                body_required=True,
                required_fields=("接口路径", "参数定义", "响应结构", "错误码", "鉴权方式"),
            ),
            DownstreamConsumer(
                stage="api_test",
                purpose="执行接口测试和联调验证。",
                summary_usage="快速了解接口范围和重点校验项。",
                body_usage="阅读正文以获得真实测试输入和断言依据。",
                body_required=True,
                required_fields=("接口路径", "请求参数", "响应断言", "错误码", "鉴权方式"),
            ),
        ),
    ),
    "test_case": StageContract(
        stage="test_case",
        stage_dir="9-test-case",
        artifact="测试用例文档",
        role="测试用例编写者",
        writing_goal="产出可供接口测试与回归验证直接执行的测试依据。",
        hard_constraints=(
            "必须覆盖需求验收、详细设计边界和接口规则。",
            "正常、异常、边界场景必须清楚。",
            "测试项应能被脚本或人工验证直接消费。",
        ),
        prohibited_output=("模板说明", "写给 AI 的提示", "无法执行的空泛测试描述"),
        section_intents=(
            "定义正常、异常、边界和权限相关测试场景。",
            "为 API 测试和回归验证提供执行依据。",
        ),
        summary_requirements=(
            "概括测试范围、高风险场景、回归重点和未覆盖风险。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="requirement",
                artifact="需求文档",
                summary_usage="快速定位验收范围和风险点。",
                body_usage="阅读正文以获取验收条件、异常场景和角色差异。",
                body_required=True,
                key_sections=("## 3. 角色与使用场景", "## 6. 业务规则理解", "## 11. 建议验收标准"),
            ),
            UpstreamInput(
                stage="detailed_design",
                artifact="详细设计文档",
                summary_usage="快速定位技术边界和异常处理重点。",
                body_usage="阅读正文以获取边界条件、状态逻辑和错误处理规则。",
                body_required=True,
                key_sections=("## 8. 状态机与规则落地", "## 10. 异常码、日志与可观测性设计", "## 11. 测试点与验收映射"),
            ),
            UpstreamInput(
                stage="api_docs",
                artifact="接口文档",
                summary_usage="快速定位接口范围和重点校验项。",
                body_usage="阅读正文以获取请求响应、错误码和鉴权测试依据。",
                body_required=True,
                key_sections=("## 2. 通用约定", "## 3. 接口清单", "## 4. 接口详细定义"),
            ),
        ),
        downstream_consumers=(
            DownstreamConsumer(
                stage="api_test",
                purpose="编写并执行接口测试脚本。",
                summary_usage="快速聚焦高优先级测试场景。",
                body_usage="阅读正文以获得可直接执行的场景、步骤和断言。",
                body_required=True,
                required_fields=("测试场景", "前置条件", "执行步骤", "预期结果", "优先级"),
            ),
        ),
    ),
    "api_test": StageContract(
        stage="api_test",
        stage_dir="10-api-test",
        artifact="接口测试文档",
        role="接口测试执行者",
        writing_goal="基于接口文档和测试用例完成真实测试执行与结果回填。",
        hard_constraints=(
            "必须基于正式接口文档和测试用例执行。",
            "必须记录真实执行结果与失败原因。",
            "完成状态必须依赖真实测试通过情况。",
        ),
        prohibited_output=("伪造测试结果", "模板说明", "写给 AI 的提示"),
        section_intents=(
            "记录执行依据、执行范围、执行结果和遗留问题。",
            "为交付总结提供真实测试结论。",
        ),
        summary_requirements=(
            "概括测试覆盖范围、通过情况、失败项和遗留风险。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="api_docs",
                artifact="接口文档",
                summary_usage="快速了解接口范围和重点断言。",
                body_usage="阅读正文以获取真实请求、响应、错误码和鉴权依据。",
                body_required=True,
                key_sections=("## 2. 通用约定", "## 3. 接口清单", "## 4. 接口详细定义"),
            ),
            UpstreamInput(
                stage="test_case",
                artifact="测试用例文档",
                summary_usage="快速聚焦高风险和高优先级测试场景。",
                body_usage="阅读正文以执行步骤、断言和回归验证。",
                body_required=True,
                key_sections=("## 2. 用例覆盖策略", "## 3. 测试用例清单", "## 4. 重点场景"),
            ),
        ),
        downstream_consumers=(),
    ),
    "delivery_summary": StageContract(
        stage="delivery_summary",
        stage_dir="11-delivery-summary",
        artifact="交付总结",
        role="交付总结编写者",
        writing_goal="基于已确认和已完成的事实产出最终交付总结，不新增未被确认的新事实。",
        hard_constraints=(
            "只能汇总已确认文档和已完成执行结果。",
            "不得编造新的执行结果、测试结果或交付结论。",
            "需要明确交付范围、关键产物、测试结论、风险和后续建议。",
        ),
        prohibited_output=("虚构事实", "模板说明", "写给 AI 的提示"),
        section_intents=(
            "汇总最终交付范围和最终产物。",
            "汇总数据库、后端、前端和接口测试结论。",
            "汇总风险、未完成项和交付建议。",
        ),
        summary_requirements=(
            "概括流程主链路完成情况、关键产物和遗留风险。",
        ),
        upstream_inputs=(
            UpstreamInput(
                stage="requirement",
                artifact="需求文档",
                summary_usage="快速回看需求范围和验收目标。",
                body_usage="阅读正文以确认本次交付的原始范围和约束。",
                body_required=True,
                key_sections=("## 2. 本次需求范围", "## 11. 建议验收标准"),
            ),
            UpstreamInput(
                stage="architecture",
                artifact="架构文档",
                summary_usage="快速回看总体方案和模块范围。",
                body_usage="阅读正文以提炼总体方案与关键边界。",
                body_required=False,
                key_sections=("## 2. 总体方案概览", "## 3. 模块划分与职责"),
            ),
            UpstreamInput(
                stage="detailed_design",
                artifact="详细设计文档",
                summary_usage="快速回看开发和测试的核心设计依据。",
                body_usage="阅读正文以确认数据库、接口和测试关注点。",
                body_required=False,
                key_sections=("## 5. 数据库详细设计", "## 6. 接口详细设计", "## 11. 测试点与验收映射"),
            ),
            UpstreamInput(
                stage="db_task",
                artifact="数据库任务文档",
                summary_usage="快速回看数据库执行结论。",
                body_usage="阅读正文以确认数据库执行、校验和遗留风险。",
                body_required=False,
                key_sections=("## 8. 校验与验收", "## 12. 执行记录与结论"),
            ),
            UpstreamInput(
                stage="backend_task",
                artifact="后端任务文档",
                summary_usage="快速回看后端交付与测试结论。",
                body_usage="阅读正文以确认后端实现结果和测试情况。",
                body_required=False,
                key_sections=("## 8. 自测方案", "## 11. 执行记录与结论"),
            ),
            UpstreamInput(
                stage="frontend_task",
                artifact="前端任务文档",
                summary_usage="快速回看前端交付与验证结论。",
                body_usage="阅读正文以确认页面验证结果和剩余风险。",
                body_required=False,
                key_sections=("## 8. 自测方案", "## 11. 执行记录与结论"),
            ),
            UpstreamInput(
                stage="api_docs",
                artifact="接口文档",
                summary_usage="快速回看接口交付范围。",
                body_usage="阅读正文以确认联调和测试依据。",
                body_required=False,
                key_sections=("## 3. 接口清单", "## 6. 评审结论"),
            ),
            UpstreamInput(
                stage="test_case",
                artifact="测试用例文档",
                summary_usage="快速回看测试覆盖范围。",
                body_usage="阅读正文以确认测试范围与重点场景。",
                body_required=False,
                key_sections=("## 1. 测试范围", "## 4. 重点场景"),
            ),
            UpstreamInput(
                stage="api_test",
                artifact="接口测试文档",
                summary_usage="快速回看测试执行与通过结论。",
                body_usage="阅读正文以确认测试结果和最终阻塞情况。",
                body_required=True,
                key_sections=("## 6. 测试结论", "Pytest 脚本是否已实际执行", "`P0` 测试是否全部通过"),
            ),
        ),
        downstream_consumers=(),
    ),
}


def get_stage_contract(stage: str) -> StageContract:
    try:
        return STAGE_CONTRACTS[stage]
    except KeyError as exc:
        raise KeyError(f"Unsupported stage contract: {stage}") from exc


def list_stage_contracts() -> tuple[StageContract, ...]:
    return tuple(STAGE_CONTRACTS.values())
