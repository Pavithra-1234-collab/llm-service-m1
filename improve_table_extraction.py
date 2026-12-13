
from pathlib import Path
import json
import pymupdf

PDF_PATH = Path("documents/raw/CMFRI Annual Report_2023.pdf")
OUTPUT_PATH = Path("documents/parsed/pymupdf_improved_comparison.json")

doc = pymupdf.open(PDF_PATH)
page = doc[21]  # Page 22

results = {}

# Try two different table detection strategies
strategies = ["lines", "text"]

for strategy in strategies:
    print(f"\nTESTING STRATEGY: {strategy.upper()}")
    print("=" * 50)

    try:
        finder = page.find_tables(strategy=strategy)
        extracted_tables = []

        print("Tables detected:", len(finder.tables))

        for index, table in enumerate(finder.tables, start=1):
            data = table.extract()
            extracted_tables.append(data)

            print(f"\nTable {index}:")
            for row in data[:12]:
                print(row)

        results[strategy] = {
            "tables_detected": len(finder.tables),
            "tables": extracted_tables
        }

    except Exception as error:
        print("Extraction error:", error)
        results[strategy] = {"error": str(error)}

OUTPUT_PATH.write_text(
    json.dumps(results, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

doc.close()

print(f"\nResults saved to: {OUTPUT_PATH}")
