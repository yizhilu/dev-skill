# Docs Workflow README

本文件说明如何在当前项目中实际使用 `docs/` 流程。

这套结构已经拆成了 4 层：

- 流程入口说明：`docs/process-guide.md`
- 路径与配置入口：`docs/process-config.md`
- 命令协议：`docs/commands.md`
- 规范索引：`docs/spec/index.md`

当前 skill 能力总览见：

- `docs/skill-overview.md`

阶段摘要协议见：

- `docs/stage-summary-spec.md`

面向使用者的操作手册见：

- `docs/user-manual.md`

迁移到新项目时的落地指南见：

- `docs/project-migration-guide.md`

具体需求的运行状态不放在这些总览文件里，而是放在需求目录自己的：

- `<requirement-dir>/0-process-control/process-control.md`

## 1. 建议读取顺序

开始一个需求时，建议按这个顺序进入上下文：

1. `docs/process-config.md`
2. `docs/commands.md`
3. `docs/spec/index.md`
4. `<requirement-dir>/0-process-control/process-control.md`

如果需求目录还不存在，先执行初始化流程。

## 2. 目录职责

### 项目级文件

- `docs/process-guide.md`
  - 说明这套流程是什么，以及各文件职责
- `docs/process-config.md`
  - 声明流程入口、模板目录、spec 目录、skill 映射文件
- `docs/commands.md`
  - 定义流程命令、前置条件和预期动作
- `docs/spec/index.md`
  - 定义各阶段应读取哪些 spec
- `docs/skills安装.md`
  - 定义推荐 skill 及安装来源

### 资源目录

- `docs/spec/`
  - 存放后端、前端、数据库、测试等规范正文
- `docs/0-template/`
  - 存放需求、原型、设计、任务、测试等模板

### 需求实例目录

每个需求建议使用如下结构：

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
```

## 3. 实际使用方式

### 示例 A：新功能

用户输入：

```text
INIT_PROCESS [TYPE:NEW]
```

预期结果：

- 创建需求目录
- 创建标准阶段目录
- 创建 `0-process-control/process-control.md`
- 将任务类型设为 `NEW_FEATURE`
- 将流程等级设为 `Level-1`

也可以直接执行初始化脚本：

```bash
python3 skills/docs-process-orchestrator/scripts/init_process.py --name "意见反馈" --type NEW_FEATURE
```

继续推进需求阶段：

```text
START_REQUIREMENT
需求：需要开发意见反馈功能，支持用户提交反馈，后台查看并回复。
```

预期结果：

- 使用需求模板生成 `1-requirements/需求文档-待评审.md`
- 更新 `process-control.md`

也可以直接执行：

```bash
python3 skills/docs-process-orchestrator/scripts/start_requirement.py \
  --requirement-dir "docs/意见反馈" \
  --raw-input "需要开发意见反馈功能，支持用户提交反馈，后台查看并回复。"
```

确认需求：

```text
CONFIRM_REQUIREMENT
```

预期结果：

- 将需求文档推进为 `-已确定`
- 更新状态
- 不自动推进到下一阶段

检查当前流程：

```bash
python3 skills/docs-process-orchestrator/scripts/check_process.py --requirement-dir "docs/意见反馈"
```

预期结果：

- 输出当前阶段
- 输出主要阻塞点
- 输出下一步建议命令

### 示例 B：原型阶段

用户输入：

```text
START_PROTOTYPE
```

执行前要先确认：

- 当前需求是否已确认
- 是否存在可参考的前端代码
- 如果存在，是否已经给出代码目录

只有这些前置条件满足，才进入原型文档和静态页面产出。

也可以直接执行：

```bash
python3 skills/docs-process-orchestrator/scripts/start_prototype.py \
  --requirement-dir "docs/需求名称" \
  --has-reference-code no
```

原型评审完成后：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_prototype.py --requirement-dir "docs/需求名称"
```

进入架构阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/start_architecture.py --requirement-dir "docs/需求名称"
```

架构评审完成后：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_architecture.py --requirement-dir "docs/需求名称"
```

