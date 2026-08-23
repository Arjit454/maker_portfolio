"""
utils/generator.py
-------------------
Renders one of the 6 portfolio templates using Jinja2, filling it
with the structured resume data. Every template is fully self
contained (CSS is embedded inside the template file), so the
downloaded portfolio.html works with no server needed.
"""

import os
from jinja2 import Environment, FileSystemLoader, select_autoescape

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
PORTFOLIOS_DIR = os.path.join(BASE_DIR, "templates", "portfolios")

env = Environment(
    loader=FileSystemLoader(PORTFOLIOS_DIR),
    autoescape=select_autoescape(["html"]),
)

# Metadata shown on the template-selection cards in the dashboard
TEMPLATES = [
    {
        "id": "template1",
        "file": "template1.html",
        "name": "Aurora",
        "description": "Dark navy with blue/purple glass cards. Great for AI/ML developers.",
        "accent": "#7c5cff",
    },
    {
        "id": "template2",
        "file": "template2.html",
        "name": "Minimal Pro",
        "description": "Clean white layout with a timeline. Great for students & job seekers.",
        "accent": "#2563eb",
    },
    {
        "id": "template3",
        "file": "template3.html",
        "name": "Neon Tech",
        "description": "Dark, glowing, terminal-inspired. Great for software developers.",
        "accent": "#00e5ff",
    },
    {
        "id": "template4",
        "file": "template4.html",
        "name": "Creative Gradient",
        "description": "Bold gradients and blob shapes. Great for creative developers.",
        "accent": "#ff5da2",
    },
    {
        "id": "template5",
        "file": "template5.html",
        "name": "Executive",
        "description": "Premium navy + white, elegant typography. Great for corporate roles.",
        "accent": "#0f3d63",
    },
    {
        "id": "template6",
        "file": "template6.html",
        "name": "Glass Portfolio",
        "description": "Soft glassmorphism with floating cards. Great for modern tech pros.",
        "accent": "#22c55e",
    },
]

TEMPLATE_FILE_BY_ID = {t["id"]: t["file"] for t in TEMPLATES}


def render_portfolio(data: dict, template_id: str) -> str:
    """Renders the chosen template with the given resume data and returns HTML."""
    file_name = TEMPLATE_FILE_BY_ID.get(template_id)
    if not file_name:
        raise ValueError(f"Unknown template id: {template_id}")

    template = env.get_template(file_name)
    return template.render(**data)
