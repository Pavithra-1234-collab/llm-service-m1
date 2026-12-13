import fitz
from pathlib import Path

pdf = fitz.open("documents/raw/CMFRI Annual Report_2023.pdf")

output = Path("documents/parsed/ocr/scan_candidates")
output.mkdir(parents=True, exist_ok=True)

pages = [22, 23, 24, 46, 99, 158]

for page_num in pages:
    page = pdf[page_num - 1]
    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    pix.save(output / f"page_{page_num}.png")

print("Rendered candidate pages successfully!")