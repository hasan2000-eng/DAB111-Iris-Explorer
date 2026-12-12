"""Check data validation, database persistence, and website behavior."""

import csv
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from data_processing.prepare_data import RAW_PATH, prepare_data, read_records
from database.create_database import create_database
from website.app import create_app


class ProjectTests(unittest.TestCase):
    """Exercise the project against an isolated temporary database."""

    def setUp(self):
        """Build a fresh database for each test without changing bundled data."""
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory = Path(self.temporary.name)
        self.csv_path = self.directory / "iris.csv"
        self.db_path = self.directory / "iris.db"
        prepare_data(RAW_PATH, self.csv_path)
        create_database(self.csv_path, self.db_path)
        self.app = create_app(self.db_path)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_source_data(self):
        """Verify source count, conversion, and balanced species groups."""
        records = read_records()
        self.assertEqual(len(records), 150)
        self.assertEqual(records[0], (5.1, 3.5, 1.4, 0.2, "Iris-setosa"))
        for species in {row[4] for row in records}:
            self.assertEqual(sum(row[4] == species for row in records), 50)

    def test_bad_input_is_rejected(self):
        """Reject missing, nonnumeric, nonfinite, and invalid source values."""
        source = self.directory / "bad.data"
        for text in ("", "1,2,3\n", "a,2,3,4,Iris-setosa\n",
                     "nan,2,3,4,Iris-setosa\n", "-1,2,3,4,Iris-setosa\n",
                     "1,2,3,4,unknown\n", "1,2,3,,Iris-setosa\n"):
            with self.subTest(text=text):
                source.write_text(text)
                with self.assertRaises(ValueError):
                    read_records(source)

    def test_blank_lines_and_repeated_observations(self):
        """Skip empty lines but preserve identical recorded observations."""
        source = self.directory / "repeated.data"
        source.write_text("\n1,2,3,4,Iris-setosa\n\n1,2,3,4,Iris-setosa\n")
        self.assertEqual(len(read_records(source)), 2)

    def test_database_schema_and_values(self):
        """Check the single table, SQLite types, and all source values."""
        with closing(sqlite3.connect(self.db_path)) as connection:
            tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            self.assertEqual(tables, [("iris",)])
            schema = connection.execute("PRAGMA table_info(iris)").fetchall()
            self.assertEqual([row[2] for row in schema], ["INTEGER", "REAL", "REAL", "REAL", "REAL", "TEXT"])
            rows = connection.execute("SELECT sepal_length, sepal_width, petal_length, petal_width, species FROM iris ORDER BY id").fetchall()
            self.assertEqual(rows, read_records())

    def test_rebuild_does_not_duplicate_data(self):
        """Rebuild twice and retain exactly 150 observations."""
        self.assertEqual(create_database(self.csv_path, self.db_path), 150)
        self.assertEqual(create_database(self.csv_path, self.db_path), 150)

    def test_failed_insert_preserves_existing_data(self):
        """Roll back replacement if a record violates table constraints."""
        with self.csv_path.open(newline="") as handle:
            rows = list(csv.reader(handle))
        rows[2][4] = "invalid-species"
        with self.csv_path.open("w", newline="") as handle:
            csv.writer(handle).writerows(rows)
        with self.assertRaises(sqlite3.IntegrityError):
            create_database(self.csv_path, self.db_path)
        with closing(sqlite3.connect(self.db_path)) as connection:
            self.assertEqual(connection.execute("SELECT COUNT(*) FROM iris").fetchone()[0], 150)

    def test_home_redirect(self):
        """Direct the home page to the data page."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith("/data"))

    def test_all_data(self):
        """Render every database row in the default view."""
        response = self.client.get("/data")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_data(as_text=True).count('<span class="species">'), 150)

    def test_species_search(self):
        """Find 50 observations with a mixed-case partial search."""
        html = self.client.get("/data", query_string={"species": "  SeToSa  "}).get_data(as_text=True)
        self.assertEqual(html.count('<span class="species">'), 50)
        self.assertIn("Showing 50 of 150 records", html)
        self.assertNotIn("Iris-versicolor</span>", html)

    def test_no_matches(self):
        """Display useful feedback for an unmatched species search."""
        response = self.client.get("/data", query_string={"species": "rose"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("No matching records", response.get_data(as_text=True))

    def test_blank_search(self):
        """Treat an empty or whitespace-only search as View all."""
        html = self.client.get("/data", query_string={"species": "  "}).get_data(as_text=True)
        self.assertEqual(html.count('<span class="species">'), 150)

    def test_literal_search(self):
        """Treat wildcard characters and SQL-like text as literal input."""
        for query in ("%", "_", "' OR 1=1 --"):
            with self.subTest(query=query):
                html = self.client.get("/data", query_string={"species": query}).get_data(as_text=True)
                self.assertIn("No matching records", html)
                self.assertNotIn('<span class="species">', html)

    def test_query_is_html_escaped(self):
        """Escape user-provided markup when reflecting a search query."""
        html = self.client.get("/data", query_string={"species": "<script>alert(1)</script>"}).get_data(as_text=True)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_about_page(self):
        """Show attribution, license, and every database variable."""
        response = self.client.get("/about")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        for term in ("10.24432/C56C76", "CC BY 4.0", "sepal_length", "sepal_width",
                     "petal_length", "petal_width", "species", "id"):
            self.assertIn(term, html)

    def test_stylesheet(self):
        """Serve the stylesheet used by both pages."""
        response = self.client.get("/static/style.css")
        self.assertEqual(response.status_code, 200)
        response.close()

    def test_unknown_page(self):
        """Return the expected status for an unknown URL."""
        self.assertEqual(self.client.get("/missing-page").status_code, 404)


if __name__ == "__main__":
    unittest.main()
