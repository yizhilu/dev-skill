# Spec Index

本文件用于声明项目各阶段应优先读取的规范文件。

## Global Rule

- 进入具体执行阶段前，先根据当前阶段读取对应 spec
- 如果某个阶段需要多个 spec，按本索引列出的顺序读取
- 若 spec 文件缺失、改名或拆分，应先更新本文件，再继续流程

## Stage Mapping

### `db_design`

- required: `docs/spec/db-spec.md`
- purpose: 数据库结构、字段设计、DDL 规范、约束与校验 SQL

### `db_task`

- required: `docs/spec/db-spec.md`
- purpose: 数据库任务拆分、执行 SQL、校验 SQL、落库约束

### `backend_dev`

- required: `docs/spec/backend-spec.md`
- purpose: 后端工程结构、分层边界、命名规范、实现约束

### `backend_verify`

- required: `docs/spec/test-script-spec.md`
- purpose: `Pytest + Requests` 测试脚本、执行要求、结果记录

### `frontend_dev`

- required: `docs/spec/frontend-spec.md`
- purpose: 前端工程结构、组件使用、命名和实现规范

### `frontend_verify`

- required: `docs/spec/frontend-test-spec.md`
- purpose: 前端校验、交互测试、验收约束

### `api_test`

- required: `docs/spec/test-script-spec.md`
- purpose: 接口测试脚本、执行要求、结果记录

## Optional Future Extension

如果后续新增更多规范，建议继续按“阶段名 -> required spec -> purpose”格式补充，而不是把规则散落到多个文档里。
