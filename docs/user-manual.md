# Docs Process User Manual

本手册面向实际使用者，说明如何使用当前 V2 版本的 `docs-process-orchestrator`。

适用对象：

- 使用 Codex 按阶段推进需求交付的人
- 需要快速接手这套 `docs/` 流程的人
- 希望按统一规范产出需求、设计、开发、测试和交付文档的人

---

## 1. 先看什么

建议按这个顺序理解和使用：

1. `docs/process-config.md`
2. `docs/commands.md`
3. `docs/spec/index.md`
4. `docs/skill-v2-design.md`
5. 具体需求目录下的 `0-process-control/process-control.md`

如果你只想快速上手，可以直接看：

- 本手册
- `docs/标准样例-意见反馈/`

---

## 2. 这套 V2 流程解决什么问题

V2 的核心不是“让 AI 写很多文档”，而是：

- 让流程按统一状态机推进
- 让文档成为开发和测试依据
- 让下游阶段消费“摘要 + 正文”
- 让开发和测试显式依赖上游文档
- 让完成状态必须来自真实执行结果

最高规则只有一句话：

**文档作为开发和测试依据，不是独立产物。**

---

## 3. 目录结构怎么理解

### 项目级入口

- `docs/process-guide.md`
- `docs/process-config.md`
- `docs/commands.md`
- `docs/spec/index.md`
- `docs/skill-v2-design.md`
- `docs/skill-v2-migration-status.md`

### 模板与规范

- `docs/0-template/`
- `docs/spec/`

### 需求实例目录

每个需求目录默认包含：

```text
0-process-control
1-requirements
2-prototype
3-architecture
4-detailed-design
5-db-task
6-backend-task
7-frontend-task
8-api-docs
9-test-case
10-api-test
11-delivery-summary
```

其中：

- 正式正文放在各阶段目录下
- `stage-summary.md` 作为阶段摘要单独存放
- `process-control.md` 是状态机展示文件，不是说明书

---

## 4. 读取顺序和消费规则

### 读取顺序

在推进任何阶段前，建议按下面顺序读取：

1. `docs/process-config.md`
2. `docs/commands.md`
3. `docs/spec/index.md`
4. `<requirement-dir>/0-process-control/process-control.md`
5. 当前阶段需要的上游 `stage-summary.md`
6. 当前阶段需要的上游正式文档正文

### 重要规则

- `Stage Summary` 用于导航
- 正式文档正文用于执行
- 下游阶段默认同时消费“摘要 + 正文”
- 不能因为文件存在就视为可推进
- 必须满足“文档可被下游消费”才允许推进

---

## 5. 当前活跃脚本怎么分

### 流程控制

- `skills/docs-process-orchestrator/scripts/init_process.py`
- `skills/docs-process-orchestrator/scripts/check_process.py`

### 文档生成入口

- `start_requirement_ai.py`
- `start_prototype_ai.py`
- `start_architecture_ai.py`
- `start_detailed_design_ai.py`
- `start_api_docs_ai.py`
- `start_test_case.py`
- `start_api_test.py`
- `start_delivery_summary.py`

### 开发任务生成入口

- `start_db_task_ai.py`
- `split_backend_task_ai.py`
- `split_frontend_task_ai.py`

### 文档确认入口

- `confirm_requirement.py`
- `confirm_prototype.py`
- `confirm_architecture.py`
- `confirm_detailed_design.py`
- `confirm_api_docs.py`
- `confirm_test_case.py`

### 执行与完成入口

- `exec_backend_task.py`
- `exec_frontend_task.py`
- `complete_db_task.py`
- `complete_backend_task.py`
- `complete_frontend_task.py`
- `complete_api_test.py`

说明：

- 旧的 V1 生成/拆分脚本已经清理
- 当前目录只保留 V2 活跃脚本

---

## 6. 推荐推进顺序

### 1. 初始化

```bash
python3 skills/docs-process-orchestrator/scripts/init_process.py \
  --name "需求名称" \
  --type NEW_FEATURE
```

### 2. 需求阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_requirement_ai.py \
  --requirement-dir "docs/需求名称" \
  --raw-input "原始需求"
```

确认需求：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_requirement.py \
  --requirement-dir "docs/需求名称"
```

### 3. 原型阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_prototype_ai.py \
  --requirement-dir "docs/需求名称" \
  --has-reference-code no
```

确认原型：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_prototype.py \
  --requirement-dir "docs/需求名称"
```

### 4. 架构阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_architecture_ai.py \
  --requirement-dir "docs/需求名称"
```

确认架构：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_architecture.py \
  --requirement-dir "docs/需求名称"
```

### 5. 详细设计阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_detailed_design_ai.py \
  --requirement-dir "docs/需求名称"
