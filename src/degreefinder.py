import re


DEGREE_MAP = {
    "A1": "Chemical",
    "A2": "Civil",
    "A3": "EEE",
    "A4": "Mechanical",
    "A5": "B Pharma",
    "A7": "CS",
    "A8": "ENI",
    "A9": "Biotech",
    "AA": "ECE",
    "AB": "Manufacturing",
    "AD": "MnC",
    "AJ": "EnC",
    "B1": "MSc Bio",
    "B2": "MSc Chem",
    "B3": "MSc Eco",
    "B4": "MSc Math",
    "B5": "MSc Physics"
}


def extract_degree_from_id(student_id: str) -> str:
    """
    Determines degree from BITS student ID.
    """

    # Remove whitespace
    student_id = student_id.strip()

    # Extract codes after year (first 4 digits)
    match = re.match(r"\d{4}([A-Z0-9]{2,4})", student_id)

    if not match:
        return "Unknown"

    code_block = match.group(1)

    # Higher degree case (starts with H)
    if code_block.startswith("H"):
        return "Higher Degree"

    degrees = []

    # Check for dual degree (B? + A?)
    # Example: B2A7
    if len(code_block) >= 4:
        first_code = code_block[:2]
        second_code = code_block[2:4]

        if first_code in DEGREE_MAP:
            degrees.append(DEGREE_MAP[first_code])

        if second_code in DEGREE_MAP:
            degrees.append(DEGREE_MAP[second_code])

    else:
        # Single degree
        if code_block[:2] in DEGREE_MAP:
            degrees.append(DEGREE_MAP[code_block[:2]])

    if not degrees:
        return "Unknown"

    return " + ".join(degrees)