
import json

with open("documents/parsed/parsed_document.json", "r", encoding="utf-8") as file:
    data = json.load(file)

for page in data["pages"]:
    if page["table_count"] > 0:
        print(f"\n{'=' * 50}")
        print(f"PAGE NUMBER: {page['page_number']}")
        print(f"TABLE COUNT: {page['table_count']}")

        for table in page["tables"]:
            print(f"\nTABLE {table['table_number']}")

            for row in table["rows"]:
                print(row)
