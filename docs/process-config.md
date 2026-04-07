# Process Config

本文件用于声明当前项目 `docs/` 流程的入口配置。

## Core Paths

- `process_guide`: `docs/process-guide.md`
- `commands_guide`: `docs/commands.md`
- `spec_index`: `docs/spec/index.md`
- `spec_dir`: `docs/spec`
- `template_dir`: `docs/0-template`
- `skill_mapping_file`: `docs/skills安装.md`

## Workflow Defaults

- `default_new_feature_level`: `Level-1`
- `default_hotfix_level`: `Level-2`

## State Source

当用户指定某个需求目录时，当前真实流程状态以该目录下文件为准：

- `<requirement-dir>/0-process-control/process-control.md`

## Maintenance Rules

- 调整 spec 文件组织时，优先更新 `spec_index` 和 `spec_dir`
- 调整模板目录时，优先更新 `template_dir`
- 调整阶段与 skill 的绑定关系时，优先更新 `docs/skills安装.md` 以及对应 skill 中的阶段映射说明
- 不要把频繁变化的项目规范正文复制进 skill
