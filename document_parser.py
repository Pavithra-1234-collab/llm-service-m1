
from pathlib import Path
import json
import io

import pymupdf
import pytesseract
from PIL import Image


# ==========================================
# 1. INPUT AND OUTPUT PATHS
# ==========================================

PDF_PATH = Path("documents/raw/CMFRI Annual Report_2023.pdf")

OUTPUT_DIR = Path("documents/parsed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "parsed_document.json"


# ==========================================
# 2. OCR TEXT EXTRACTION
# ==========================================

def extract_ocr_text(page):

    # Convert PDF page into an image at 300 DPI
    pix = page.get_pixmap(dpi=300)

    # Convert image bytes into PIL image
    image = Image.open(io.BytesIO(pix.tobytes("png")))

    # Extract text using Tesseract
    text = pytesseract.image_to_string(image)

    return text.strip()


# ==========================================
# 3. TABLE EXTRACTION
# ==========================================

def extract_tables(page):

    tables_data = []

    try:
        found_tables = page.find_tables(strategy="lines")

        for table_number, table in enumerate(
            found_tables.tables, start=1
        ):

            rows = table.extract()

            tables_data.append({
                "table_number": table_number,
                "rows": rows
            })

    except Exception as error:
        print(f"Table extraction error: {error}")

    return tables_data


# ==========================================
# 4. MAIN PDF PARSER
# ==========================================

def parse_pdf(pdf_path):

    doc = pymupdf.open(pdf_path)

    document_data = {
        "filename": pdf_path.name,
        "total_pages": len(doc),
        "pages": []
    }

    for page_number, page in enumerate(doc, start=1):

        # Step 1: Extract normal text
        text = page.get_text("text").strip()

        # Step 2: Check whether OCR is required
        needs_ocr = len(text) < 50
        ocr_applied = False

        # Step 3: Apply OCR if normal extraction is insufficient
        if needs_ocr:

            print(f"OCR applied on page {page_number}")

            text = extract_ocr_text(page)
            ocr_applied = True

        # Step 4: Extract tables
        tables_data = extract_tables(page)

        # Step 5: Store page information
        page_data = {
            "page_number": page_number,
            "text": text,
            "character_count": len(text),
            "needs_ocr": needs_ocr,
            "ocr_applied": ocr_applied,
            "table_count": len(tables_data),
            "tables": tables_data
        }

        document_data["pages"].append(page_data)

        print(
            f"Page {page_number}: "
            f"{len(text)} characters | "
            f"Tables: {len(tables_data)} | "
            f"OCR: {ocr_applied}"
        )

    doc.close()

    return document_data


# ==========================================
# 5. EXECUTION
# ==========================================

if __name__ == "__main__":

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    result = parse_pdf(PDF_PATH)

    OUTPUT_PATH.write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\n================================")
    print("PDF PARSING COMPLETED!")
    print("================================")

    print(f"Total pages: {result['total_pages']}")
    print(f"Saved to: {OUTPUT_PATH}")
