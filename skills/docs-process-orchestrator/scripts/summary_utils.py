from __future__ import annotations


def sanitize_document_content(content: str) -> str:
    lines = content.splitlines()
    if not lines:
        return content

    title = lines[0].strip()
    start_index = None
    for idx, line in enumerate(lines[1:], start=1):
        stripped = line.strip()
        if stripped.startswith("## 0. ") or stripped.startswith("## 1. "):
            start_index = idx
            break

    if start_index is not None:
        lines = [title, ""] + lines[start_index:]

    for idx, line in enumerate(lines):
        if line.strip() == "## 使用说明":
            lines = lines[:idx]
            break

    while lines and not lines[-1].strip():
        lines.pop()

    return "\n".join(lines) + "\n"


def fill_stage_summary(
    content: str,
    *,
    conclusion: str,
    confirmed_inputs: str,
    outputs: str,
    next_stage_points: str,
    risks: str,
) -> str:
    content = sanitize_document_content(content)

    if "## Stage Summary" not in content:
        suffix = (
            "\n\n## Stage Summary\n\n"
            f"- **阶段结论**：{conclusion}\n"
            f"- **已确认输入**：{confirmed_inputs}\n"
            f"- **关键产出**：{outputs}\n"
            f"- **下一阶段必须读取的点**：{next_stage_points}\n"
            f"- **仍需注意的风险**：{risks}\n"
        )
        return content.rstrip() + suffix

    replacements = {
        "- **阶段结论**：": f"- **阶段结论**：{conclusion}",
        "- **已确认输入**：": f"- **已确认输入**：{confirmed_inputs}",
        "- **关键产出**：": f"- **关键产出**：{outputs}",
        "- **下一阶段必须读取的点**：": f"- **下一阶段必须读取的点**：{next_stage_points}",
        "- **仍需注意的风险**：": f"- **仍需注意的风险**：{risks}",
    }
    for source, target in replacements.items():
        content = content.replace(source, target, 1)
    return content
