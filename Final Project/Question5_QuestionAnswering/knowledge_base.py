from pathlib import Path
import pandas as pd
from docx import Document
import json
import re

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent

EXCEL_FILE = ROOT_DIR / "Enrollment info.xlsx"
SYLLABUS_FILE = ROOT_DIR / "Midterm_Project" / "Syllabus.docx"


# Extract course and faculty information
def extract_excel():
    records = []

    workbook = pd.ExcelFile(EXCEL_FILE)

    for sheet in workbook.sheet_names:
        data = pd.read_excel(EXCEL_FILE, sheet_name=sheet)
        data = data.dropna(how="all")

        for index, row in data.iterrows():
            fields = {
                str(column).strip(): str(value).strip()
                for column, value in row.items()
                if pd.notna(value)
            }

            if fields:
                text = "; ".join(
                    f"{key}: {value}"
                    for key, value in fields.items()
                )

                records.append({
                    "source": EXCEL_FILE.name,
                    "section": sheet,
                    "fields": fields,
                    "text": f"{sheet}: {text}"
                })

    return records


# Extract syllabus paragraphs and tables
def extract_syllabus():
    records = []
    document = Document(SYLLABUS_FILE)

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            records.append({
                "source": SYLLABUS_FILE.name,
                "section": "Syllabus",
                "text": text
            })

    for index, table in enumerate(document.tables):
        for row in table.rows:
            cells = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]

            if cells:
                records.append({
                    "source": SYLLABUS_FILE.name,
                    "section": f"Table {index + 1}",
                    "text": " | ".join(cells)
                })

    return records


# Extract potential syllabus rules and policies
def extract_rules(records):
    rules = []

    pattern = (
        r"\b(if|must|required|shall|should|may not|"
        r"not allowed|prohibited|late|deadline|"
        r"attendance|academic integrity|plagiarism|"
        r"penalty|grading|submission|responsible)\b"
    )

    for record in records:
        if record["source"] != SYLLABUS_FILE.name:
            continue

        if re.search(pattern, record["text"], re.IGNORECASE):
            rules.append({
                "source": record["source"],
                "section": record["section"],
                "text": record["text"]
            })

    return rules


# Save extracted information
def save_json(filename, data):
    with open(
        BASE_DIR / filename, "w", encoding="utf-8"
    ) as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# Build knowledge base
def build_knowledge_base():
    excel_records = extract_excel()
    syllabus_records = extract_syllabus()

    knowledge = excel_records + syllabus_records

    facts = [
        record for record in excel_records
        if record["section"] in {"Sheet1", "Faculty_Info"}
    ]

    rules = extract_rules(syllabus_records)

    save_json("knowledge_base.json", knowledge)
    save_json("learned_facts.json", facts)
    save_json("learned_rules.json", rules)

    print("Knowledge base created successfully.")
    print(f"Excel records: {len(excel_records)}")
    print(f"Syllabus records: {len(syllabus_records)}")
    print(f"Total records: {len(knowledge)}")
    print(f"Extracted facts: {len(facts)}")
    print(f"Extracted policy candidates: {len(rules)}")

    return knowledge


if __name__ == "__main__":
    build_knowledge_base()
