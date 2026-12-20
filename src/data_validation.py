from itertools import product

import pandas as pd

REQUIRED_COLUMNS = {
    "bezeichnung",
    "alter_x",
    "geschlecht",
    "rechnungsordnung",
    "qx"
}

VALID_GENDERS = {"männlich", "weiblich"}
VALID_ORDERS = {1, 2}

MIN_AGE = 0
MAX_AGE = 121

KEY_COLUMNS = [
    "bezeichnung",
    "alter_x",
    "geschlecht",
    "rechnungsordnung"
]

def validate_schema(df: pd.DataFrame) -> None:
    """Prüft die Struktur und Datentypen."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Ein DataFrame wird erwartet.")

    if df.empty:
        raise ValueError("Die Sterbetafel ist leer.")

    if not df.columns.is_unique:
        raise ValueError("Doppelte Spaltennamen vorhanden.")

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Fehlende Spalten: {missing_columns}"
        )

    if df[list(REQUIRED_COLUMNS)].isna().any().any():
        raise ValueError("Fehlende Pflichtwerte vorhanden.")

    if not pd.api.types.is_integer_dtype(df["alter_x"]):
        raise TypeError("alter_x muss ganzzahlig sein.")

    if not pd.api.types.is_integer_dtype(
        df["rechnungsordnung"]
    ):
        raise TypeError(
            "rechnungsordnung muss ganzzahlig sein."
        )

    if not pd.api.types.is_float_dtype(df["qx"]):
        raise TypeError("qx muss vom Typ Float sein.")

def validate_structure(df: pd.DataFrame) -> None:
    """Prüft Eindeutigkeit und Vollständigkeit."""

    if not df["bezeichnung"].eq("DAV 2008 T").all():
        raise ValueError("Ungültige Sterbetafelbezeichnung.")

    if not df["alter_x"].between(MIN_AGE, MAX_AGE).all():
        raise ValueError("Ungültige Alterswerte.")

    if not df["geschlecht"].isin(VALID_GENDERS).all():
        raise ValueError("Ungültiges Geschlecht.")

    if not df["rechnungsordnung"].isin(VALID_ORDERS).all():
        raise ValueError("Ungültige Rechnungsordnung.")

    if df.duplicated(subset=KEY_COLUMNS).any():
        raise ValueError("Doppelte Datensätze vorhanden.")

    expected_combinations = set(
        product(
            range(MIN_AGE, MAX_AGE + 1),
            VALID_GENDERS,
            VALID_ORDERS
        )
    )

    actual_combinations = set(
        df[
            ["alter_x", "geschlecht", "rechnungsordnung"]
        ].itertuples(index=False, name=None)
    )

    missing = expected_combinations - actual_combinations

    if missing:
        raise ValueError(
            f"Fehlende Merkmalskombinationen: {missing}"
        )

def validate_actuarial_rules(df: pd.DataFrame) -> None:
    """Prüft versicherungsmathematische Bedingungen."""

    if not df["qx"].between(0, 1).all():
        raise ValueError(
            "Sterbewahrscheinlichkeiten außerhalb [0, 1]."
        )

    pivot = df.pivot(
        index=["alter_x", "geschlecht"],
        columns="rechnungsordnung",
        values="qx"
    )

    if (pivot[1] < pivot[2]).any():
        raise ValueError(
            "Sterblichkeit 1. Ordnung kleiner "
            "als Sterblichkeit 2. Ordnung."
        )

    terminal_values = df.loc[
        df["alter_x"] == MAX_AGE, "qx"
    ]

    if not terminal_values.eq(1.0).all():
        raise ValueError(
            "Sterbewahrscheinlichkeit im Endalter "
            "muss 1 sein."
        )

def validate_mortality_table(df: pd.DataFrame) -> None:
    """Führt alle Validierungsprüfungen durch."""

    validate_schema(df)
    validate_structure(df)
    validate_actuarial_rules(df)

if __name__ == "__main__":

    df = extract_mortality_table(PDF_PATH)

    validate_mortality_table(df)

    print("Datenextraktion erfolgreich.")
    print("Datenvalidierung erfolgreich.")
    print(f"Anzahl Datensätze: {len(df)}")