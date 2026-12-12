# DAB111 Group Project — Iris Explorer

This project collects the UCI Iris dataset, prepares its measurements, stores
150 observations in a single SQLite table, and displays them through a Flask
website. Visitors can view every record or search the **species** column using
all or part of a name. The About page provides the source, attribution, and a
definition of every variable.

## Run the project

Use Python 3.11 or newer. Open a terminal in this project folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python build.py
python -m flask --app website.app run --port 5000
```

On Windows, create the environment with `py -m venv .venv` and activate it with
`.venv\Scripts\activate` in Command Prompt. The remaining commands are the same.

Open http://127.0.0.1:5000 in your browser. Use **Data** to browse/search and
**About** to read the data definitions. Stop the server with Ctrl+C. If port 5000
is in use, run the same command with `--port 5001` and open port 5001 instead.

The raw data, prepared CSV, and SQLite database are included. After package
installation, the project can run without internet access. `python build.py`
rebuilds the CSV and database from the bundled raw file; repeated runs replace
the table contents rather than adding duplicate records. The website reads
directly from SQLite, not from a hard-coded list or the CSV.

## Dataset and variables

Source: Fisher, R. (1936). *Iris* [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C56C76

- Dataset page: https://archive.ics.uci.edu/dataset/53/iris
- Download: https://archive.ics.uci.edu/static/public/53/iris.zip
- License: [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)
- Archive member used: `iris.data` (the original file).

| Variable | SQLite type | Definition |
|---|---|---|
| id | INTEGER | Generated row identifier; not an original dataset variable. |
| sepal_length | REAL | Sepal length, in centimetres. |
| sepal_width | REAL | Sepal width, in centimetres. |
| petal_length | REAL | Petal length, in centimetres. |
| petal_width | REAL | Petal width, in centimetres. |
| species | TEXT | Iris-setosa, Iris-versicolor, or Iris-virginica. |

The **five source variables** are the four measurements and species. They
provide numeric and text types independently of the generated identifier.
There are 50 observations of each species.

Preparation removes blank lines, validates five values per record, converts
measurements to finite positive numbers, checks species labels, and writes
descriptive headers. It preserves source order and all measurements, including
repeated observations. There are no missing source values to impute. UCI notes
historical discrepancies in observations 35 and 38; this project retains the
original file rather than silently correcting it.

## Organization

```text
DAB111_Iris_Project/
├── data_collection/
│   ├── download_data.py
│   ├── provenance.json
│   └── raw/iris.data
├── data_processing/
│   ├── prepare_data.py
│   └── iris_clean.csv
├── database/
│   ├── create_database.py
│   └── iris.db
├── website/
│   ├── app.py
│   ├── templates/       # About, Data, and shared layout
│   └── static/style.css
├── tests/test_project.py
├── build.py
├── Group_project_completed.ipynb
├── README.md
├── requirements.txt
└── .gitignore
```

Folder names use underscores so that Python can import them as packages.

## How it works

1. `data_collection/download_data.py` downloads the UCI archive and saves its
   original data member. A bundled copy avoids needing a new download.
2. `data_processing/prepare_data.py` validates records and creates the CSV.
3. `database/create_database.py` uses `sqlite3.connect`, `CREATE TABLE`, and
   parameterized `executemany` inserts inside a transaction. The database has
   exactly one application table, `iris`.
4. `website/app.py` opens SQLite in read-only mode and renders Flask templates.
   The `/data?species=setosa` URL filters the species column. Search is a
   case-insensitive literal substring search; an empty query displays all rows.

To repeat collection explicitly, run `python -m data_collection.download_data`,
then `python build.py`. Collection needs internet and a working Python HTTPS
certificate installation. On python.org macOS installations, run the bundled
**Install Certificates.command** if Python reports a certificate verification
error. Existing bundled data does not require a download.

## Notebook

`Group_project_completed.ipynb` preserves the original assignment and adds an
executed walkthrough of collection, preparation, database creation, SQL queries,
website routes, and automated checks. Keep it in this folder beside the code.
Select the `.venv` Python kernel in VS Code or Jupyter, and run the cells in order.
`ipykernel` is included in requirements for notebook execution. If you need the
JupyterLab interface, optionally install it with `pip install jupyterlab` and run
`jupyter lab`. Starting the website is a separate terminal command so notebook
execution finishes without a permanently running server cell.

## Validation

```bash
python -m unittest discover -s tests -v
```

The 16 tests cover source values, bad input, database types, complete data
preservation, repeatable imports, transaction rollback, page responses, all
150 displayed rows, species search, empty results, literal special characters,
HTML escaping, attribution, and stylesheet delivery. Tests use temporary
databases and do not modify the included database.

## GitHub submission

1. Extract the ZIP and open the `DAB111_Iris_Project` folder.
2. Put the contents of that folder at the root of your group's GitHub repository.
   Keep the subfolders and include the notebook, raw data, prepared CSV, and
   SQLite database. The included `.gitignore` excludes local environments
   and caches when committing with Git.
3. Confirm the instructor can open the repository. For a private repository,
   grant the instructor access before submitting.
4. Submit the repository URL once for your group.
