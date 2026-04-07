# Blocker Rules

This file defines when Codex must stop a stage and how to recover.

## Core blocker policy

- If a required input is missing, do not proceed as if it exists.
- If a required skill is unavailable, ask whether the user wants to skip it.
- If the user does not approve skipping, keep the stage blocked.
- If a required spec has not been read, do not start the execution work for that stage.

## Stage-specific blockers

### `0-process-control`

- Block if `find-skills` is required by the project and cannot be used, unless the user approves skipping it.

### `1-requirements`

- Block if `fun-brainstorming` is required and unavailable, unless the user approves skipping it.

### `2-prototype`

- Block if `ui-ux-pro-max` is required and unavailable, unless the user approves skipping it.
- Block if frontend reference status has not been confirmed.
- Block if the user says reference code exists but does not provide the directory path.

### `4-detailed-design` and `5-db-task`

- Block if data design depends on `database-schema-design` and the user does not approve skipping it.
- Block if `docs/spec/db-spec.md` has not been read before DB design or DB execution.

### `6-backend-task`

- Block if the implementation directory path is not confirmed.
- Block if `docs/spec/backend-spec.md` has not been read before coding.
- Block if `docs/spec/test-script-spec.md` has not been read before completion verification.
- Block if test scripts are missing, not executed, or do not pass required P0 cases.

### `7-frontend-task`

- Block if `frontend-design` is required and unavailable, unless the user approves skipping it.
- Block if the implementation directory path is not confirmed.
- Block if `docs/spec/frontend-spec.md` has not been read before coding.
- Block if `docs/spec/frontend-test-spec.md` has not been read before completion verification.
- Block if `chrome-devtools` tests were not executed or did not pass.

### `9-test-case` and `10-api-test`

- Block if `webapp-testing` is required and unavailable, unless the user approves skipping it.
- Block if API test scripts are missing, not executed, or do not pass required P0 cases.

## Fallback guidance

- Prefer surfacing a clear blocker over making silent assumptions.
- If the project has no mandatory skill mapped for a stage, do not claim the stage already satisfies mandatory-skill enforcement.
- If the project later adds `docs/process-config.md` or `docs/spec/index.md`, use those as the primary source of truth instead of hardcoded paths.

## Recommended self-check loop

1. Identify user intent and task type.
2. Read process state.
3. Check required skill availability.
4. Check required spec files for the stage.
5. Confirm implementation path if code execution is involved.
6. Review upstream finalized artifacts.
7. Produce the artifact.
8. Update process control state and blockers.
