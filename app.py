"""
AI-Assisted Resume Portfolio Generator
----------------------------------------
A Flask app that:
1. Takes resume text (typed or uploaded as .txt)
2. Sends it to the Gemini API
3. Converts the resume into structured JSON
4. Uses that JSON to fill one of 6 portfolio HTML templates
5. Lets the user preview, download, and switch templates
"""

import os
from flask import Flask, request, jsonify, render_template, send_file, session
from dotenv import load_dotenv

from utils.gemini import extract_resume_json
from utils.parser import validate_and_clean
from utils.generator import render_portfolio, TEMPLATES


# ---------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ---------------------------------------------------------
load_dotenv()

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "dev-secret-key-change-me"
)

GENERATED_DIR = os.path.join(
    os.path.dirname(__file__),
    "generated"
)

os.makedirs(GENERATED_DIR, exist_ok=True)

GENERATED_FILE = os.path.join(
    GENERATED_DIR,
    "portfolio.html"
)


# ---------------------------------------------------------
# CACHE
# ---------------------------------------------------------
# Stores extracted resume JSON temporarily for each session.
CACHE = {}


def _get_cached_data():
    sid = session.get("sid")

    if sid and sid in CACHE:
        return CACHE[sid]

    return None


def _set_cached_data(data):
    import uuid

    sid = session.get("sid")

    if not sid:
        sid = str(uuid.uuid4())
        session["sid"] = sid

    CACHE[sid] = data


# ---------------------------------------------------------
# HOME PAGE
# ---------------------------------------------------------
@app.route("/")
def home():
    return render_template(
        "index.html",
        templates=TEMPLATES
    )


# ---------------------------------------------------------
# API: GET TEMPLATES
# ---------------------------------------------------------
@app.route("/api/templates")
def api_templates():

    return jsonify({
        "success": True,
        "templates": TEMPLATES
    })


# ---------------------------------------------------------
# API: UPLOAD RESUME
# ---------------------------------------------------------
@app.route("/api/upload", methods=["POST"])
def api_upload():

    if "file" not in request.files:

        return jsonify({
            "success": False,
            "error": "No file was sent."
        }), 400

    file = request.files["file"]

    if file.filename == "":

        return jsonify({
            "success": False,
            "error": "No file selected."
        }), 400

    if not file.filename.lower().endswith(".txt"):

        return jsonify({
            "success": False,
            "error": "Only .txt files are supported."
        }), 400

    try:

        raw = file.read()

        text = raw.decode(
            "utf-8",
            errors="ignore"
        ).strip()

    except Exception:

        return jsonify({
            "success": False,
            "error": "Could not read the file. Please upload a plain text file."
        }), 400

    if not text:

        return jsonify({
            "success": False,
            "error": "The uploaded file is empty."
        }), 400

    return jsonify({
        "success": True,
        "filename": file.filename,
        "text": text
    })


