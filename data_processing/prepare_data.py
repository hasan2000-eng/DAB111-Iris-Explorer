"""Convert the original headerless data to a validated CSV file."""

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data_collection" / "raw" / "iris.data"
CSV_PATH = ROOT / "data_processing" / "iris_clean.csv"
COLUMNS = ("sepal_length", "sepal_width", "petal_length", "petal_width", "species")
SPECIES = {"Iris-setosa", "Iris-versicolor", "Iris-virginica"}


def read_records(source=RAW_PATH):
    """Return validated measurements and species from the source file.

    Skip blank lines, require five values per record, and reject missing,
    nonnumeric, nonfinite, nonpositive, or unknown species values. Preserve
    all observations, including repeated measurements, in their source order.
    """
    records = []
    with Path(source).open(newline="", encoding="utf-8") as handle:
        for line_number, row in enumerate(csv.reader(handle), start=1):
            if not row or all(not value.strip() for value in row):
                continue
            if len(row) != 5:
                raise ValueError(f"Line {line_number}: expected five columns.")
            try:
                measurements = tuple(float(value) for value in row[:4])
            except ValueError as error:
                raise ValueError(f"Line {line_number}: invalid measurement.") from error
            if any(not math.isfinite(value) or value <= 0 for value in measurements):
                raise ValueError(f"Line {line_number}: measurements must be finite and positive.")
            species = row[4].strip()
            if species not in SPECIES:
                raise ValueError(f"Line {line_number}: unknown species {species!r}.")
            records.append((*measurements, species))
    if not records:
        raise ValueError("The source file contains no records.")
    return records


def prepare_data(source=RAW_PATH, destination=CSV_PATH):
    """Write validated records with descriptive headers and return their count."""
    records = read_records(source)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        writer.writerows(records)
    return len(records)


if __name__ == "__main__":
    print(f"Prepared {prepare_data()} records.")
