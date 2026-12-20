from pathlib import Path

import re

import pdfplumber
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PDF_PATH = PROJECT_ROOT / "data" / "raw" / "DAV_2008_T.pdf"

TABLE_NAME = "DAV 2008 T"

PAGE_AGE_RANGES = {
    37: (0, 18),
    38: (19, 45),
    39: (46, 72),
    40: (73, 99),
    41: (100, 121)
}

def parse_probability(value: str) -> float:
    """Konvertiert und prüft eine Sterbewahrscheinlichkeit."""

    if not re.fullmatch(r"[01],\d{6}", value):
        raise ValueError(
            f"Ungültiges Wahrscheinlichkeitsformat: {value}"
        )

    probability = float(value.replace(",", "."))

    if not 0 <= probability <= 1:
        raise ValueError(
            f"Ungültige Sterbewahrscheinlichkeit: {probability}"
        )

    return probability

def parse_mortality_row(line: str) -> list[dict]:
    """Transformiert eine PDF-Zeile in vier Datensätze."""

    values = line.split()
    age = int(values[0])

    if not 0 <= age <= 121:
        raise ValueError(f"Ungültiges Alter: {age}")

    expected_length = 11 if 6 <= age <= 100 else 5

    if len(values) != expected_length:
        raise ValueError(
            f"Unerwartete Zeilenstruktur für Alter {age}: {line}"
        )

    if len(values) == 11:
        male_q2 = values[4]
        male_q1 = values[5]
        female_q2 = values[9]
        female_q1 = values[10]

    else:
        male_q2 = values[1]
        male_q1 = values[2]
        female_q2 = values[3]
        female_q1 = values[4]

    probabilities = [
        ("männlich", 1, male_q1),
        ("männlich", 2, male_q2),
        ("weiblich", 1, female_q1),
        ("weiblich", 2, female_q2)
    ]

    return [
        {
            "bezeichnung": TABLE_NAME,
            "alter_x": age,
            "geschlecht": gender,
            "rechnungsordnung": order,
            "qx": parse_probability(qx)
        }
        for gender, order, qx in probabilities
    ]

def extract_mortality_table(pdf_path: Path) -> pd.DataFrame:
    """Extrahiert die DAV 2008 T aus dem PDF."""

    if not pdf_path.is_file():
        raise FileNotFoundError(
            f"PDF-Datei nicht gefunden: {pdf_path}"
        )

    records = []

    with pdfplumber.open(pdf_path) as pdf:

        if len(pdf.pages) < max(PAGE_AGE_RANGES):
            raise ValueError("PDF-Datei ist unvollständig.")

        for page_number, age_range in PAGE_AGE_RANGES.items():

            page = pdf.pages[page_number - 1]
            text = page.extract_text()

            if not text:
                raise ValueError(
                    f"Kein Text auf Seite {page_number} gefunden."
                )

            extracted_ages = []

            for line in text.splitlines():

                if not re.match(r"^\d+\s+", line):
                    continue

                row_records = parse_mortality_row(line)

                records.extend(row_records)
                extracted_ages.append(row_records[0]["alter_x"])

            expected_ages = list(
                range(age_range[0], age_range[1] + 1)
            )

            if extracted_ages != expected_ages:
                raise ValueError(
                    f"Fehlende, doppelte oder falsch sortierte "
                    f"Alterswerte auf Seite {page_number}."
                )

    return pd.DataFrame(records)

