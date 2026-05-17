from google import genai
import json, os
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

RESUME_EXTRACTION_PROMPT = """
You are a resume parser. Extract information from the resume text below and return ONLY a valid JSON object.
Do not include any explanation, markdown, or code blocks. Return raw JSON only.

{{
    "name": "full name of candidate",
    "email": "email address",
    "phone": "phone number",
    "location": "city, country",
    "skills": ["explicitly mentioned technical skills"],
    "inferred_skills": ["skills inferred from experience but not explicitly stated"],
    "experience": [
        {{
            "company": "company name",
            "role": "job title",
            "start_date": "start date",
            "end_date": "end date or Present",
            "bullets": ["responsibilities and achievements"]
        }}
    ],
    "projects": [
        {{
            "name": "project name",
            "tech_stack": ["technologies used"],
            "start_date": "start date",
            "end_date": "end date",
            "bullets": ["what was built or achieved"]
        }}
    ],
    "education": {{
        "degree": "degree name",
        "institution": "institution name",
        "grade": "CGPA or percentage",
        "start_year": "start year",
        "end_year": "end year"
    }},
    "awards": ["awards or achievements"]
}}

If a field is not found use null for single values or [] for arrays.

Resume Text:
{resume_text}
"""

JD_EXTRACTION_PROMPT = """
You are a job description parser. Extract information from the job description below and return ONLY a valid JSON object.
Do not include any explanation, markdown, or code blocks. Return raw JSON only.

{{
    "job_title": "title of the role",
    "company": "company name if mentioned",
    "required_skills": ["must-have technical skills explicitly stated"],
    "preferred_skills": ["nice-to-have skills mentioned"],
    "responsibilities": ["list of job responsibilities"],
    "required_experience_years": "number of years required or null",
    "required_education": "degree or qualification required or null",
    "domain": "industry or domain e.g. fintech, healthcare, e-commerce"
}}

If a field is not found use null for single values or [] for arrays.

Job Description Text:
{jd_text}
"""


def _parse_response(response_text: str) -> dict:
    text = response_text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


def extract_resume_data(raw_text: str) -> dict:
    prompt = RESUME_EXTRACTION_PROMPT.format(resume_text=raw_text)
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,
    )
    return _parse_response(response.text)


def extract_jd_data(jd_text: str) -> dict:
    prompt = JD_EXTRACTION_PROMPT.format(jd_text=jd_text)
    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt,    
    )
    return _parse_response(response.text)
