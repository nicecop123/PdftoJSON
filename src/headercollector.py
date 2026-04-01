import re

def clean_cgpa(value: str):
    if not value:
        return None

    value = value.strip().lower()

    if value in ["none", "no cgpa cutoff", "na", "n/a", ""]:
        return None

    try:
        return float(value)
    except:
        return None

def extract_header_fields(section: str) -> dict:
    """
    Extract structured header information from a company section.
    """

    # Normalize weird unicode
    section = section.replace("Cut-oﬀ", "Cut-off")

    data = {}

    # Company name = first non-empty line
    lines = [line.strip() for line in section.split("\n") if line.strip()]
    if lines:
        data["company"] = lines[0]
    else:
        data["company"] = None

    # Extract fields using regex
    patterns = {
        "eligibility": r"Eligibility:\s*(.*)",
        "cgpa_cutoff": r"CGPA Cut-off:\s*(.*)",
        "roles": r"Roles:\s*(.*)",
        "selects": r"Selects:\s*(.*)",
        "selection_rounds": r"Selection Rounds:\s*(.*)",
        "ctc": r"CTC:\s*(.*)"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, section)
        value = match.group(1).strip() if match else None
        if key == "cgpa_cutoff":
            value = clean_cgpa(value)
        data[key] = value

    return data
