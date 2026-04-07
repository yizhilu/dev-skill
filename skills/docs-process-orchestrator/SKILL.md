---
name: docs-process-orchestrator
description: Orchestrate a gated docs workflow for product delivery in the local project docs directory, including process control, document generation, development execution, and test execution across requirement, prototype, architecture, detailed design, DB task, backend task, frontend task, API docs, test case, API test, and delivery summary stages.
---

# Docs Process Orchestrator

Use this skill when the user wants Codex to initialize, inspect, or advance a staged docs workflow under the project `docs/` directory.

This skill is a V2 workflow system, not a loose collection of scripts.

Its highest rule is:

**Documents are development and testing inputs, not standalone outputs.**

## What This Skill Owns

- Workflow control
- Document structure and document-consumption rules
- AI-first document generation
- Development execution flow
- Test execution flow
- Gate checks, blockers, and execution records

## What This Skill Does Not Own

- Project-specific specs content
- Project-specific template bodies
- Requirement business facts outside the local project docs

Keep those in the project:

- Specs: `docs/spec/`
- Templates: `docs/0-template/`
- Requirement runtime state: `<requirement-dir>/0-process-control/process-control.md`

## First Read Order

1. Read `docs/process-config.md`.
2. Read `docs/commands.md`.
3. Read `docs/spec/index.md`.
4. If working in a specific requirement directory, read `0-process-control/process-control.md`.
5. Before advancing any stage, check whether upstream documents are actually consumable, not merely present.

## Core V2 Rules

- Do not treat file existence as sufficient gate evidence.
- Downstream stages should normally consume both `Stage Summary` and formal document body.
- Summary is navigation; body is execution evidence.
- Document confirmation must validate downstream consumability before finalizing.
- Development and testing stages must explicitly depend on upstream documents.
- AI may generate document body and summary, but may not fabricate execution or test results.
- Completion states for DB, backend, frontend, and API test must come from real execution results.

## Runtime Model

The skill operates as one unified system with four responsibilities:

1. Process control
2. Document specification
3. Development execution
4. Test execution

The main runtime modules are:

- `scripts/stage_contracts.py`
- `scripts/workflow_state.py`
- `scripts/check_process.py`
- `scripts/template_utils.py`
- `scripts/prompt_builders.py`

## Contract-Driven Workflow

V2 is driven by stage contracts rather than stage-local prompt text.

Read these first when changing workflow behavior:

- `scripts/stage_contracts.py`
- `references/document-consumption-matrix.md`
- `docs/skill-v2-design.md`
- `docs/skill-v2-migration-status.md`

Stage contracts define:

- AI role
- Writing goal
- Hard constraints
- Prohibited output
- Summary requirements
- Upstream inputs
- Downstream consumers

## Active Stage Scripts

The active V2 path is:

- `scripts/init_process.py`
- `scripts/check_process.py`
- `scripts/start_requirement_ai.py`
- `scripts/start_prototype_ai.py`
- `scripts/start_architecture_ai.py`
- `scripts/start_detailed_design_ai.py`
- `scripts/start_db_task_ai.py`
- `scripts/split_backend_task_ai.py`
- `scripts/split_frontend_task_ai.py`
- `scripts/start_api_docs_ai.py`
- `scripts/start_test_case.py`
- `scripts/start_api_test.py`
- `scripts/start_delivery_summary.py`
- `scripts/confirm_requirement.py`
- `scripts/confirm_prototype.py`
- `scripts/confirm_architecture.py`
- `scripts/confirm_detailed_design.py`
- `scripts/confirm_api_docs.py`
- `scripts/confirm_test_case.py`
- `scripts/exec_backend_task.py`
- `scripts/exec_frontend_task.py`
- `scripts/complete_db_task.py`
- `scripts/complete_backend_task.py`
- `scripts/complete_frontend_task.py`
- `scripts/complete_api_test.py`

Older V1 generation and split scripts have been explicitly marked with `.del.py` and should not be used as the basis for new changes.

## Working Rules

- If the user is asking to inspect state, use `check_process.py` semantics.
- If the user is asking to generate or advance a document stage, use the V2 prompt-bundle path.
- If the user is asking to confirm a document, validate readiness before finalizing.
- If the user is asking to enter execution, record real execution prerequisites and upstream evidence.
- If the user is asking to complete execution, require real results and write them back explicitly.
- If a required upstream summary or body is missing, surface a blocker.
- If a required key section is missing from upstream documents, surface a blocker.

## References

- Workflow rules: `references/process-rules.md`
- Stage/spec mapping: `references/stage-map.md`
- Blocker rules: `references/blocker-rules.md`
- Document consumption matrix: `references/document-consumption-matrix.md`

## Design Intent

This skill should remain a stable V2 runtime.

Fast-changing project facts stay in the local `docs/` tree.
Workflow logic, document-consumption rules, and state semantics stay in the skill runtime.
