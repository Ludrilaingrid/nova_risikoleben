from pathlib import Path

from src.data_extraction import extract_mortality_table
from src.data_export import export_mortality_table


PROJECT_ROOT = Path(__file__).resolve().parent

PDF_PATH = (
    PROJECT_ROOT / "data" / "raw" / "DAV_2008_T.pdf"
)

CSV_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "sterbetafel_dav_2008_t.csv"
)


def main() -> None:

    df = extract_mortality_table(PDF_PATH)

    print("Datenextraktion erfolgreich.")

    output_path = export_mortality_table(df, CSV_PATH)

    print("Datenvalidierung erfolgreich.")
    print("CSV-Export erfolgreich.")
    print(f"Anzahl Datensätze: {len(df)}")
    print(f"Dateipfad: {output_path}")


if __name__ == "__main__":
    main()