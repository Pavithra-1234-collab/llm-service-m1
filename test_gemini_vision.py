
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from PIL import Image
import os

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

IMAGE_DIR = Path("documents/parsed/ocr")
OUTPUT_DIR = Path("documents/parsed/ocr")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

for page_number in [1, 2]:
    image_path = IMAGE_DIR / f"page_{page_number}.png"

    image = Image.open(image_path)

    prompt = """
    Extract all readable text from this document page.
    Preserve headings, paragraphs, numbers, and table structure.
    Do not summarize or invent missing text.
    If something is unreadable, mark it as [unclear].
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[prompt, image]
    )

    extracted_text = response.text or ""

    output_path = OUTPUT_DIR / f"gemini_page_{page_number}.txt"
    output_path.write_text(extracted_text, encoding="utf-8")

    print(f"\nPAGE {page_number}")
    print("=" * 50)
    print(extracted_text[:2000])

print("\nGemini Vision extraction completed!")
