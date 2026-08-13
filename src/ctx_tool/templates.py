from typing import Dict

TEMPLATES: Dict[str, str] = {
    "generic": """You are picking up work on this project session. Below is a structured snapshot of the workspace, including progress log, git state, code diffs, and project structure. Read carefully and continue the implementation seamlessly.""",
    "cursor": """[CURSOR HANDOFF SESSION]
You are Cursor AI assistant. Resume the active coding task using the project context below. Follow project conventions and build upon the recent uncommitted changes and progress logs.""",
    "copilot": """[GITHUB COPILOT HANDOFF]
System Prompt / Context Handoff:
Use the provided session progress log, git diff, and project tree to continue answering requests and modifying code.""",
    "claude": """[CLAUDE CODE / CLAUDE SESSION HANDOFF]
You are Claude assisting in a software development task.
Below is the current workspace state. Use this information to understand where the task currently stands, what changes were made, and what to work on next.""",
    "chatgpt": """[CHATGPT CODE SESSION HANDOFF]
Below is the full development context snapshot (git branch, diffs, progress logs, and directory tree). Please acknowledge receipt and continue assisting with the next step.""",
}


def get_template_preamble(template_name: str) -> str:
    """Return template preamble string by name or generic default."""
    return TEMPLATES.get(template_name.lower(), TEMPLATES["generic"])
