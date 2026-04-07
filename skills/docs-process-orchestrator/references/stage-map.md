# Stage Map

This file defines what Codex must check before each stage.

## Global control stage

### `0-process-control`

- Purpose: initialize process, inspect status, record blockers, decide level.
- Required supporting skill: `find-skills`
- Key project files:
  - `docs/skills安装.md`
  - `0-process-control/process-control.md`

## Requirements

### `1-requirements`

- Required supporting skill: `fun-brainstorming`
- Typical template source: `docs/0-template/requirement-template.md`
- Output goal: draft and confirm the requirement document

## Prototype

### `2-prototype`

- Required supporting skill: `ui-ux-pro-max`
- Optional supporting skill: `frontend-design`
- Typical template source: `docs/0-template/prototype-template.md`
- Mandatory precondition: confirm whether frontend reference code exists

## Architecture

### `3-architecture`

- No dedicated mandatory skill is defined in the current project mapping
- Typical template source: `docs/0-template/architecture-template.md`

## Detailed design

### `4-detailed-design`

- Required supporting skill when data design is involved: `database-schema-design`
- Typical template source: `docs/0-template/detailed-design-template.md`

## DB task

### `5-db-task`

- Required supporting skill: `database-schema-design`
- Required project spec:
  - `docs/spec/db-spec.md`
- Typical template source: `docs/0-template/db-task-split-template.md`
- Required output expectation:
  - executable SQL
  - verification SQL

## Backend task

### `6-backend-task`

- No dedicated mandatory stage skill is defined in the current project mapping
- Required project specs:
  - `docs/spec/backend-spec.md`
  - `docs/spec/test-script-spec.md`
- Typical template source: `docs/0-template/backend-task-split-template.md`
- Mandatory precondition:
  - confirmed implementation directory path
  - existing code style review
  - task split artifact present before execution

## Frontend task

### `7-frontend-task`

- Required supporting skill: `frontend-design`
- Optional supporting skills:
  - `ui-ux-pro-max`
  - `frontend-code-review`
- Required project specs:
  - `docs/spec/frontend-spec.md`
  - `docs/spec/frontend-test-spec.md`
- Typical template source: `docs/0-template/frontend-task-split-template.md`
- Mandatory precondition:
  - confirmed implementation directory path
  - existing code style review
  - task split artifact present before execution

## API docs

### `8-api-docs`

- No dedicated mandatory stage skill is defined in the current project mapping
- Typical template source: `docs/0-template/api-docs-template.md`

## Test case

### `9-test-case`

- Required supporting skill: `webapp-testing`
- Typical template source: `docs/0-template/test-case-template.md`

## API test

### `10-api-test`

- Required supporting skill: `webapp-testing`
- Optional supporting skill: `find-bugs`
- Required project spec:
  - `docs/spec/test-script-spec.md`
- Typical template source: `docs/0-template/api-test-template.md`
- Required output expectation:
  - runnable `Pytest + Requests` test scripts
  - real execution result

## Suggested future project config

For better reuse, move project paths into a small config entry file, for example:

- `docs/process-config.md`
- `spec_index: docs/spec/index.md`
- `template_dir: docs/0-template`
- `skill_mapping: docs/skills安装.md`
