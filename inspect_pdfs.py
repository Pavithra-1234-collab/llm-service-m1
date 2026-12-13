
from pathlib import Path
import pymupdf

PDF_FOLDER = Path("documents/raw")

def inspect_pdf(pdf_path):
    print(f"\n{'=' * 60}")
    print(f"FILE: {pdf_path.name}")
    print("=" * 60)

    doc = pymupdf.open(pdf_path)

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text("text")
        word_count = len(text.split())
        tables = page.find_tables()

        if word_count < 20:
            page_type = "POSSIBLE SCANNED PAGE"
        elif len(tables.tables) > 0:
            page_type = "TABLE PAGE"
        else:
            page_type = "NORMAL TEXT PAGE"

        print(
            f"Page {page_number:3} | "
            f"Words: {word_count:4} | "
            f"Tables: {len(tables.tables)} | "
            f"Type: {page_type}"
        )

    doc.close()


def main():
    pdf_files = list(PDF_FOLDER.glob("*.pdf"))

    if not pdf_files:
        print("No PDFs found in documents/raw/")
        return

    for pdf_path in pdf_files:
        inspect_pdf(pdf_path)


if __name__ == "__main__":
    main()
