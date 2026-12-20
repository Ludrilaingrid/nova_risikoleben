from pathlib import Path

import pdfplumber


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH =  PDF_PATH = PROJECT_ROOT / "data" / "raw" / "DAV_2008_T.pdf"


def inspect_pdf(pdf_path: Path, page_number: int) -> None:

    if not pdf_path.is_file():
        raise FileNotFoundError(f"Datei nicht gefunden: {pdf_path}")

    with pdfplumber.open(pdf_path) as pdf:

        if not 1 <= page_number <= len(pdf.pages):
            raise ValueError("Ungültige Seitennummer.")

        page = pdf.pages[page_number - 1]

        print(f"Anzahl PDF-Seiten: {len(pdf.pages)}")
        print(f"Analysierte Seite: {page_number}")

        print("\n--- TEXTERKENNUNG ---\n")
        print(page.extract_text())

        print("\n--- TABELLENERKENNUNG ---\n")
        tables = page.extract_tables()

        print(f"Gefundene Tabellen: {len(tables)}")

        for table in tables:
            for row in table[:10]:
                print(row)


if __name__ == "__main__":
    for page_number in range(37, 42):
        inspect_pdf(PDF_PATH, page_number)