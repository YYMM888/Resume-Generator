"""Tests for the compiler module."""

import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from src.compiler import CompileError, check_typst_installed, compile_pdf


class TestCheckTypstInstalled:
    def test_typst_not_found(self):
        with patch.object(shutil, "which", return_value=None):
            with pytest.raises(CompileError, match="Typst CLI not found"):
                check_typst_installed()

    def test_typst_found(self):
        with patch.object(shutil, "which", return_value="/usr/bin/typst"):
            path = check_typst_installed()
            assert path == "/usr/bin/typst"


class TestCompilePdfValidation:
    def test_output_path_is_directory(self):
        """compile_pdf should reject output path that is an existing directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with pytest.raises(CompileError, match="existing directory"):
                compile_pdf("// dummy", Path(tmpdir))

    def test_output_path_wrong_extension(self):
        """compile_pdf should reject non-.pdf output path."""
        with pytest.raises(CompileError, match=".pdf extension"):
            compile_pdf("// dummy", Path("output/resume.docx"))

    def test_output_parent_is_file(self):
        """compile_pdf should fail when output parent path is a file."""
        with tempfile.NamedTemporaryFile(suffix=".dat", delete=False) as f:
            file_path = Path(f.name)
        try:
            bad_output = file_path / "resume.pdf"
            with pytest.raises(CompileError, match="Cannot create"):
                compile_pdf("// dummy", bad_output)
        finally:
            file_path.unlink(missing_ok=True)
