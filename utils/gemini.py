import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

client = genai.Client(
    api_key=API_KEY,
    http_options={
        "api_version": "v1"
    }
)


def extract_resume_json(resume_text):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty.")

    prompt = f"""
You are an expert resume parser and portfolio content generator.

Analyze the resume below and convert it into valid JSON.

IMPORTANT:
- Return ONLY valid JSON.
- Do not use Markdown.
- Do not use ```json.
- Do not add explanations.
- Do not invent information.
- If information is missing, use an empty string or empty array.

Use EXACTLY this structure:

{{
    "name": "",
    "title": "",
    "email": "",
    "phone": "",
    "location": "",
    "summary": "",
    "profile_image": "",
    "skills": [],
    "education": [],
    "experience": [],
    "projects": [],
    "certifications": [],
    "achievements": [],
    "social_links": {{
        "github": "",
        "linkedin": "",
        "twitter": "",
        "website": ""
    }}
}}

RESUME:

{resume_text}
"""

    interaction = client.interactions.create(
        model="gemini-3.6-flash",
        input=prompt
    )

    text = interaction.output_text

    if not text:
        raise ValueError("Gemini returned an empty response.")

    text = text.strip()

    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]

    if text.endswith("```"):
        text = text[:-3]

    text = text.strip()

    try:
        json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Gemini returned invalid JSON: {str(e)}"
        )

    return text