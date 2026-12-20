from pathlib import Path

import pandas as pd

from src.data_validation import (
    validate_mortality_table,
    VALID_GENDERS,
    VALID_ORDERS
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "sterbetafel_dav_2008_t.csv"
)


def load_mortality_table(
    geschlecht: str,
    rechnungsordnung: int,
    csv_path: Path = CSV_PATH
) -> dict[int, float]:
    """
    Lädt eine Sterbetafel für ein bestimmtes Geschlecht
    und eine bestimmte Rechnungsordnung.

    Rückgabe:
        Dictionary mit Alter als Schlüssel und
        Sterbewahrscheinlichkeit als Wert.
    """

    # 1. Eingabeparameter prüfen
    if geschlecht not in VALID_GENDERS:
        raise ValueError(
            f"Ungültiges Geschlecht: {geschlecht}"
        )

    if (
        type(rechnungsordnung) is not int
        or rechnungsordnung not in VALID_ORDERS
    ):
        raise ValueError(
            f"Ungültige Rechnungsordnung: {rechnungsordnung}"
        )

    # 2. Existenz der CSV-Datei prüfen
    csv_path = Path(csv_path)

    if not csv_path.is_file():
        raise FileNotFoundError(
            f"CSV-Datei nicht gefunden: {csv_path}"
        )

    # 3. CSV-Datei einlesen
    df = pd.read_csv(
        csv_path,
        sep=";",
        decimal=".",
        encoding="utf-8-sig"
    )

    # 4. Sterbetafel validieren
    validate_mortality_table(df)

    # 5. Relevante Datensätze filtern
    filtered_df = df.loc[
        (df["geschlecht"] == geschlecht)
        & (df["rechnungsordnung"] == rechnungsordnung)
    ]

    # 6. Dictionary erstellen
    sterbetafel = (
        filtered_df
        .set_index("alter_x")["qx"]
        .to_dict()
    )

    return sterbetafel