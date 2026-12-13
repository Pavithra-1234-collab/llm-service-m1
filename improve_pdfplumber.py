
from pathlib import Path
import json
import pdfplumber

PDF_PATH = Path("documents/raw/CMFRI Annual Report_2023.pdf")
OUTPUT_PATH = Path("documents/parsed/pdfplumber_improved_comparison.json")

results = {}

with pdfplumber.open(PDF_PATH) as pdf:
    page = pdf.pages[21]  # Page 22

    strategies = {
        "default": {},
        "lines": {
            "vertical_strategy": "lines",
            "horizontal_strategy": "lines"
        },
        "text": {
            "vertical_strategy": "text",
            "horizontal_strategy": "text"
        }
    }

    for name, settings in strategies.items():
        print(f"\nTESTING: {name.upper()}")
        print("=" * 50)

        tables = page.extract_tables(table_settings=settings)

        print("Tables detected:", len(tables))

        results[name] = {
            "tables_detected": len(tables),
            "tables": tables
        }

        for index, table in enumerate(tables, start=1):
            print(f"\nTable {index}:")
            for row in table[:12]:
                print(row)

OUTPUT_PATH.write_text(
    json.dumps(results, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print(f"\nResults saved to: {OUTPUT_PATH}")
