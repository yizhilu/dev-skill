# Docs Process Skill Overview

本文件用于说明当前 `docs-process-orchestrator` skill 已经支持的能力范围、对应脚本和当前闭环情况。

## 1. 当前 skill

- skill 名称：`docs-process-orchestrator`
- skill 入口：`skills/docs-process-orchestrator/SKILL.md`

## 2. 当前已支持的主命令

### 全局控制

- `INIT_PROCESS`
- `CHECK_PROCESS`

### 需求阶段

- `START_REQUIREMENT`
- `CONFIRM_REQUIREMENT`

### 原型阶段

- `START_PROTOTYPE`
- `CONFIRM_PROTOTYPE`

### 架构阶段

- `START_ARCHITECTURE`
- `CONFIRM_ARCHITECTURE`

### 详细设计阶段

- `START_DETAILED_DESIGN`
- `CONFIRM_DETAILED_DESIGN`

### 数据库任务阶段

- `START_DB_TASK`
- `COMPLETE_DB_TASK`

说明：

- 当前 `COMPLETE_DB_TASK` 采用“显式执行结果确认”模式
- 不会伪造真实数据库执行

### 后端任务阶段

- `SPLIT_BACKEND_TASK`
- `EXEC_BACKEND_TASK`
- `COMPLETE_BACKEND_TASK`

说明：

- `EXEC_BACKEND_TASK` 负责确认目录和初始化测试脚手架
- `COMPLETE_BACKEND_TASK` 采用“显式结果确认”模式

### 前端任务阶段

- `SPLIT_FRONTEND_TASK`
- `EXEC_FRONTEND_TASK`
- `COMPLETE_FRONTEND_TASK`

说明：

- `COMPLETE_FRONTEND_TASK` 采用“显式页面验证结果确认”模式

### 交付文档阶段

- `START_API_DOCS`
- `CONFIRM_API_DOCS`
- `START_TEST_CASE`
- `CONFIRM_TEST_CASE`
- `START_API_TEST`
- `COMPLETE_API_TEST`

## 3. 当前已实现脚本

### 核心流程

- `skills/docs-process-orchestrator/scripts/init_process.py`
- `skills/docs-process-orchestrator/scripts/check_process.py`

### 需求与设计

- `skills/docs-process-orchestrator/scripts/start_requirement.py`
- `skills/docs-process-orchestrator/scripts/confirm_requirement.py`
- `skills/docs-process-orchestrator/scripts/start_prototype.py`
- `skills/docs-process-orchestrator/scripts/confirm_prototype.py`
- `skills/docs-process-orchestrator/scripts/start_architecture.py`
- `skills/docs-process-orchestrator/scripts/confirm_architecture.py`
- `skills/docs-process-orchestrator/scripts/start_detailed_design.py`
- `skills/docs-process-orchestrator/scripts/confirm_detailed_design.py`

### 实施与开发

- `skills/docs-process-orchestrator/scripts/start_db_task.py`
- `skills/docs-process-orchestrator/scripts/complete_db_task.py`
- `skills/docs-process-orchestrator/scripts/split_backend_task.py`
- `skills/docs-process-orchestrator/scripts/exec_backend_task.py`
- `skills/docs-process-orchestrator/scripts/complete_backend_task.py`
- `skills/docs-process-orchestrator/scripts/split_frontend_task.py`
- `skills/docs-process-orchestrator/scripts/exec_frontend_task.py`
- `skills/docs-process-orchestrator/scripts/complete_frontend_task.py`

### 交付与测试

- `skills/docs-process-orchestrator/scripts/start_api_docs.py`
- `skills/docs-process-orchestrator/scripts/confirm_api_docs.py`
- `skills/docs-process-orchestrator/scripts/start_test_case.py`
- `skills/docs-process-orchestrator/scripts/confirm_test_case.py`
- `skills/docs-process-orchestrator/scripts/start_api_test.py`
- `skills/docs-process-orchestrator/scripts/complete_api_test.py`

## 4. 当前闭环情况

当前已经具备完整闭环的阶段：

- 需求阶段
- 原型阶段
- 架构阶段
- 详细设计阶段
- 数据库任务阶段
- 后端任务阶段
- 前端任务阶段
- 接口文档阶段
- 测试用例阶段
- 接口测试阶段

说明：

- “闭环”表示已经支持从阶段开始到阶段完成的状态推进
- 某些执行型阶段采用“显式结果确认”模式，而不是直接替代真实执行

## 5. 仍然属于增强项的部分

- 对真实代码仓目录做更深的结构分析
- 对真实测试报告文件做自动汇总
- 自动生成最终交付总结
- 前端 `chrome-devtools` 实测过程与结果自动回填
- 数据库真实 MCP 执行结果自动回填

## 6. 当前已引入的 AI 体验优化

- 统一的流程配置入口：`docs/process-config.md`
- 统一的命令协议：`docs/commands.md`
- 统一的规范索引：`docs/spec/index.md`
- 统一的阶段摘要协议：`docs/stage-summary-spec.md`
- `CHECK_PROCESS` 可作为流程状态读取和决策辅助入口
- `process-control.md` 已收敛为更接近状态机的结构
## 7. 推荐使用顺序

1. 先看 `docs/process-config.md`
2. 再看 `docs/commands.md`
3. 再看 `docs/spec/index.md`
4. 再进入具体需求目录的 `process-control.md`
5. 按阶段命令或脚本推进

## 8. 当前推荐阅读入口

- `docs/process-guide.md`
- `docs/README.md`
- `docs/commands.md`
- `docs/skill-overview.md`
- `skills/docs-process-orchestrator/SKILL.md`
