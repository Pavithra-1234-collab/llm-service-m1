
from pathlib import Path
import pymupdf
from PIL import Image
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

PDF_PATH = Path("documents/raw/CMFRI Annual Report_2023.pdf")
OUTPUT_DIR = Path("documents/parsed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Open the PDF and render page 22
doc = pymupdf.open(PDF_PATH)
page = doc[21]  # PDF page 22 (Python index starts at 0)

pix = page.get_pixmap(dpi=300)
image_path = OUTPUT_DIR / "page_22_table.png"
pix.save(image_path)

doc.close()

image = Image.open(image_path)

prompt = """
Extract the complete marine fish landing statistics table from this page.

Instructions:
1. Preserve all row and column relationships.
2. Preserve category headings such as PELAGIC FINFISH and DEMERSAL FINFISH.
3. Extract species names and their corresponding quantities.
4. Do not merge values from different columns.
5. Return the result as a Markdown table.
6. Do not guess missing or unclear values. Mark them as [unclear].
7. Include the table title or description if visible.
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=[prompt, image]
)

extracted_text = response.text or ""

output_path = OUTPUT_DIR / "gemini_table_page_22.txt"
output_path.write_text(extracted_text, encoding="utf-8")

print("\nGEMINI VISION - TABLE EXTRACTION")
print("=" * 50)
print(extracted_text)

print(f"\nSaved to: {output_path}")
