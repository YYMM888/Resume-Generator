"""Tests for CLI parameter validation and path boundary cases."""

import tempfile
from argparse import Namespace
from pathlib import Path

import pytest

from src.cli import validate_build_args


@pytest.fixture
def project_root():
    return Path(__file__).resolve().parent.parent


@pytest.fixture
def valid_input(project_root):
    return project_root / "examples" / "sample.yaml"


class TestValidateBuildArgs:
    """Test validate_build_args for various boundary conditions."""

    def _make_args(self, input_path, output=None, template="classic", templates_dir=None):
        return Namespace(
            input=input_path,
            output=output,
            template=template,
            templates_dir=templates_dir,
        )

    def test_valid_defaults(self, valid_input, project_root):
        args = self._make_args(valid_input)
        result = validate_build_args(args, project_root)
        assert isinstance(result, tuple)
        templates_dir, output_path = result
        assert templates_dir.is_dir()
        assert output_path.suffix == ".pdf"

    def test_nonexistent_templates_dir(self, valid_input, project_root):
        args = self._make_args(
            valid_input,
            templates_dir=Path("Z:/nonexistent/fake/templates"),
        )
        result = validate_build_args(args, project_root)
        assert isinstance(result, str)
        assert "does not exist" in result

    def test_templates_dir_is_a_file(self, valid_input, project_root):
        """When --templates-dir points to a file instead of a directory."""
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            file_path = Path(f.name)
        try:
            args = self._make_args(valid_input, templates_dir=file_path)
            result = validate_build_args(args, project_root)
            assert isinstance(result, str)
            assert "not a directory" in result
        finally:
            file_path.unlink(missing_ok=True)

    def test_relative_multilevel_nonexistent_templates_dir(self, valid_input, project_root):
        """Multi-level relative path that doesn't resolve to an existing directory."""
        fake_relative = Path("../../nonexistent/deep/nested/templates")
        args = self._make_args(valid_input, templates_dir=fake_relative)
        result = validate_build_args(args, project_root)
        assert isinstance(result, str)
        assert "does not exist" in result

    def test_output_path_is_existing_directory(self, valid_input, project_root):
        """When -o points to an existing directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            args = self._make_args(valid_input, output=Path(tmpdir))
            result = validate_build_args(args, project_root)
            assert isinstance(result, str)
            assert "existing directory" in result

    def test_output_path_wrong_extension(self, valid_input, project_root):
        """When output path doesn't end with .pdf."""
        args = self._make_args(valid_input, output=Path("output/resume.txt"))
        result = validate_build_args(args, project_root)
        assert isinstance(result, str)
        assert ".pdf extension" in result

    def test_output_path_no_extension(self, valid_input, project_root):
        """When output path has no extension at all."""
        args = self._make_args(valid_input, output=Path("output/resume"))
        result = validate_build_args(args, project_root)
        assert isinstance(result, str)
        assert ".pdf extension" in result

    def test_output_parent_is_a_file(self, valid_input, project_root):
        """When the parent of the output path is actually a file."""
        with tempfile.NamedTemporaryFile(suffix=".dat", delete=False) as f:
            file_path = Path(f.name)
        try:
            # output path like /tmp/somefile.dat/resume.pdf — parent is a file
            bad_output = file_path / "resume.pdf"
            args = self._make_args(valid_input, output=bad_output)
            result = validate_build_args(args, project_root)
            assert isinstance(result, str)
            assert "not a directory" in result or "Cannot create" in result
        finally:
            file_path.unlink(missing_ok=True)

    def test_valid_custom_templates_dir(self, valid_input, project_root):
        """A valid custom templates directory should pass."""
        templates_dir = project_root / "templates"
        args = self._make_args(valid_input, templates_dir=templates_dir)
        result = validate_build_args(args, project_root)
        assert isinstance(result, tuple)
        resolved_dir, _ = result
        assert resolved_dir == templates_dir.resolve()

    def test_valid_output_with_new_subdirectory(self, valid_input, project_root):
        """Output in a new subdirectory that can be created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / "sub" / "deep" / "resume.pdf"
            args = self._make_args(valid_input, output=output)
            result = validate_build_args(args, project_root)
            assert isinstance(result, tuple)
            _, resolved_output = result
            assert resolved_output.suffix == ".pdf"
            assert resolved_output.parent.exists()
