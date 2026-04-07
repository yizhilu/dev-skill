# Docs Process Project Migration Guide

本文件用于说明如何把当前 V2 版本的 `docs-process-orchestrator` 迁移到一个新项目中使用。

目标：

- 明确 skill 应该放在哪里
- 明确新项目里必须有哪些 `docs/` 文件
- 明确哪些内容可以直接复用，哪些必须按项目定制
- 明确迁移后的最小验证方法
- 明确 V2 和旧版的差异

---

## 1. 迁移的核心前提

迁移 V2 前，先确认下面这条原则：

**文档作为开发和测试依据，不是独立产物。**

这意味着新项目迁移时，不只是把脚本和模板复制过去，还必须保证：

- 下游阶段会消费上游文档
- `Stage Summary` 和正式正文都存在
- 开发和测试阶段显式依赖上游文档
- 完成状态来自真实执行结果

如果只是把模板复制过去，但项目中不会真正按文档推进开发和测试，那不算完成 V2 迁移。

---

## 2. 放置方式

### 方式 A：项目内使用

适合：

- 第一次迁移
- 需要和项目一起调试
- 需要快速修改 skill 行为

目录建议：

```text
<project-root>/
├── skills/
│   └── docs-process-orchestrator/
└── docs/
```

### 方式 B：全局复用

适合：

- 多项目共用同一套 skill
- skill 已经稳定

目录建议：

```text
~/.codex/skills/docs-process-orchestrator/
<project-root>/docs/
```

### 当前推荐

第一次迁移优先使用：

- 方式 A：项目内使用

---

## 3. 新项目最小目录结构

建议在新项目中准备如下结构：

```text
<project-root>/
├── skills/
│   └── docs-process-orchestrator/
└── docs/
    ├── process-guide.md
    ├── process-config.md
    ├── commands.md
    ├── stage-summary-spec.md
    ├── skill-v2-design.md
    ├── user-manual.md
    ├── project-migration-guide.md
    ├── skills安装.md
    ├── spec/
    │   ├── index.md
    │   ├── backend-spec.md
    │   ├── frontend-spec.md
    │   ├── db-spec.md
    │   ├── test-script-spec.md
    │   └── frontend-test-spec.md
    └── 0-template/
        ├── process-control-template.md
        ├── requirement-template.md
        ├── prototype-template.md
        ├── architecture-template.md
        ├── detailed-design-template.md
        ├── db-task-split-template.md
        ├── backend-task-split-template.md
        ├── frontend-task-split-template.md
        ├── api-docs-template.md
        ├── test-case-template.md
        ├── api-test-template.md
        ├── delivery-summary-template.md
        └── test-script-template/
```

---

## 4. 需要直接复制的内容

建议直接从当前项目复制这些内容：

### Skill 本体

- `skills/docs-process-orchestrator/`

### V2 流程文件

- `docs/process-guide.md`
- `docs/process-config.md`
- `docs/commands.md`
- `docs/stage-summary-spec.md`
- `docs/skill-v2-design.md`
- `docs/user-manual.md`
- `docs/project-migration-guide.md`
- `docs/skills安装.md`

### 模板目录

- `docs/0-template/`

### Spec 索引

- `docs/spec/index.md`

---

## 5. 需要按新项目定制的内容

以下内容通常不能原样照搬，必须按新项目技术栈和工程结构修改。

### `docs/spec/backend-spec.md`

需要改成新项目真实的：

- 后端语言和框架
- 模块结构
- 包结构
- 命名规范
- 测试方式

### `docs/spec/frontend-spec.md`

需要改成新项目真实的：

- 前端框架
- 目录结构
- 组件库
- 样式体系
- 路由和状态管理约定

### `docs/spec/db-spec.md`

需要改成新项目真实的：

- 数据库类型
- 表命名规范
- 字段命名规范
- 审计字段规范
- 索引规范

### `docs/spec/test-script-spec.md`

需要改成新项目真实的：

- 测试框架
- 环境变量
- 登录方式
- 执行命令
- 报告输出路径

### `docs/spec/frontend-test-spec.md`

需要改成新项目真实的：

- 页面验证方式
- 必测主流程
- 控制台检查要求
- 路由入口

### `docs/skills安装.md`

需要改成新项目实际要用的 skill 列表和安装来源。

---

## 6. 当前 V2 已替代旧实现的地方

迁移时要特别注意，当前 skill 已经不是旧版。

### 已发生的变化

- 主链脚本已经切到 V2
- 文档确认不是重命名，而是 readiness 校验
- `CHECK_PROCESS` 不再只看文件存在，而是看文档可消费性
- 下游默认消费“摘要 + 正文”
- `stage-summary.md` 成为正式摘要文件
- 旧生成/拆分脚本已经从活跃目录清理

