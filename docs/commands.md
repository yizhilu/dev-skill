# Commands Guide

本文件用于统一声明 `docs/` 流程中的 V2 命令协议。

目标：

- 让用户知道当前活跃入口是什么
- 让 Codex 知道每个命令的语义、前置条件和预期动作
- 让命令层与当前 V2 实现保持一致

---

## Global Commands

### `INIT_PROCESS`

用途：

- 初始化某个需求目录的流程控制结构

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/init_process.py \
  --name "需求名称" \
  --type NEW_FEATURE
```

### `CHECK_PROCESS`

用途：

- 检查当前流程状态、阻塞项、门禁摘要和下一步建议

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/check_process.py \
  --requirement-dir "docs/需求名称"
```

说明：

- V2 下，`CHECK_PROCESS` 不再只看文件存在
- 会检查摘要、正文和关键章节是否可消费

---

## Document Commands

### `START_REQUIREMENT`

用途：

- 生成需求草稿 prompt bundle 或写回需求草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_requirement_ai.py \
  --requirement-dir "docs/需求名称" \
  --raw-input "原始需求"
```

### `CONFIRM_REQUIREMENT`

用途：

- 校验需求文档是否足以支撑下游，然后确认定稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_requirement.py \
  --requirement-dir "docs/需求名称"
```

### `START_PROTOTYPE`

用途：

- 生成原型草稿 prompt bundle 或写回原型草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_prototype_ai.py \
  --requirement-dir "docs/需求名称" \
  --has-reference-code no
```

### `CONFIRM_PROTOTYPE`

用途：

- 校验原型文档是否足以支撑架构、详细设计和前端任务，然后确认定稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_prototype.py \
  --requirement-dir "docs/需求名称"
```

### `START_ARCHITECTURE`

用途：

- 生成架构草稿 prompt bundle 或写回架构草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_architecture_ai.py \
  --requirement-dir "docs/需求名称"
```

### `CONFIRM_ARCHITECTURE`

用途：

- 校验架构文档是否足以支撑详细设计，然后确认定稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_architecture.py \
  --requirement-dir "docs/需求名称"
```

### `START_DETAILED_DESIGN`

用途：

- 生成详细设计草稿 prompt bundle 或写回详细设计草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_detailed_design_ai.py \
  --requirement-dir "docs/需求名称"
```

### `CONFIRM_DETAILED_DESIGN`

用途：

- 校验详细设计是否足以支撑 DB、后端、前端和测试阶段，然后确认定稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_detailed_design.py \
  --requirement-dir "docs/需求名称"
```

### `START_API_DOCS`

用途：

- 生成接口文档草稿 prompt bundle 或写回接口文档草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_api_docs_ai.py \
  --requirement-dir "docs/需求名称"
```

### `CONFIRM_API_DOCS`

用途：

- 校验接口文档是否足以支撑联调和接口测试，然后确认定稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_api_docs.py \
  --requirement-dir "docs/需求名称"
```

### `START_TEST_CASE`

用途：

- 生成测试用例草稿 prompt bundle 或写回测试用例草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_test_case.py \
  --requirement-dir "docs/需求名称"
```

### `CONFIRM_TEST_CASE`

用途：

- 校验测试用例是否足以支撑接口测试，然后确认定稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_test_case.py \
  --requirement-dir "docs/需求名称"
```

---

## Execution Commands

### `START_DB_TASK`

用途：

- 生成数据库任务草稿 prompt bundle 或写回数据库任务草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_db_task_ai.py \
  --requirement-dir "docs/需求名称"
```

### `COMPLETE_DB_TASK`

用途：

- 记录数据库真实执行和校验结果，并完成数据库任务阶段

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_db_task.py \
  --requirement-dir "docs/需求名称" \
  --executed yes \
  --validated yes
```

### `SPLIT_BACKEND_TASK`

用途：

- 生成后端任务草稿与任务拆分结果

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/split_backend_task_ai.py \
  --requirement-dir "docs/需求名称" \
  --backend-dir "/实际后端目录"
```

### `EXEC_BACKEND_TASK`

用途：

- 显式记录后端执行目录并进入真实执行阶段

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/exec_backend_task.py \
  --requirement-dir "docs/需求名称" \
  --backend-dir "/实际后端目录"
```

### `COMPLETE_BACKEND_TASK`

用途：

- 记录后端真实代码完成和测试结果，并完成后端阶段

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_backend_task.py \
  --requirement-dir "docs/需求名称" \
  --p0-done yes \
  --tested yes \
  --command "pytest tests -q"
```

### `SPLIT_FRONTEND_TASK`

用途：

- 生成前端任务草稿与任务拆分结果

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/split_frontend_task_ai.py \
  --requirement-dir "docs/需求名称" \
  --frontend-dir "/实际前端目录"
```

### `EXEC_FRONTEND_TASK`

用途：

- 显式记录前端执行目录并进入真实执行阶段

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/exec_frontend_task.py \
  --requirement-dir "docs/需求名称" \
  --frontend-dir "/实际前端目录"
```

### `COMPLETE_FRONTEND_TASK`

用途：

- 记录前端真实页面完成和 `chrome-devtools` 验证结果，并完成前端阶段

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_frontend_task.py \
  --requirement-dir "docs/需求名称" \
  --p0-done yes \
  --devtools-passed yes \
  --scope "/目标页面或主链路"
```

### `START_API_TEST`

用途：

- 生成接口测试草稿 prompt bundle 或写回接口测试草稿

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_api_test.py \
  --requirement-dir "docs/需求名称"
```

### `COMPLETE_API_TEST`

用途：

- 记录真实 `Pytest + Requests` 执行结果，并完成接口测试阶段

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_api_test.py \
  --requirement-dir "docs/需求名称" \
  --executed yes \
  --p0-passed yes \
  --command "pytest tests -q"
```

---

## Delivery Commands

### `START_DELIVERY_SUMMARY`

用途：

- 生成交付总结 prompt bundle 或写回交付总结

前置条件：

- 流程主链路已完成

说明：

- 交付总结只能汇总已确认事实
- 不允许新增未被确认的新事实

推荐脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/start_delivery_summary.py \
  --requirement-dir "docs/需求名称"
```

---

## Extension Rule

- 后续新增命令时，优先在本文件补充命令语义、前置条件和预期动作
- 如果命令影响阶段门禁、摘要协议或文档消费规则，需要同步更新：
  - `docs/process-config.md`
  - `docs/stage-summary-spec.md`
  - `docs/skill-v2-design.md`
  - `skills/docs-process-orchestrator/scripts/stage_contracts.py`
