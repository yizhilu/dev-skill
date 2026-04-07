from __future__ import annotations


OUTPUT_TEMPLATE_START = "<!-- OUTPUT_TEMPLATE_START -->"
OUTPUT_TEMPLATE_END = "<!-- OUTPUT_TEMPLATE_END -->"
AI_INSTRUCTIONS_START = "<!-- AI_INSTRUCTIONS_START -->"
AI_INSTRUCTIONS_END = "<!-- AI_INSTRUCTIONS_END -->"
AI_HINT_START = "<!-- AI_HINT_START -->"
AI_HINT_END = "<!-- AI_HINT_END -->"


def extract_output_template(template: str) -> str:
    if OUTPUT_TEMPLATE_START not in template:
        body = template
    else:
        _, _, rest = template.partition(OUTPUT_TEMPLATE_START)
        body = rest
        if OUTPUT_TEMPLATE_END in rest:
            body, _, _ = rest.partition(OUTPUT_TEMPLATE_END)
    while AI_HINT_START in body and AI_HINT_END in body:
        before, _, rest = body.partition(AI_HINT_START)
        _, _, after = rest.partition(AI_HINT_END)
        body = before.rstrip() + "\n" + after.lstrip("\n")
    return body.lstrip("\n")


def extract_ai_instructions(template: str) -> str:
    if AI_INSTRUCTIONS_START not in template:
        return ""
    _, _, rest = template.partition(AI_INSTRUCTIONS_START)
    body = rest
    if AI_INSTRUCTIONS_END in rest:
        body, _, _ = rest.partition(AI_INSTRUCTIONS_END)
    return body.strip()
