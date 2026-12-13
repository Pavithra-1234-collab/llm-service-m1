
from pathlib import Path
import pymupdf
import pdfplumber
import json

PDF_PATH = Path("documents/raw/CMFRI Annual Report_2023.pdf")
PAGE_NUMBER = 22

output_dir = Path("documents/parsed")
output_dir.mkdir(parents=True, exist_ok=True)

results = {}

# PyMuPDF extraction
doc = pymupdf.open(PDF_PATH)
page = doc[PAGE_NUMBER - 1]
tables = page.find_tables()

results["pymupdf"] = [
    table.extract() for table in tables.tables
]

doc.close()

# pdfplumber extraction
with pdfplumber.open(PDF_PATH) as pdf:
    page = pdf.pages[PAGE_NUMBER - 1]
    results["pdfplumber"] = page.extract_tables()

# Save comparison
output_file = output_dir / "table_comparison.json"

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=4, ensure_ascii=False)

print("TABLE EXTRACTION COMPARISON")
print("=" * 50)

for tool, extracted_tables in results.items():
    print(f"\n{tool.upper()}")
    print(f"Tables detected: {len(extracted_tables)}")

    for i, table in enumerate(extracted_tables, start=1):
        print(f"\nTable {i}:")
        for row in table[:5]:
            print(row)

print("\nSaved to:", output_file)
