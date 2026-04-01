import re
from src.degreefinder import extract_degree_from_id


def extract_students_from_section(section: str) -> list[dict]:
    """
    Extracts structured student data from a company section.
    Name and ID are used internally but NOT included in final output.
    """

    # --------- NORMALIZE UNICODE ISSUES FIRST ---------
    section = section.replace("Cut-oﬀ", "Cut-off")
    section = section.replace("oﬀer", "offer")
    section = section.replace("ﬀ", "ff")
    section = section.replace("ﬁ", "fi")

    # --------- REMOVE COMPANY HEADER ---------
    header_patterns = [
        r"Eligibility:.*",
        r"CGPA Cut-off:.*",
        r"Roles:.*",
        r"Selects:.*",
        r"Selection Rounds:.*",
        r"CTC:.*"
    ]

    for pattern in header_patterns:
        section = re.sub(pattern, "", section)

    # Remove standalone page numbers
    section = re.sub(r"\n\d+\n", "\n", section)

    # --------- SPLIT STUDENTS ---------
    student_blocks = re.split(r"\n(?=Name:)", section)

    students = []

    for block in student_blocks:
        if "Name:" not in block:
            continue

        # --------- EXTRACT METADATA (INTERNAL USE) ---------
        id_match = re.search(r"ID:\s*(.*)", block)
        cgpa_match = re.search(r"CGPA:\s*(.*)", block)
        role_match = re.search(r"Role:\s*(.*)", block)
        mode_match = re.search(r"Mode of offer:\s*(.*)", block)

        student_id = id_match.group(1).strip() if id_match else None
        degree = extract_degree_from_id(student_id) if student_id else None

        # --------- BUILD FINAL OUTPUT STRUCTURE ---------
        student = {
            "degree": degree,
            "cgpa": float(cgpa_match.group(1)) if cgpa_match else None,
            "role": role_match.group(1).strip() if role_match else None,
            "mode_of_offer": mode_match.group(1).strip() if mode_match else None,
        }

        # --------- REMOVE METADATA FROM NARRATIVE ---------
        cleaned_block = block

        metadata_patterns = [
            r"Name:.*",
            r"ID:.*",
            r"CGPA:.*",
            r"Role:.*",
            r"Semester Placed:.*",
            r"Mode of offer:.*"
        ]

        for pattern in metadata_patterns:
            cleaned_block = re.sub(pattern, "", cleaned_block)

        cleaned_block = re.sub(r"\n{2,}", "\n", cleaned_block)

        student["interview_narrative"] = cleaned_block.strip()

        students.append(student)

    return students 