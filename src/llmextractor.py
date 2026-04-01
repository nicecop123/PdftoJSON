import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()
genai.configure(api_key=os.getenv("API_KEY"))

# Use stable Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")

SYSTEM_PROMPT = """
You are an expert placement analyst.

Your job is to analyze company placement experiences
and return structured JSON in EXACT format.

IMPORTANT RULES:
- Return ONLY valid JSON
- No markdown
- No explanations
- No commentary
- No extra text

Required JSON format:

{
  "interview_analysis": {
    "interview_flow_summary": "...",
    "technical_focus_areas": ["..."],
    "behavioral_focus": ["..."],
    "difficulty_level": "Easy/Medium/Hard"
  },
  "general_advice_summary": ["..."],
  "field_expectations": "..."
}
"""


def analyze_company(header_data: dict, students: list) -> dict:
    """
    Takes:
        header_data -> extracted deterministic header fields
        students -> cleaned student dicts (no name/id)

    Returns:
        Structured analysis JSON from Gemini
    """

    # Build student narrative text
    student_blocks = []

    for s in students:
        block = f"""
Degree: {s['degree']}
CGPA: {s['cgpa']}
Role: {s['role']}

Narrative:
{s['interview_narrative']}
"""
        student_blocks.append(block)

    combined_student_text = "\n\n".join(student_blocks)

    user_prompt = f"""
Company Header Information:
{json.dumps(header_data, indent=2)}

Student Experiences:
{combined_student_text}

Analyze the above data and generate structured placement intelligence.
"""

    # Call Gemini
    response = model.generate_content(
        [
            SYSTEM_PROMPT,
            user_prompt
        ],
        generation_config={
            "temperature": 0.2,
            "response_mime_type": "application/json"
        }
    )

    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        print("Gemini returned invalid JSON. Raw output:")
        print(response.text)
        raise