进入详细设计阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/start_detailed_design.py --requirement-dir "docs/需求名称"
```

详细设计评审完成后：

```bash
python3 skills/docs-process-orchestrator/scripts/confirm_detailed_design.py --requirement-dir "docs/需求名称"
```

进入数据库任务阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/start_db_task.py --requirement-dir "docs/需求名称"
```

数据库任务执行并校验通过后：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_db_task.py \
  --requirement-dir "docs/需求名称" \
  --executed yes \
  --validated yes \
  --environment 开发
```

进入后端任务拆分阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/split_backend_task.py --requirement-dir "docs/需求名称"
```

进入后端执行阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/exec_backend_task.py \
  --requirement-dir "docs/需求名称" \
  --backend-dir "/实际后端目录"
```

后端开发完成并测试通过后：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_backend_task.py \
  --requirement-dir "docs/需求名称" \
  --p0-done yes \
  --tested yes \
  --command "pytest tests -q"
```

进入前端任务拆分阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/split_frontend_task.py --requirement-dir "docs/需求名称"
```

进入前端执行阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/exec_frontend_task.py \
  --requirement-dir "docs/需求名称" \
  --frontend-dir "/实际前端目录"
```

前端开发完成并页面验证通过后：

```bash
python3 skills/docs-process-orchestrator/scripts/complete_frontend_task.py \
  --requirement-dir "docs/需求名称" \
  --p0-done yes \
  --devtools-passed yes \
  --scope "/目标页面或主链路"
```

进入接口文档阶段：

```bash
python3 skills/docs-process-orchestrator/scripts/start_api_docs.py --requirement-dir "docs/需求名称"
```

流程主链路完成后，可生成最终交付总结：

```bash
python3 skills/docs-process-orchestrator/scripts/start_delivery_summary.py --requirement-dir "docs/需求名称"
```

### 示例 C：后端或前端执行

进入代码执行前，必须补齐这些输入：

- 已完成任务拆分
- 已读取对应 spec
- 已确认现有实现目录
- 已查看现有代码风格

后端完成判定依赖：

- `Pytest + Requests` 脚本
- 真实执行结果

前端完成判定依赖：

- `chrome-devtools` 测试
- 真实交互验证结果

## 4. 常用命令

常用命令入口见：

- `docs/commands.md`

常用命令包括：

- `INIT_PROCESS [TYPE:NEW/BUG]`
- `CHECK_PROCESS`
- `START_REQUIREMENT`
- `CONFIRM_REQUIREMENT`
- `START_PROTOTYPE`
- `CONFIRM_PROTOTYPE`
- `START_ARCHITECTURE`
- `START_DETAILED_DESIGN`
- `START_DB_TASK`
- `SPLIT_BACKEND_TASK`
- `EXEC_BACKEND_TASK`
- `SPLIT_FRONTEND_TASK`
- `EXEC_FRONTEND_TASK`
- `START_API_DOCS`
- `START_TEST_CASE`
- `START_API_TEST`

## 5. 推荐使用方式

如果当前环境可用，推荐结合 skill 使用：

- `docs-process-orchestrator`

推荐职责划分：

- skill 负责约束 Codex 如何推进流程
- `docs/process-config.md` 负责声明入口路径
- `docs/commands.md` 负责声明命令协议
- `docs/spec/index.md` 负责声明阶段和 spec 的映射
- `docs/spec/*` 负责规范正文
- `docs/0-template/*` 负责模板正文
- `<requirement-dir>/0-process-control/process-control.md` 负责真实运行状态

## 6. 维护建议

- 增加新命令时，先更新 `docs/commands.md`
- 新增或改名 spec 时，先更新 `docs/spec/index.md`
- 调整模板路径时，先更新 `docs/process-config.md`
- 不要把频繁变化的规范正文复制进 skill
- 不要让项目入口文件再次膨胀成新的“大一统 AGENTS 文档”
