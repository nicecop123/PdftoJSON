import re

def split_into_company_sections(text: str) -> list[str]:


    # Handle weird unicode hyphen/ligature variations
    text = text.replace("Cut-oﬀ", "Cut-off")
    text = text.replace("Cut – off", "Cut-off")
    text = text.replace("Cut–off", "Cut-off")

    # Regex split:
    # Look for lines where a company header is followed somewhere by CGPA Cut-off
    pattern = r"\n(?=[A-Z][A-Za-z0-9 &().,-]+\n.*?CGPA Cut-off:)"

    sections = re.split(pattern, text, flags=re.DOTALL)

    # Clean empty sections
    sections = [section.strip() for section in sections if "CGPA Cut-off:" in section]

    return sections