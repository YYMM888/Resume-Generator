"""YAML resume data parsing and validation."""

from pathlib import Path
from typing import Any

import yaml


REQUIRED_FIELDS = ["name", "contact", "education"]
CONTACT_FIELDS = ["email"]
OPTIONAL_SECTIONS = ["phone", "summary", "experience", "skills", "projects", "certifications", "languages"]


class ResumeParseError(Exception):
    """Raised when YAML parsing or validation fails."""


def load_yaml(filepath: Path) -> dict[str, Any]:
    """Load and parse a YAML resume file."""
    if not filepath.exists():
        raise ResumeParseError(f"File not found: {filepath}")

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise ResumeParseError(f"YAML format error: {e}") from e

    if not isinstance(data, dict):
        raise ResumeParseError("YAML root must be a mapping (dictionary)")

    return data


def validate_resume(data: dict[str, Any]) -> list[str]:
    """Validate resume data and return list of warnings. Raises on critical errors."""
    warnings = []

    for field in REQUIRED_FIELDS:
        if field not in data or not data[field]:
            raise ResumeParseError(f"Missing required field: '{field}'")

    contact = data.get("contact", {})
    if not isinstance(contact, dict):
        raise ResumeParseError("'contact' must be a mapping with at least 'email'")

    for field in CONTACT_FIELDS:
        if field not in contact or not contact[field]:
            raise ResumeParseError(f"Missing required contact field: '{field}'")

    education = data.get("education", [])
    if not isinstance(education, list) or len(education) == 0:
        raise ResumeParseError("'education' must be a non-empty list")

    for i, edu in enumerate(education):
        if not isinstance(edu, dict):
            raise ResumeParseError(f"education[{i}] must be a mapping")
        for key in ["institution", "degree"]:
            if key not in edu:
                raise ResumeParseError(f"education[{i}] missing required field: '{key}'")

    experience = data.get("experience", [])
    if isinstance(experience, list):
        for i, exp in enumerate(experience):
            if not isinstance(exp, dict):
                raise ResumeParseError(f"experience[{i}] must be a mapping")
            for key in ["company", "position"]:
                if key not in exp:
                    warnings.append(f"experience[{i}] missing field: '{key}'")

    return warnings


def parse_resume(filepath: Path) -> dict[str, Any]:
    """Load, validate, and return resume data."""
    data = load_yaml(filepath)
    warnings = validate_resume(data)
    return data, warnings
