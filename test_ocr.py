
from pathlib import Path
import pymupdf
import pytesseract
from PIL import Image

PDF_PATH = Path("documents/raw/CMFRI Annual Report_2023.pdf")
OUTPUT_DIR = Path("documents/parsed/ocr")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Uncomment and update this if Tesseract is not in PATH:
# pytesseract.pytesseract.tesseract_cmd = (
#     r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# )

doc = pymupdf.open(PDF_PATH)

for page_number in [1, 2]:
    page = doc[page_number - 1]

    # Render PDF page as an image at 300 DPI
    pix = page.get_pixmap(dpi=300)
    image_path = OUTPUT_DIR / f"page_{page_number}.png"
    pix.save(image_path)

    # Read image using PIL
    image = Image.open(image_path)

    # Extract text using Tesseract OCR
    extracted_text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

    text_path = OUTPUT_DIR / f"page_{page_number}.txt"
    text_path.write_text(extracted_text, encoding="utf-8")

    print(f"\nPAGE {page_number}")
    print("=" * 50)
    print(extracted_text[:1500])

doc.close()

print("\nOCR extraction completed!")
