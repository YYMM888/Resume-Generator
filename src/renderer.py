"""Jinja2 template rendering for Typst source generation."""

from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, TemplateNotFound


class RenderError(Exception):
    """Raised when template rendering fails."""


def get_available_templates(templates_dir: Path) -> list[str]:
    """List available template names (without .typ.j2 extension)."""
    if not templates_dir.exists():
        return []
    return [p.stem.replace(".typ", "") for p in templates_dir.glob("*.typ.j2")]


def render_typst(data: dict[str, Any], template_name: str, templates_dir: Path) -> str:
    """Render resume data into Typst source using a Jinja2 template."""
    if not templates_dir.exists():
        raise RenderError(f"Templates directory not found: {templates_dir}")

    if not templates_dir.is_dir():
        raise RenderError(f"Templates path is not a directory: {templates_dir}")

    template_file = f"{template_name}.typ.j2"
    template_path = templates_dir / template_file

    if not template_path.exists():
        available = get_available_templates(templates_dir)
        raise RenderError(
            f"Template '{template_name}' not found. "
            f"Available templates: {', '.join(available) if available else 'none'}"
        )

    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.filters["typst_escape"] = typst_escape

    try:
        template = env.get_template(template_file)
        return template.render(**data)
    except Exception as e:
        raise RenderError(f"Template rendering failed: {e}") from e


def typst_escape(text: str) -> str:
    """Escape special Typst characters in text."""
    if not isinstance(text, str):
        return str(text)
    replacements = [
        ("\\", "\\\\"),
        ("#", "\\#"),
        ("$", "\\$"),
        ("@", "\\@"),
        ("<", "\\<"),
        (">", "\\>"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text
