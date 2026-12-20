from pathlib import Path

import pandas as pd

from src.data_validation import validate_mortality_table


def export_mortality_table(
    df: pd.DataFrame,
    output_path: str | Path
) -> Path:
    """Exportiert eine validierte Sterbetafel als CSV-Datei."""

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".csv":
        raise ValueError(
            "Die Ausgabedatei muss eine CSV-Datei sein."
        )

    validate_mortality_table(df)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        output_path,
        index=False,
        sep=";",
        decimal=".",
        encoding="utf-8-sig",
        float_format="%.6f"
    )

    return output_path