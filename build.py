"""Run data collection, preparation, and database creation in order."""

from data_collection.download_data import RAW_PATH, download_data
from data_processing.prepare_data import prepare_data
from database.create_database import create_database


def build_project():
    """Build from bundled source data, downloading it only if missing."""
    if not RAW_PATH.exists():
        download_data()
    prepared = prepare_data()
    stored = create_database()
    print(f"Prepared {prepared} records; stored {stored} records in database/iris.db.")
    return stored


if __name__ == "__main__":
    build_project()
