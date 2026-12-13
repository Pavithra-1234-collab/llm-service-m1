
import fitz
from pathlib import Path

pdf_path = "documents/raw/CMFRI Annual Report_2023.pdf"
output_dir = Path("documents/parsed/ocr/page_images")
output_dir.mkdir(parents=True, exist_ok=True)

pages = [45, 56, 78, 91, 98, 106, 113, 120, 125, 133,
         144, 151, 157, 172, 175, 179, 186, 223, 227, 235]

doc = fitz.open(pdf_path)

for page_number in pages:
    page = doc[page_number - 1]  # PDF pages are zero-indexed
    pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
    pix.save(output_dir / f"page_{page_number}.png")

print(f"Rendered {len(pages)} pages to {output_dir}")
