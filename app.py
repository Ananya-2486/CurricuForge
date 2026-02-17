import os
import re

import requests
from flask import Flask, jsonify, render_template, request, send_from_directory

from ai_engine import OLLAMA_URL, OllamaError, build_fallback_curriculum, generate_curriculum
from pdf_generator import generate_pdf

app = Flask(__name__)
ALLOWED_LEVELS = {"Diploma", "BTech", "Masters", "Certification"}


def _parse_weekly_hours(hours_value):
    text = str(hours_value or "").strip()
    text = text.replace("–", "-").replace("—", "-")
    if not text:
        raise ValueError("Weekly hours is required.")

    range_match = re.fullmatch(r"(\d+)\s*-\s*(\d+)", text)
    if range_match:
        low = int(range_match.group(1))
        high = int(range_match.group(2))
        if low <= 0 or high <= 0 or high < low:
            raise ValueError("Weekly hours range is invalid.")
        return (low + high) // 2

    single_match = re.fullmatch(r"\d+", text)
    if single_match:
        hours = int(text)
        if hours <= 0:
            raise ValueError("Weekly hours must be greater than 0.")
        return hours

    raise ValueError("Weekly hours must be a number or range like 20-25.")


def _validate_payload(payload):
    skill = str(payload.get("skill", "")).strip()
    level = str(payload.get("level", "")).strip()
    semesters_raw = str(payload.get("semesters", "")).strip()
    hours_raw = payload.get("hours", "")
    industry = str(payload.get("industry", "")).strip()

    if not skill:
        raise ValueError("Skill/domain is required.")
    if level not in ALLOWED_LEVELS:
        raise ValueError("Education level must be Diploma, BTech, Masters, or Certification.")
    if not re.fullmatch(r"\d+", semesters_raw):
        raise ValueError("Semesters must be a valid integer.")

    semesters = int(semesters_raw)
    if semesters <= 0 or semesters > 12:
        raise ValueError("Semesters must be between 1 and 12.")

    weekly_hours = _parse_weekly_hours(hours_raw)

    if not industry:
        raise ValueError("Industry focus is required.")

    return {
        "skill": skill,
        "level": level,
        "semesters": semesters,
        "weekly_hours": weekly_hours,
        "industry": industry,
    }

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/generator")
def generator():
    return render_template("generator.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/health", methods=["GET"])
def health():
    status = {"app": "ok", "ollama": "down"}
    try:
        response = requests.get(OLLAMA_URL.replace("/api/generate", "/api/tags"), timeout=5)
        if response.ok:
            status["ollama"] = "ok"
    except requests.RequestException:
        pass

    code = 200 if status["ollama"] == "ok" else 503
    return jsonify(status), code


@app.route("/generate", methods=["POST"])
def generate():
    payload = request.get_json(silent=True) or {}

    try:
        validated = _validate_payload(payload)
        result = generate_curriculum(
            validated["skill"],
            validated["level"],
            validated["semesters"],
            validated["weekly_hours"],
            validated["industry"],
        )
        structured = result.get("structured")
        semesters_data = structured.get("semesters", []) if isinstance(structured, dict) else []
        if not semesters_data:
            return jsonify({"success": False, "error": "Curriculum generation returned no semesters."}), 502

        pdf_filename = generate_pdf(structured, validated)
        return jsonify(
            {
                "success": True,
                "structured": structured,
                "pdf": pdf_filename,
                "message": "Curriculum generated successfully.",
            }
        )
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400
    except OllamaError as exc:
        if exc.kind == "timeout":
            fallback = build_fallback_curriculum(
                validated["skill"],
                validated["level"],
                validated["semesters"],
                validated["weekly_hours"],
                validated["industry"],
            )
            pdf_filename = generate_pdf(fallback, validated)
            return jsonify(
                {
                    "success": True,
                    "structured": fallback,
                    "pdf": pdf_filename,
                    "warning": "AI timeout. Showing a generated fallback curriculum.",
                }
            )

        return jsonify({"success": False, "error": str(exc)}), 503
    except Exception:
        return jsonify({"success": False, "error": "Unexpected server error occurred."}), 500


@app.route("/download/<filename>")
def download(filename):
    safe_dir = os.path.join(app.root_path, "static", "generated")
    return send_from_directory(safe_dir, filename, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
