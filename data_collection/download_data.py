"""Download the original Iris data directly from UCI."""

from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

SOURCE_URL = "https://archive.ics.uci.edu/static/public/53/iris.zip"
RAW_PATH = Path(__file__).resolve().parent / "raw" / "iris.data"


def download_data(destination=RAW_PATH):
    """Save UCI's original iris.data file and return its local path.

    Download the archive over HTTPS and read only its named data member.
    Network errors propagate so a failed download is never treated as data.
    """
    with urlopen(SOURCE_URL, timeout=30) as response:
        archive_bytes = response.read()
    with ZipFile(BytesIO(archive_bytes)) as archive:
        content = archive.read("iris.data")
    if len(content.decode("utf-8").splitlines()) < 150:
        raise ValueError("The downloaded Iris file is unexpectedly short.")
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    return destination


if __name__ == "__main__":
    print(f"Downloaded: {download_data()}")
