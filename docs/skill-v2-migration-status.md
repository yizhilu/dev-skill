# Skill V2 Migration Status

本文件用于记录 `docs-process-orchestrator` 从 V1 语义迁移到 V2 语义的当前状态。

---

## 1. 已切到 V2 的核心模块

- `skills/docs-process-orchestrator/scripts/stage_contracts.py`
- `skills/docs-process-orchestrator/scripts/workflow_state.py`
- `skills/docs-process-orchestrator/scripts/check_process.py`
- `skills/docs-process-orchestrator/scripts/template_utils.py`
- `skills/docs-process-orchestrator/scripts/prompt_builders.py`

---

## 2. 已切到 V2 的文档确认链

- `skills/docs-process-orchestrator/scripts/confirm_requirement.py`
- `skills/docs-process-orchestrator/scripts/confirm_prototype.py`
- `skills/docs-process-orchestrator/scripts/confirm_architecture.py`
- `skills/docs-process-orchestrator/scripts/confirm_detailed_design.py`
- `skills/docs-process-orchestrator/scripts/confirm_api_docs.py`
- `skills/docs-process-orchestrator/scripts/confirm_test_case.py`

说明：

- 这些脚本已不再只是重命名文件
- 已改为“先校验文档可消费性，再允许确认”

---

## 3. 已切到 V2 的主要 AI-first 生成链

- `skills/docs-process-orchestrator/scripts/start_requirement_ai.py`
- `skills/docs-process-orchestrator/scripts/start_prototype_ai.py`
- `skills/docs-process-orchestrator/scripts/start_architecture_ai.py`
- `skills/docs-process-orchestrator/scripts/start_detailed_design_ai.py`
- `skills/docs-process-orchestrator/scripts/start_api_docs_ai.py`
- `skills/docs-process-orchestrator/scripts/start_db_task_ai.py`
- `skills/docs-process-orchestrator/scripts/start_test_case.py`
- `skills/docs-process-orchestrator/scripts/start_api_test.py`
- `skills/docs-process-orchestrator/scripts/split_backend_task_ai.py`
- `skills/docs-process-orchestrator/scripts/split_frontend_task_ai.py`

说明：

- 已改为 contract 驱动 prompt
- 已开始回写“消费依据 / 门禁摘要 / 解除建议”

---

## 4. 旧脚本清理状态

旧的 V1 生成与拆分脚本已经从活跃目录中移除。

说明：

- 旧生成/拆分语义不再保留在脚本目录中
- 当前目录下只保留 V2 活跃实现

---

## 5. 执行链与完成链迁移状态

### 执行链
- 已迁移：
  - `skills/docs-process-orchestrator/scripts/exec_backend_task.py`
  - `skills/docs-process-orchestrator/scripts/exec_frontend_task.py`

### 完成链
- 已迁移：
  - `skills/docs-process-orchestrator/scripts/complete_db_task.py`
  - `skills/docs-process-orchestrator/scripts/complete_backend_task.py`
  - `skills/docs-process-orchestrator/scripts/complete_frontend_task.py`
  - `skills/docs-process-orchestrator/scripts/complete_api_test.py`

### 尚未切到 V2 的阶段入口

- 无

---

## 6. 后续收尾建议

1. 根据真实样例需求，补齐缺失的 `stage-summary.md`
2. 根据真实文档结构，继续细化关键章节检测规则
3. 视需要补充端到端演练或回归脚本

---

## 7. 当前结论

当前迁移状态可以概括为：

- 文档型阶段主链已基本切到 V2
- 生成链主入口已基本切到 V2
- 执行链和完成链已切到 V2
- 活跃主链脚本已全部切到 V2
- 旧生成/拆分脚本已从活跃目录清理
