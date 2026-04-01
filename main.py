import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

from src.pdfloader import load_pdf
from src.textsplitter import split_into_company_sections
from src.headercollector import extract_header_fields
from src.llmtextsender import extract_students_from_section


# =========================
# CONFIG
# =========================

load_dotenv()
genai.configure(api_key=os.getenv("API_KEY"))

MODEL_NAME = "gemini-2.5-flash" 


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

model = genai.GenerativeModel(MODEL_NAME)


# =========================
# LLM CALL
# =========================

def analyze_company(header_data, students):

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
"""

    response = model.generate_content(
        [SYSTEM_PROMPT, user_prompt],
        generation_config={
            "temperature": 0.2,
            "response_mime_type": "application/json"
        }
    )

    usage = response.usage_metadata

    
    raw_text = response.text.strip()
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()

    return json.loads(cleaned), usage


# =========================
# MAIN PROCESSES
# =========================
def normalize_roles(role_string):
    if not role_string:
        return []

    roles = role_string.replace("/", ",").split(",")

    cleaned_roles = []

    for role in roles:
        role_clean = role.strip().lower()

        if not role_clean:
            continue

        if any(x in role_clean for x in [
            "software", "sde", "swe", "developer", "backend", "frontend", "full stack"
        ]):
            cleaned_roles.append("Software Engineer")

        elif any(x in role_clean for x in [
            "data", "ml", "machine learning", "ai"
        ]):
            cleaned_roles.append("Data / ML Role")

        elif "analyst" in role_clean:
            cleaned_roles.append("Analyst")

        elif any(x in role_clean for x in [
            "embedded", "electronics", "core", "hardware"
        ]):
            cleaned_roles.append("Core Engineering")

        elif any(x in role_clean for x in [
            "graduate engineering trainee", "get"
        ]):
            cleaned_roles.append("Graduate Engineering Trainee")

        else:
            # fallback (rare roles)
            cleaned_roles.append(role.title())

    return list(set(cleaned_roles))


def convert_to_role_based(data):

    role_dict = {}

    for company in data:

        roles = normalize_roles(company.get("roles_offered"))

        for role in roles:

            if role not in role_dict:
                role_dict[role] = []

            role_entry = {
                "company": company["company"],
                "cgpa_cutoff": company["cgpa_cutoff"],
                "interview_analysis": company["interview_analysis"],
                "general_advice_summary": company["general_advice_summary"],
                "field_expectations": company["field_expectations"]
            }

            role_dict[role].append(role_entry)

    return role_dict



def process_full_pdf(pdf_path):

    print("\nLoading PDF...")
    text = load_pdf(pdf_path)

    print("Splitting companies...")
    sections = split_into_company_sections(text)

    print(f"Total companies detected: {len(sections)}")

    final_output = []
    total_input_tokens = 0
    total_output_tokens = 0

    for i, section in enumerate(sections):

        print(f"\nProcessing company {i+1}/{len(sections)}")

        header = extract_header_fields(section)
        students = extract_students_from_section(section)

        #removing higher degrees
        students = [s for s in students if s["degree"] != "Higher Degree"]

        if not header or len(students) == 0:
            print("Skipped (no valid BE students)")
            continue

        if not header or not students:
            print("Skipped (missing data)")
            continue

        

        try:
            llm_output, usage = analyze_company(header, students)

            total_input_tokens += usage.prompt_token_count
            total_output_tokens += usage.candidates_token_count

            company_object = {
                "company": header["company"],
                "eligibility": header["eligibility"],
                "cgpa_cutoff": header["cgpa_cutoff"],
                "roles_offered": header["roles"],
                "selection_rounds_declared": header["selection_rounds"],
                "ctc": header["ctc"],
                **llm_output
            }

            final_output.append(company_object)

        except Exception as e:
            print(f"Error processing {header.get('company')}: {e}")
            continue

    print("\n=== TOKEN SUMMARY ===")
    print("Total Input Tokens:", total_input_tokens)
    print("Total Output Tokens:", total_output_tokens)

    return final_output


# =========================
# SAVE JSON
# =========================

def save_json(data, input_pdf_path):

    os.makedirs("data/outputjson", exist_ok=True)

    filename = os.path.basename(input_pdf_path).replace(".pdf", ".json")
    output_path = os.path.join("data/outputjson", filename)

    with open(output_path, "w") as f:
        json.dump(data, f, indent=2)

    print(f"\nSaved to {output_path}")


# =========================
# ENTRY POINT
# =========================

if __name__ == "__main__":

    pdf_path = "data/rawpdfs/2024-25 Sem 1.pdf"

    final_data = process_full_pdf(pdf_path)

    role_data = convert_to_role_based(final_data)

    #Save role-based JSON
    with open("data/outputjson/role_based.json", "w") as f:
        json.dump(role_data, f, indent=2)

    print("\nSaved role-based JSON!")