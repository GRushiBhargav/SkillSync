import pdfplumber
from docx import Document
from pathlib import Path
import re


def extract_text(filepath: str) -> str:
    extention = Path(filepath).suffix.lower()

    if extention == ".pdf":
        return extract_text_from_pdf(filepath)
    elif extention == ".docx":
        return extract_text_from_docx(filepath)
    else:
        raise ValueError("Unsupported file format. Only PDF and DOCX are allowed.")


def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:  # some pages may return None
                text += page_text + "\n"
    return clean_text(text)


def extract_text_from_docx(filepath: str) -> str:
    doc = Document(filepath)
    text = "\n".join([para.text for para in doc.paragraphs])
    return clean_text(text)


def clean_text(text: str) -> str:
    # Fix common PDF ligature issues
    ligatures = {
        "ﬁ": "fi",
        "ﬂ": "fl",
        "ﬀ": "ff",
        "ﬃ": "ffi",
        "ﬄ": "ffl",
    }
    for ligature, replacement in ligatures.items():
        text = text.replace(ligature, replacement)

    # Strip each line
    lines = text.splitlines()
    lines = [line.strip() for line in lines]

    # Collapse multiple blank lines into one
    cleaned_lines = []
    prev_empty = False
    for line in lines:
        if line == "":
            if not prev_empty:
                cleaned_lines.append("")
            prev_empty = True
        else:
            cleaned_lines.append(line)
            prev_empty = False

    # Remove excessive spaces within lines
    text = "\n".join(cleaned_lines)
    text = re.sub(r" {2,}", " ", text)

    return text.strip()
