# Process Rules

This file contains the workflow rules extracted from `docs/process-guide.md` and related project docs, rewritten as skill-facing process guidance.

## Workflow goal

Codex should help produce and maintain requirement, design, task, and test artifacts in a controlled staged flow under the project `docs/` directory.

## Global principles

- Identify the task type before doing stage work.
- Read process control before generating or modifying stage artifacts.
- Do not bypass stage gates.
- Do not use unconfirmed documents as confirmed inputs.
- Do not silently resolve upstream and downstream conflicts. Stop and point them out.

## Tailored process levels

### Level-1

Use for `NEW_FEATURE`, major logic changes, or new modules.

- Run the full staged flow.
- Do not skip stages without an explicit project rule.

### Level-2

Use for `HOTFIX_BUG` or minor changes.

- Prototype may be skipped if interaction changes are not involved.
- Architecture and detailed design may be merged.
- Requirements can be simplified to current problem and fix plan.
- `0-process-control` and required verification stages must still be maintained.

## Required first check

Before working in any requirement directory, read:

- the project command guide, if present
- `0-process-control/process-control.md`

If it does not exist, initialize the process instead of jumping into later stages.

## Canonical stage structure

Typical directories:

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

Level-2 may omit or merge some stages according to the confirmed tailoring rules.

## Stage gate baseline

- A downstream stage may proceed only when the upstream stage is marked `-已确定` or `-已完成`.
- Confirming a requirement does not automatically advance to the next stage.
- A later stage must cross-check scope, rules, interfaces, and assumptions from earlier confirmed artifacts.

## Execution-specific rules

### Prototype

- Ask whether a frontend reference implementation already exists.
- If the user says yes, require the implementation path before producing prototype docs or static pages.

### Backend and frontend execution

- Require the existing implementation directory path before coding.
- Read the current code structure and style before implementation.
- Do not invent a disconnected style unless the user explicitly asks for a rebuild or refactor.

### DB task

- If schema changes are involved, produce executable SQL and verification SQL.
- Do not claim DB task completion without real execution and validation.

### Backend completion

- Do not claim completion without `Pytest + Requests` scripts and actual execution evidence.

### Frontend completion

- Do not claim completion without `chrome-devtools` based testing.

## Naming rules

- Draft states: `-待评审`, `-待执行`
- Finalized states: `-已确定`, `-已完成`
- Reserved files:
  - `process-control.md`
  - `task-db.sql`
  - `后端任务清单.md`
  - `前端任务清单.md`

## Prohibited behavior

- Do not skip Level-1 stages without justification.
- Do not force heavyweight deliverables in Level-2 without need.
- Do not mark DB work complete without actual execution.
- Do not ignore blockers recorded in `process-control.md`.
- Do not start content production in a stage that requires a skill before checking that skill.
- Do not skip a missing required skill unless the user explicitly approves it.
- Do not start implementation without the required spec reads and implementation path confirmation.