# ---------------------------------------------------------
# API: GENERATE PORTFOLIO
# ---------------------------------------------------------
@app.route("/api/generate", methods=["POST"])
def api_generate():

    body = request.get_json(silent=True) or {}

    resume_text = (
        body.get("resume_text") or ""
    ).strip()

    template_id = (
        body.get("template") or "template1"
    )

    use_cache = body.get(
        "use_cache",
        False
    )


    # -----------------------------------------------------
    # CHECK TEMPLATE
    # -----------------------------------------------------
    valid_template_ids = [
        template["id"]
        for template in TEMPLATES
    ]

    if template_id not in valid_template_ids:

        return jsonify({
            "success": False,
            "error": "Invalid template selected."
        }), 400


    # -----------------------------------------------------
    # CHECK CACHE
    # -----------------------------------------------------
    cached = _get_cached_data()

    if (
        use_cache
        and cached
        and cached.get("resume_text") == resume_text
    ):

        portfolio_data = cached["data"]

    else:

        # -------------------------------------------------
        # CHECK RESUME
        # -------------------------------------------------
        if not resume_text:

            return jsonify({
                "success": False,
                "error": "Resume text is empty. Please paste or upload your resume."
            }), 400


        # -------------------------------------------------
        # CHECK API KEY
        # -------------------------------------------------
        if not os.environ.get("GEMINI_API_KEY"):

            return jsonify({
                "success": False,
                "error": "GEMINI_API_KEY is missing. Please add it to your .env file."
            }), 500


        # -------------------------------------------------
        # CALL GEMINI
        # -------------------------------------------------
        try:

            raw_json_text = extract_resume_json(
                resume_text
            )

        except Exception as e:

            print("\n========== GEMINI ERROR ==========")
            print(str(e))
            print("==================================\n")

            return jsonify({
                "success": False,
                "error": f"Gemini API request failed: {str(e)}"
            }), 502


        # -------------------------------------------------
        # VALIDATE GEMINI JSON
        # -------------------------------------------------
        try:

            portfolio_data = validate_and_clean(
                raw_json_text
            )

        except Exception as e:

            print("\n========== JSON ERROR ==========")
            print(str(e))
            print("================================\n")

            return jsonify({
                "success": False,
                "error": f"Gemini returned an invalid response: {str(e)}"
            }), 502


        # -------------------------------------------------
        # SAVE TO CACHE
        # -------------------------------------------------
        _set_cached_data({
            "resume_text": resume_text,
            "data": portfolio_data
        })


    # -----------------------------------------------------
    # GENERATE HTML
    # -----------------------------------------------------
    try:

        html = render_portfolio(
            portfolio_data,
            template_id
        )

    except Exception as e:

        print("\n========== TEMPLATE ERROR ==========")
        print(str(e))
        print("====================================\n")

        return jsonify({
            "success": False,
            "error": f"Could not build the portfolio page: {str(e)}"
        }), 500


    # -----------------------------------------------------
    # SAVE HTML
    # -----------------------------------------------------
    try:

        with open(
            GENERATED_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(html)

    except Exception as e:

        return jsonify({
            "success": False,
            "error": f"Could not save portfolio: {str(e)}"
        }), 500


    # -----------------------------------------------------
    # SUCCESS
    # -----------------------------------------------------
    return jsonify({

        "success": True,

        "message": "Portfolio generated successfully.",

        "portfolio_url": "/api/preview",

        "download_url": "/api/download",

        "data": portfolio_data
    })


# ---------------------------------------------------------
# API: SWITCH TEMPLATE
# ---------------------------------------------------------
@app.route("/api/switch-template", methods=["POST"])
def api_switch_template():

    body = request.get_json(
        silent=True
    ) or {}

    template_id = body.get(
        "template"
    )

    valid_template_ids = [
        template["id"]
        for template in TEMPLATES
    ]

    if template_id not in valid_template_ids:

        return jsonify({
            "success": False,
            "error": "Invalid template selected."
        }), 400


    cached = _get_cached_data()

    if not cached:

        return jsonify({
            "success": False,
            "error": "No portfolio data found. Please generate a portfolio first."
        }), 400


    try:

        html = render_portfolio(
            cached["data"],
            template_id
        )

        with open(
            GENERATED_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(html)

    except Exception as e:

        return jsonify({
            "success": False,
            "error": f"Could not switch template: {str(e)}"
        }), 500


    return jsonify({

        "success": True,

        "message": "Template switched successfully.",

        "portfolio_url": "/api/preview",

        "download_url": "/api/download"
    })


# ---------------------------------------------------------
# API: PREVIEW
# ---------------------------------------------------------
@app.route("/api/preview")
def api_preview():

    if not os.path.exists(
        GENERATED_FILE
    ):

        return """
        <h2 style="
            font-family:sans-serif;
            text-align:center;
            margin-top:40px;
        ">
            No portfolio generated yet.
        </h2>
        """, 404

    return send_file(
        GENERATED_FILE
    )


# ---------------------------------------------------------
# API: DOWNLOAD
# ---------------------------------------------------------
@app.route("/api/download")
def api_download():

    if not os.path.exists(
        GENERATED_FILE
    ):

        return jsonify({
            "success": False,
            "error": "No portfolio has been generated yet."
        }), 404


    return send_file(

        GENERATED_FILE,

        as_attachment=True,

        download_name="portfolio.html",

        mimetype="text/html"
    )


# ---------------------------------------------------------
# RUN APP
# ---------------------------------------------------------
if __name__ == "__main__":

    print("\n======================================")
    print(" AI Portfolio Generator")
    print("======================================")

    print(
        "Gemini API Key:",
        "Loaded" if os.environ.get("GEMINI_API_KEY")
        else "NOT FOUND"
    )

    print(
        "Server: http://127.0.0.1:5000"
    )

    print("======================================\n")

    app.run(
        debug=True,
        port=5000
    )