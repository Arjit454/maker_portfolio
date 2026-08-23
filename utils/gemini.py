import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing from .env")

print("Gemini key loaded:", API_KEY[:8] + "..." if len(API_KEY) > 8 else "INVALID")

client = genai.Client(api_key=API_KEY)


def extract_resume_json(resume_text):

    prompt = f"""
Convert the following resume into valid JSON.

Return ONLY JSON. No markdown. No explanation.

Use this structure:

{{
    "name": "",
    "title": "",
    "email": "",
    "phone": "",
    "location": "",
    "summary": "",
    "skills": [],
    "education": [],
    "experience": [],
    "projects": [],
    "certifications": [],
    "achievements": [],
    "social_links": {{
        "github": "",
        "linkedin": "",
        "portfolio": "",
        "twitter": ""
    }}
}}

Resume:

{resume_text}
"""

    response = client.models.generate_content(
        model="gemini-3.7-flash",
        contents=prompt
    )

    return response.text