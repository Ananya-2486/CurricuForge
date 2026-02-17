import json
from typing import Any, Dict, List

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"
ALLOWED_LEVELS = {"Diploma", "BTech", "Masters", "Certification"}


class OllamaError(Exception):
    def __init__(self, message: str, kind: str = "unknown"):
        super().__init__(message)
        self.kind = kind


def _extract_json_object(text: str) -> Dict[str, Any]:
    if not text:
        return {}

    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    try:
        payload = json.loads(cleaned)
        if isinstance(payload, dict):
            return payload
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return {}

    try:
        payload = json.loads(cleaned[start : end + 1])
        return payload if isinstance(payload, dict) else {}
    except json.JSONDecodeError:
        return {}


def _normalize_list(items: Any, required_len: int, fallback_prefix: str) -> List[str]:
    normalized: List[str] = []

    if isinstance(items, list):
        for item in items:
            text = str(item).strip()
            if text:
                normalized.append(text)

    normalized = normalized[:required_len]
    while len(normalized) < required_len:
        normalized.append(f"{fallback_prefix} {len(normalized) + 1}")

    return normalized


def call_ollama(prompt: str, timeout_seconds: int = 360) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": 1800},
            },
            timeout=timeout_seconds,
        )
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.Timeout as exc:
        raise OllamaError("AI generation timed out. Using fallback curriculum.", kind="timeout") from exc
    except requests.RequestException as exc:
        raise OllamaError("⚠ AI service not running. Please start Ollama.", kind="service") from exc
    except ValueError as exc:
        raise OllamaError("Invalid response received from Ollama.", kind="response") from exc


def format_curriculum(raw_output: str, semesters: int, weekly_hours: int) -> Dict[str, Any]:
    parsed = _extract_json_object(raw_output)
    semester_inputs = parsed.get("semesters", []) if isinstance(parsed, dict) else []

    normalized_semesters: List[Dict[str, Any]] = []
    for index in range(semesters):
        source = semester_inputs[index] if index < len(semester_inputs) and isinstance(semester_inputs[index], dict) else {}
        course_name = str(source.get("course_name", "")).strip() or f"Core Course {index + 1}"
        topics = _normalize_list(source.get("topics", []), 5, "Topic")
        outcomes = _normalize_list(source.get("learning_outcomes", []), 4, "Outcome")

        normalized_semesters.append(
            {
                "semester": index + 1,
                "course_name": course_name,
                "credits": 4,
                "weekly_hours": weekly_hours,
                "topics": topics,
                "learning_outcomes": outcomes,
            }
        )

    capstone_input = parsed.get("capstone", {}) if isinstance(parsed, dict) else {}
    capstone = {
        "title": str(capstone_input.get("title", "")).strip() or "Industry-Ready Capstone Project",
        "description": str(capstone_input.get("description", "")).strip()
        or "Build a deployable solution that integrates concepts from all semesters.",
        "deliverables": _normalize_list(capstone_input.get("deliverables", []), 3, "Deliverable"),
    }

    return {"semesters": normalized_semesters, "capstone": capstone}


def generate_curriculum(skill: str, level: str, semesters: int, weekly_hours: int, industry: str) -> Dict[str, Any]:
    if level not in ALLOWED_LEVELS:
        raise ValueError("Invalid education level.")

    prompt = f"""
You are an expert curriculum designer. Return ONLY valid JSON.

Hard constraints:
1) Create EXACTLY {semesters} semesters.
2) Each semester object MUST include:
   - course_name (string)
   - credits (number, always 4)
   - weekly_hours (number, always {weekly_hours})
   - topics (array of EXACTLY 5 non-empty strings)
   - learning_outcomes (array of EXACTLY 4 non-empty strings)
3) Add ONE capstone object with title, description, deliverables (3 items).
4) No markdown, no extra keys, no prose, no code fences.

Input context:
- Domain: {skill}
- Education Level: {level}
- Semesters: {semesters}
- Weekly Hours: {weekly_hours}
- Industry Focus: {industry}

Expected JSON schema:
{{
  "semesters": [
    {{
      "course_name": "...",
      "credits": 4,
      "weekly_hours": {weekly_hours},
      "topics": ["...", "...", "...", "...", "..."],
      "learning_outcomes": ["...", "...", "...", "..."]
    }}
  ],
  "capstone": {{
    "title": "...",
    "description": "...",
    "deliverables": ["...", "...", "..."]
  }}
}}
""".strip()

    raw_output = call_ollama(prompt)
    structured = format_curriculum(raw_output, semesters, weekly_hours)
    return {"raw": raw_output, "structured": structured}


def build_fallback_curriculum(skill: str, level: str, semesters: int, weekly_hours: int, industry: str) -> Dict[str, Any]:
    semesters_data: List[Dict[str, Any]] = []
    for index in range(semesters):
        topics = [
            f"Core concepts in {skill}",
            f"Tools and workflows for {industry}",
            "Applied problem solving",
            "Ethics, safety, and compliance",
            "Project-based implementation",
        ]
        outcomes = [
            "Apply foundational theories to real scenarios",
            "Design solutions aligned to industry needs",
            "Collaborate using professional workflows",
            "Deliver well-documented project outcomes",
        ]
        semesters_data.append(
            {
                "semester": index + 1,
                "course_name": f"{skill} Studio {index + 1}",
                "credits": 4,
                "weekly_hours": weekly_hours,
                "topics": topics,
                "learning_outcomes": outcomes,
            }
        )

    capstone = {
        "title": f"{industry} Capstone: {skill} Deployment",
        "description": "Build and present an end-to-end solution aligned with industry stakeholders.",
        "deliverables": ["Project proposal", "Working prototype", "Final report and demo"],
    }

    return {"semesters": semesters_data, "capstone": capstone}
