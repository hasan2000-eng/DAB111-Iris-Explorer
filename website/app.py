"""Flask pages for browsing and searching the Iris database."""

import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "iris.db"


def create_app(database_path=DB_PATH):
    """Create an app that reads from the selected SQLite database."""
    app = Flask(__name__)
    app.config["DATABASE"] = str(Path(database_path).resolve())

    @app.get("/")
    def home():
        """Open the complete data view."""
        return redirect(url_for("data"))

    @app.get("/about")
    def about():
        """Describe the data source, variables, and preparation choices."""
        return render_template("about.html")

    @app.get("/data")
    def data():
        """Display all rows or a case-insensitive species substring search."""
        query = request.args.get("species", "").strip()
        database_uri = Path(app.config["DATABASE"]).as_uri() + "?mode=ro"
        with closing(sqlite3.connect(database_uri, uri=True)) as connection:
            connection.row_factory = sqlite3.Row
            total = connection.execute("SELECT COUNT(*) FROM iris").fetchone()[0]
            # instr treats %, _, quotes, and other user input as literal text.
            rows = connection.execute(
                "SELECT * FROM iris WHERE instr(lower(species), lower(?)) > 0 ORDER BY id",
                (query,),
            ).fetchall()
        return render_template("data.html", rows=rows, query=query, total=total)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
