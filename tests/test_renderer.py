"""Tests for the renderer module."""

import tempfile
from pathlib import Path

import pytest

from src.renderer import RenderError, get_available_templates, render_typst, typst_escape


@pytest.fixture
def sample_data():
    return {
        "name": "Test User",
        "contact": {"email": "test@example.com", "phone": "123456"},
        "education": [
            {
                "institution": "Test University",
                "degree": "B.S. in Computer Science",
                "date": "2020-2024",
            }
        ],
        "experience": [
            {
                "company": "TestCorp",
                "position": "Developer",
                "date": "2024-Present",
                "highlights": ["Built features", "Fixed bugs"],
            }
        ],
        "skills": [
            {"category": "Languages", "items": ["Python", "Go"]},
        ],
    }


@pytest.fixture
def templates_dir():
    return Path(__file__).resolve().parent.parent / "templates"


class TestTypstEscape:
    def test_hash(self):
        assert typst_escape("use #hashtag") == "use \\#hashtag"

    def test_dollar(self):
        assert typst_escape("$100") == "\\$100"

    def test_at(self):
        assert typst_escape("email@test") == "email\\@test"

    def test_no_change(self):
        assert typst_escape("normal text") == "normal text"

    def test_non_string(self):
        assert typst_escape(42) == "42"


class TestGetAvailableTemplates:
    def test_finds_templates(self, templates_dir):
        templates = get_available_templates(templates_dir)
        assert "classic" in templates
        assert "modern" in templates

    def test_nonexistent_dir(self):
        templates = get_available_templates(Path("/nonexistent"))
        assert templates == []


class TestRenderTypst:
    def test_render_classic(self, sample_data, templates_dir):
        result = render_typst(sample_data, "classic", templates_dir)
        assert "Test User" in result
        assert "Test University" in result
        assert "TestCorp" in result

    def test_render_modern(self, sample_data, templates_dir):
        result = render_typst(sample_data, "modern", templates_dir)
        assert "Test User" in result

    def test_invalid_template(self, sample_data, templates_dir):
        with pytest.raises(RenderError, match="not found"):
            render_typst(sample_data, "nonexistent", templates_dir)

    def test_invalid_templates_dir(self, sample_data):
        with pytest.raises(RenderError, match="not found"):
            render_typst(sample_data, "classic", Path("/nonexistent"))

    def test_templates_dir_is_file(self, sample_data):
        """When templates_dir is a file, not a directory."""
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            file_path = Path(f.name)
        try:
            with pytest.raises(RenderError, match="not a directory"):
                render_typst(sample_data, "classic", file_path)
        finally:
            file_path.unlink(missing_ok=True)
