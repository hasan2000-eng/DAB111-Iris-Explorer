"""Build the project database using Python's sqlite3 package."""

import csv
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data_processing" / "iris_clean.csv"
DB_PATH = ROOT / "database" / "iris.db"
SCHEMA = """
CREATE TABLE IF NOT EXISTS iris (
    id INTEGER PRIMARY KEY,
    sepal_length REAL NOT NULL CHECK(sepal_length > 0),
    sepal_width REAL NOT NULL CHECK(sepal_width > 0),
    petal_length REAL NOT NULL CHECK(petal_length > 0),
    petal_width REAL NOT NULL CHECK(petal_width > 0),
    species TEXT NOT NULL CHECK(species IN
        ('Iris-setosa', 'Iris-versicolor', 'Iris-virginica'))
)
"""


def create_database(csv_path=CSV_PATH, db_path=DB_PATH):
    """Create one table and replace its contents with the prepared records.

    Use parameterized inserts in a transaction. Rebuilding does not duplicate
    observations, and a failed insert rolls back changes to existing data.
    """
    with Path(csv_path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("The prepared CSV contains no records.")
    records = [
        (index, float(row["sepal_length"]), float(row["sepal_width"]),
         float(row["petal_length"]), float(row["petal_width"]), row["species"])
        for index, row in enumerate(rows, start=1)
    ]
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            connection.execute(SCHEMA)
            connection.execute("DELETE FROM iris")
            connection.executemany("INSERT INTO iris VALUES (?, ?, ?, ?, ?, ?)", records)
        return connection.execute("SELECT COUNT(*) FROM iris").fetchone()[0]


if __name__ == "__main__":
    print(f"Stored {create_database()} records in {DB_PATH.name}.")
