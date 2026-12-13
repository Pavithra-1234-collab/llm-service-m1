
import json

with open("documents/parsed/parsed_document.json", "r", encoding="utf-8") as file:
    document = json.load(file)

target_pages = [6, 9, 11, 22, 23, 24]

for page in document["pages"]:
    if page["page_number"] in target_pages:
        print("\n" + "=" * 70)
        print("PAGE:", page["page_number"])
        print("=" * 70)

        print("\nTEXT:")
        print(page["text"])

        print("\nTABLES:")
        for table in page["tables"]:
            for row in table["rows"]:
                print(" | ".join(str(cell) for cell in row))