```

确认详细设计：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_detailed_design.py \
  --requirement-dir "docs/需求名称"
```

### 6. 数据库任务阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_db_task_ai.py \
  --requirement-dir "docs/需求名称"
```

数据库任务完成：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_db_task.py \
  --requirement-dir "docs/需求名称" \
  --executed yes \
  --validated yes
```

### 7. 后端任务阶段

```bash
python3 skills/docs-process-orchestrator/scripts/split_backend_task_ai.py \
  --requirement-dir "docs/需求名称" \
  --backend-dir "/实际后端目录"
```

进入执行：

```bash
python3 skills/docs-process-orchestrator/scripts/exec_backend_task.py \
  --requirement-dir "docs/需求名称" \
  --backend-dir "/实际后端目录"
```

完成：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_backend_task.py \
  --requirement-dir "docs/需求名称" \
  --p0-done yes \
  --tested yes \
  --command "pytest tests -q"
```

### 8. 前端任务阶段

```bash
python3 skills/docs-process-orchestrator/scripts/split_frontend_task_ai.py \
  --requirement-dir "docs/需求名称" \
  --frontend-dir "/实际前端目录"
```

进入执行：

```bash
python3 skills/docs-process-orchestrator/scripts/exec_frontend_task.py \
  --requirement-dir "docs/需求名称" \
  --frontend-dir "/实际前端目录"
```

完成：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_frontend_task.py \
  --requirement-dir "docs/需求名称" \
  --p0-done yes \
  --devtools-passed yes \
  --scope "/页面或主链路"
```

### 9. 接口文档阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_api_docs_ai.py \
  --requirement-dir "docs/需求名称"
```

确认接口文档：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_api_docs.py \
  --requirement-dir "docs/需求名称"
```

### 10. 测试用例阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_test_case.py \
  --requirement-dir "docs/需求名称"
```

确认测试用例：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_test_case.py \
  --requirement-dir "docs/需求名称"
```

### 11. 接口测试阶段

```bash
python3 skills/docs-process-orchestrator/scripts/start_api_test.py \
  --requirement-dir "docs/需求名称"
```

接口测试完成：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_api_test.py \
  --requirement-dir "docs/需求名称" \
  --executed yes \
  --p0-passed yes \
  --command "pytest tests -q"
```

### 12. 交付总结

```bash
python3 skills/docs-process-orchestrator/scripts/start_delivery_summary.py \
  --requirement-dir "docs/需求名称"
```

---

## 7. 什么时候一定要跑 `CHECK_PROCESS`

建议在这些时机一定执行一次：

- 每完成一个阶段后
- 每次准备进入下一个大阶段前
- 每次怀疑状态和文档不一致时
- 每次忘了“下一步该做什么”时

V2 下，`CHECK_PROCESS` 会优先看：

- 上游摘要是否齐备
- 上游正文是否齐备
- 关键章节是否齐备
- 当前阶段是否真的可被下游消费

---

## 8. 文档确认现在是什么意思

在 V2 中，`confirm_*` 不再只是重命名文件。

它的含义是：

- 校验文档结构是否完整
- 校验关键章节是否齐备
- 校验评审结论是否允许进入下游
- 校验文档是否足以支撑下游开发和测试

只有这些条件满足，才允许确认。

---

## 9. 显式结果确认现在是什么意思

数据库、后端、前端、接口测试这些阶段继续采用“显式结果确认”。

意思是：

- skill 不伪造真实执行
- 你必须明确提供真实结果
- 没有真实结果，就不能进入完成态

这正是 V2 用来保证“完成状态可信”的关键机制。

---

## 10. 推荐参考哪个目录

当前推荐参考目录：

- `docs/标准样例-意见反馈/`

适合：

- 了解每个阶段最终产物长什么样
- 检查新需求目录有没有走偏
- 回归测试这套 V2 流程

---

## 11. 常见问题

### 1. 为什么还要看 `process-control.md`

因为它是状态机展示文件，不是说明文档。

### 2. 为什么阶段摘要要单独放 `stage-summary.md`

因为 V2 明确要求：

- 摘要用于导航
- 正文用于执行

摘要单独存在，更适合下游快速消费。

### 3. 为什么有些门禁明明文件都在，还是不给过

因为 V2 判断的是“文档可消费”，不是“文件存在”。

### 4. 为什么真实执行阶段还要传 `yes/no`

因为这些阶段的完成态必须依赖真实结果，而不是 AI 或脚本自动假设成功。

---

## 12. 最后建议

- 用脚本推进，不要手工乱改状态
- 每个阶段结束后都跑一次 `CHECK_PROCESS`
- 下游推进前先看摘要，再读正文
- 真实执行类阶段不要跳过结果确认
- 优先参考 `docs/标准样例-意见反馈/`
