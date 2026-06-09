"""Command-line interface for the resume generator."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .compiler import CompileError, compile_pdf
from .parser import ResumeParseError, parse_resume
from .renderer import RenderError, get_available_templates, render_typst


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).resolve().parent.parent


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="resume-generator",
        description="Generate professional PDF resumes from YAML files using Typst.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # build command
    build_parser = subparsers.add_parser("build", help="Build PDF from YAML resume")
    build_parser.add_argument("input", type=Path, help="Path to YAML resume file")
    build_parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="Output PDF path (default: same name as input with .pdf extension)"
    )
    build_parser.add_argument(
        "-t", "--template", type=str, default="classic",
        help="Template name (default: classic)"
    )
    build_parser.add_argument(
        "--templates-dir", type=Path, default=None,
        help="Custom templates directory"
    )

    # list-templates command
    subparsers.add_parser("list-templates", help="List available templates")

    # validate command
    validate_parser = subparsers.add_parser("validate", help="Validate a YAML resume file")
    validate_parser.add_argument("input", type=Path, help="Path to YAML resume file")

    return parser


def validate_build_args(args: argparse.Namespace, project_root: Path) -> tuple[Path, Path] | str:
    """Validate build command arguments. Returns (templates_dir, output_path) or error string."""
    # Resolve templates directory
    if args.templates_dir is not None:
        templates_dir = args.templates_dir.resolve()
        if not templates_dir.exists():
            return f"Templates directory does not exist: {templates_dir}"
        if not templates_dir.is_dir():
            return f"Templates path is not a directory: {templates_dir}"
    else:
        templates_dir = project_root / "templates"

    # Resolve output path
    if args.output is not None:
        output_path = args.output.resolve()
    else:
        output_path = args.input.resolve().with_suffix(".pdf")

    if output_path.exists() and output_path.is_dir():
        return f"Output path is an existing directory, not a file: {output_path}"

    if output_path.suffix.lower() != ".pdf":
        return f"Output path must have .pdf extension, got: '{output_path.suffix}'"

    output_parent = output_path.parent
    if not output_parent.exists():
        try:
            output_parent.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            return f"Cannot create output directory '{output_parent}': {e}"
    elif not output_parent.is_dir():
        return f"Output parent path is not a directory: {output_parent}"

    return templates_dir, output_path


def cmd_build(args: argparse.Namespace) -> int:
    """Execute the build command."""
    project_root = get_project_root()

    result = validate_build_args(args, project_root)
    if isinstance(result, str):
        print(f"  ERROR: {result}", file=sys.stderr)
        return 1
    templates_dir, output_path = result

    print(f"[1/3] Parsing resume: {args.input}")
    try:
        data, warnings = parse_resume(args.input)
    except ResumeParseError as e:
        print(f"  ERROR: {e}", file=sys.stderr)
        return 1

    for w in warnings:
        print(f"  WARNING: {w}")

    print(f"[2/3] Rendering template: {args.template}")
    try:
        typst_source = render_typst(data, args.template, templates_dir)
    except RenderError as e:
        print(f"  ERROR: {e}", file=sys.stderr)
        return 1

    print(f"[3/3] Compiling PDF: {output_path}")
    try:
        result_path = compile_pdf(typst_source, output_path)
    except CompileError as e:
        print(f"  ERROR: {e}", file=sys.stderr)
        return 1

    print(f"\nDone! Resume generated: {result_path}")
    return 0


def cmd_list_templates(args: argparse.Namespace) -> int:
    """Execute the list-templates command."""
    project_root = get_project_root()
    templates_dir = project_root / "templates"
    templates = get_available_templates(templates_dir)

    if not templates:
        print("No templates found.")
        return 1

    print("Available templates:")
    for name in sorted(templates):
        print(f"  - {name}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Execute the validate command."""
    print(f"Validating: {args.input}")
    try:
        data, warnings = parse_resume(args.input)
    except ResumeParseError as e:
        print(f"  ERROR: {e}", file=sys.stderr)
        return 1

    for w in warnings:
        print(f"  WARNING: {w}")

    print("  Valid! All required fields present.")
    return 0


def main() -> int:
    """Main CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 0

    commands = {
        "build": cmd_build,
        "list-templates": cmd_list_templates,
        "validate": cmd_validate,
    }

    handler = commands.get(args.command)
    if handler:
        return handler(args)

    parser.print_help()
    return 0
