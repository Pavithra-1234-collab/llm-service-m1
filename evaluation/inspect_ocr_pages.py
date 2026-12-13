
import json

with open("documents/parsed/parsed_document.json", "r", encoding="utf-8") as f:
    document = json.load(f)

for page in document["pages"]:
    if page["ocr_applied"] and len(page["text"].strip()) > 80:
        print("\n" + "=" * 60)
        print("PAGE:", page["page_number"])
        print("CHARACTERS:", page["character_count"])
        print("=" * 60)
        print(page["text"][:1500])
