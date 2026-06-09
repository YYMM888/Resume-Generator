"""Typst compilation to PDF."""

import shutil
import subprocess
import tempfile
from pathlib import Path


class CompileError(Exception):
    """Raised when Typst compilation fails."""


def check_typst_installed() -> str:
    """Check if Typst CLI is available. Returns the path to the executable."""
    typst_path = shutil.which("typst")
    if typst_path is None:
        raise CompileError(
            "Typst CLI not found. Please install it:\n"
            "  - Windows: winget install --id Typst.Typst\n"
            "  - macOS: brew install typst\n"
            "  - Linux: cargo install typst-cli\n"
            "  - Or download from: https://github.com/typst/typst/releases"
        )
    return typst_path


def compile_pdf(typst_source: str, output_path: Path, font_paths: list[Path] | None = None) -> Path:
    """Compile Typst source string to PDF."""
    typst_path = check_typst_installed()

    output_path = output_path.resolve()

    if output_path.exists() and output_path.is_dir():
        raise CompileError(f"Output path is an existing directory: {output_path}")

    if output_path.suffix.lower() != ".pdf":
        raise CompileError(f"Output path must have .pdf extension, got: '{output_path.suffix}'")

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        raise CompileError(f"Cannot create output directory '{output_path.parent}': {e}")

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".typ", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(typst_source)
        tmp_path = Path(tmp.name)

    try:
        cmd = [typst_path, "compile", str(tmp_path), str(output_path)]

        if font_paths:
            for fp in font_paths:
                cmd.extend(["--font-path", str(fp)])

        result = subprocess.run(
            cmd, capture_output=True, timeout=30, encoding="utf-8", errors="replace"
        )

        if result.returncode != 0:
            error_msg = (result.stderr or "").strip() or (result.stdout or "").strip()
            raise CompileError(f"Typst compilation failed:\n{error_msg}")

        if not output_path.exists():
            raise CompileError("Compilation succeeded but PDF file was not created")

        return output_path
    except subprocess.TimeoutExpired:
        raise CompileError("Typst compilation timed out (30s)")
    except FileNotFoundError:
        raise CompileError("Typst executable not found during compilation")
    finally:
        tmp_path.unlink(missing_ok=True)
