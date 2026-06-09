"""Tests for the parser module."""

import tempfile
from pathlib import Path

import pytest
import yaml

from src.parser import ResumeParseError, load_yaml, parse_resume, validate_resume


@pytest.fixture
def valid_data():
    return {
        "name": "Test User",
        "contact": {"email": "test@example.com", "phone": "123456"},
        "education": [{"institution": "Test University", "degree": "B.S. in CS"}],
        "experience": [
            {"company": "Corp", "position": "Dev", "highlights": ["Did things"]}
        ],
    }


@pytest.fixture
def valid_yaml_file(valid_data):
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".yaml", delete=False, encoding="utf-8"
    ) as f:
        yaml.dump(valid_data, f, allow_unicode=True)
        return Path(f.name)


class TestLoadYaml:
    def test_load_valid_file(self, valid_yaml_file):
        data = load_yaml(valid_yaml_file)
        assert data["name"] == "Test User"

    def test_file_not_found(self):
        with pytest.raises(ResumeParseError, match="File not found"):
            load_yaml(Path("nonexistent.yaml"))

    def test_invalid_yaml(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False, encoding="utf-8"
        ) as f:
            f.write("invalid: yaml: content: [")
            path = Path(f.name)
        with pytest.raises(ResumeParseError, match="YAML format error"):
            load_yaml(path)

    def test_non_dict_root(self):
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False, encoding="utf-8"
        ) as f:
            f.write("- item1\n- item2\n")
            path = Path(f.name)
        with pytest.raises(ResumeParseError, match="root must be a mapping"):
            load_yaml(path)


class TestValidateResume:
    def test_valid_data(self, valid_data):
        warnings = validate_resume(valid_data)
        assert warnings == []

    def test_missing_name(self, valid_data):
        del valid_data["name"]
        with pytest.raises(ResumeParseError, match="Missing required field: 'name'"):
            validate_resume(valid_data)

    def test_missing_email(self, valid_data):
        del valid_data["contact"]["email"]
        with pytest.raises(ResumeParseError, match="Missing required contact field: 'email'"):
            validate_resume(valid_data)

    def test_empty_education(self, valid_data):
        valid_data["education"] = []
        with pytest.raises(ResumeParseError, match="Missing required field: 'education'"):
            validate_resume(valid_data)

    def test_education_missing_field(self, valid_data):
        valid_data["education"] = [{"institution": "Test"}]
        with pytest.raises(ResumeParseError, match="missing required field: 'degree'"):
            validate_resume(valid_data)

    def test_experience_warning(self, valid_data):
        valid_data["experience"] = [{"highlights": ["something"]}]
        warnings = validate_resume(valid_data)
        assert any("missing field" in w for w in warnings)


class TestParseResume:
    def test_full_pipeline(self, valid_yaml_file):
        data, warnings = parse_resume(valid_yaml_file)
        assert data["name"] == "Test User"
        assert isinstance(warnings, list)
