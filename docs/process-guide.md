# Docs Workflow Guide

本文件是项目 `docs/` 流程的入口说明，用于告诉 Codex 和项目成员：

- 流程配置文件在哪里
- 当前项目的规范和模板目录在哪里
- 需求目录应该如何推进

与 Codex 行为本身强相关的约束，已经迁移到 skill：

- `skills/docs-process-orchestrator/`

项目内继续保留的是：

- 流程入口配置
- 技术规范正文
- 模板正文
- 各需求目录下的实际流程状态

## 1. 推荐读取顺序

进入本项目 `docs/` 流程时，建议按以下顺序读取：

1. `docs/process-config.md`
2. `docs/commands.md`
3. `docs/spec/index.md`
4. 具体需求目录下的 `0-process-control/process-control.md`

如果需求目录尚未初始化，应先初始化流程，而不是直接进入后续阶段。

## 2. 项目内各文件职责

### `docs/process-config.md`

用于声明当前项目的流程入口和目录约定，例如：

- 流程说明文件
- spec 索引文件
- 模板目录
- skill 映射文件

### `docs/spec/`

用于存放项目技术规范正文，例如：

- 后端规范
- 前端规范
- 数据库规范
- 测试脚本规范
- 前端测试规范

### `docs/spec/index.md`

用于声明每个阶段应该优先读取哪些 spec 文件。

### `docs/commands.md`

用于声明流程命令协议、命令语义、前置条件和预期动作。

### `docs/0-template/`

用于存放各阶段模板。

### `<需求目录>/0-process-control/process-control.md`

用于记录某个具体需求当前的流程状态机、阻塞项和下一步建议。

## 3. 流程等级

### Level-1

适用于：

- 新功能开发
- 重大业务逻辑变更
- 新增模块

默认执行全量流程，不应随意跳步。

### Level-2

适用于：

- Bug 修复
- 文案调整
- 不涉及核心逻辑变化的微调

允许按确认后的裁剪策略跳过部分阶段或合并部分设计文档。

## 4. 阶段目录约定

典型需求目录结构如下：

1. `0-process-control`
2. `1-requirements`
3. `2-prototype`
4. `3-architecture`
5. `4-detailed-design`
6. `5-db-task`
7. `6-backend-task`
8. `7-frontend-task`
9. `8-api-docs`
10. `9-test-case`
11. `10-api-test`

## 5. 项目约定

- 技术规范应持续维护在 `docs/spec/`，不要写死进 skill。
- 模板应持续维护在 `docs/0-template/`，不要复制出多份来源。
- 当 spec 或模板结构变化时，优先更新 `docs/process-config.md` 和 `docs/spec/index.md`。
- 如果某阶段需要绑定外部 skill，优先更新 `docs/skills安装.md` 和 skill 的阶段映射文件。
- `process-control.md` 应优先保持“状态机”属性，不要重新膨胀成第二份流程说明书。

## 6. 当前推荐 skill

当前项目推荐使用：

- `docs-process-orchestrator`

它负责：

- 按阶段推进流程
- 读取项目配置
- 检查阶段门禁
- 判断 spec 和 skill 依赖
- 识别阻塞项

它不负责承载技术规范正文和模板正文。