### 迁移时不要再依赖旧路径

不要再按旧文档或旧习惯使用：

- `start_requirement.py`
- `start_prototype.py`
- `start_architecture.py`
- `start_detailed_design.py`
- `start_db_task.py`
- `start_api_docs.py`
- `split_backend_task.py`
- `split_frontend_task.py`

当前应使用对应的 V2 活跃入口。

---

## 7. 推荐迁移顺序

建议按下面顺序落地，不要一口气全部改完：

1. 复制 `skills/docs-process-orchestrator/`
2. 复制 `docs/0-template/`
3. 复制项目级流程文件：
   - `process-guide.md`
   - `process-config.md`
   - `commands.md`
   - `stage-summary-spec.md`
   - `skill-v2-design.md`
   - `user-manual.md`
4. 修改 `docs/spec/*`
5. 修改 `docs/skills安装.md`
6. 创建一个最小样例需求做验证

---

## 8. 迁移后的最小验证步骤

不要直接上真实需求，先验证一个样例需求。

### Step 1：初始化一个样例需求

```bash
python3 skills/docs-process-orchestrator/scripts/init_process.py \
  --name "样例需求" \
  --type NEW_FEATURE
```

### Step 2：生成需求草稿

```bash
python3 skills/docs-process-orchestrator/scripts/start_requirement_ai.py \
  --requirement-dir "docs/样例需求" \
  --raw-input "这里写一个测试需求"
```

### Step 3：检查流程状态

```bash
python3 skills/docs-process-orchestrator/scripts/check_process.py \
  --requirement-dir "docs/样例需求"
```

### Step 4：确认门禁是否按 V2 工作

确认输出里至少能看到：

- 当前阶段
- 当前阶段状态
- 是否满足文档消费门禁
- 当前阶段消费依据
- 门禁摘要

如果这些都正常，说明：

- skill 路径没问题
- 模板路径没问题
- `docs/` 结构没问题
- V2 的流程和门禁内核可正常运行

---

## 9. 每个真实需求目录会长什么样

每个真实需求在 `docs/` 下会生成一个独立目录，例如：

```text
docs/意见反馈/
├── 0-process-control/
│   └── process-control.md
├── 1-requirements/
│   ├── 需求文档-已确定.md
│   └── stage-summary.md
├── 2-prototype/
│   ├── 原型文档-已确定.md
│   └── stage-summary.md
├── 3-architecture/
├── 4-detailed-design/
├── 5-db-task/
├── 6-backend-task/
├── 7-frontend-task/
├── 8-api-docs/
├── 9-test-case/
├── 10-api-test/
└── 11-delivery-summary/
```

重点不是目录名，而是：

- 正式正文在阶段目录
- 摘要独立存为 `stage-summary.md`
- 状态由 `process-control.md` 统一展示

---

## 10. 迁移后的推荐使用方式

在新项目里，建议始终按下面顺序使用：

1. 先看：
   - `docs/process-config.md`
   - `docs/commands.md`
   - `docs/spec/index.md`
2. 再进入具体需求目录的 `process-control.md`
3. 每完成一个阶段，都跑一次：
   - `check_process.py`
4. 准备进入下游前，确认摘要和正文是否都齐备

---

## 11. 常见错误

### 错误 1：只复制了 skill，没有复制 `docs/0-template/`

结果：

- 脚本找不到模板

### 错误 2：`docs/spec/*` 没有按新项目改

结果：

- 流程能跑
- 但产出会偏离项目实际技术栈和工程结构

### 错误 3：迁移后还按旧脚本名使用

结果：

- 跟当前活跃实现不一致
- 后续维护会继续回到 V1 心智模型

### 错误 4：有正文但没有 `stage-summary.md`

结果：

- 下游消费体验差
- `CHECK_PROCESS` 会认为摘要链不完整

### 错误 5：只看摘要，不读正文

结果：

- 会违背 V2 的核心规则
- 下游容易缺失开发和测试细节

---

## 12. 推荐参考样例

当前推荐参考目录：

- `docs/标准样例-意见反馈/`

适合：

- 了解每阶段最终产物长什么样
- 检查新项目迁移后有没有走偏
- 回归测试这套 V2 流程

---

## 13. 最后建议

- 先迁移，再验证，再上真实需求
- 优先改 `docs/spec/*`
- 每个阶段结束后都执行一次 `check_process.py`
- 下游推进前确认“摘要 + 正文”都可消费
- 真实执行类阶段不要跳过结果确认
- 优先参考 `docs/标准样例-意见反馈/`
