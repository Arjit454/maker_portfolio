"""
utils/parser.py
----------------
Cleans and validates the JSON text returned by Gemini, and fills in
any missing fields with safe defaults so the templates never break.
"""

import json
import re

DEFAULT_SCHEMA = {
    "name": "",
    "headline": "",
    "about": "",
    "email": "",
    "phone": "",
    "location": "",
    "profile_image": "",
    "social_links": {"github": "", "linkedin": "", "twitter": "", "portfolio": ""},
    "skills": [],
    "education": [],
    "experience": [],
    "projects": [],
    "certifications": [],
    "achievements": [],
    "languages": [],
    "interests": [],
}


def _strip_markdown_fences(text: str) -> str:
    """Removes ```json ... ``` or ``` ... ``` wrappers if present."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _extract_json_object(text: str) -> str:
    """Grabs the substring between the first '{' and the last '}'."""
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found in the AI response.")
    return text[start:end + 1]


def validate_and_clean(raw_text: str) -> dict:
    """
    Takes the raw text returned by Gemini, cleans it up, parses it as
    JSON, and merges it with the default schema so every expected key
    always exists (never crashes a template due to a missing field).
    """
    cleaned = _strip_markdown_fences(raw_text)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: try to pull just the {...} portion out and parse again
        cleaned = _extract_json_object(cleaned)
        data = json.loads(cleaned)

    if not isinstance(data, dict):
        raise ValueError("AI response was not a JSON object.")

    # Merge with defaults so missing keys never break a template
    result = dict(DEFAULT_SCHEMA)
    for key in DEFAULT_SCHEMA:
        if key in data and data[key] not in (None, ""):
            result[key] = data[key]

    # social_links should always be a dict with all sub-keys present
    social = result.get("social_links") or {}
    if not isinstance(social, dict):
        social = {}
    merged_social = dict(DEFAULT_SCHEMA["social_links"])
    merged_social.update({k: v for k, v in social.items() if v})
    result["social_links"] = merged_social

    # Make sure list fields are actually lists
    for key in ["skills", "education", "experience", "projects",
                "certifications", "achievements", "languages", "interests"]:
        if not isinstance(result[key], list):
            result[key] = []

    # ---- Flags used by templates to intelligently hide empty sections ----
    result["has_about"] = bool(result["about"].strip())
    result["has_phone"] = bool(result["phone"].strip())
    result["has_profile_image"] = bool(result["profile_image"].strip())
    result["has_skills"] = len(result["skills"]) > 0
    result["has_education"] = len(result["education"]) > 0
    result["has_experience"] = len(result["experience"]) > 0
    result["has_projects"] = len(result["projects"]) > 0
    result["has_certifications"] = len(result["certifications"]) > 0
    result["has_achievements"] = len(result["achievements"]) > 0
    result["has_languages"] = len(result["languages"]) > 0
    result["has_interests"] = len(result["interests"]) > 0
    result["has_social"] = any(v.strip() for v in merged_social.values())

    return result
