# Research Publication Management System

This project uses Python, FastAPI, and SQLite. Database connections and
initialization are handled in `database.py`; SQLite stores records in
`research_publications.db` in the project folder and does not need a separate
server. The database table and two sample publications are created automatically
when the API starts.

## Run on Windows

Open a terminal in this project folder and run:

```powershell
python -m uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the API interactively.

## Endpoints

- `GET /publications` — list all publications
- `GET /publications/{publication_id}` — get one publication
- `POST /publications` — add a publication

Example JSON body for `POST /publications`:

```json
{
  "title": "Research on Digital Repositories",
  "authors": "A. Student, B. Researcher",
  "journal": "Journal of Example Research",
  "publication_year": 2025,
  "doi": "10.0000/example.123"
}
```

The API commits each successful insert to the SQLite database. Records remain
stored after stopping and restarting the server. DOI values must be unique;
omitting a DOI is allowed.

To choose a different database file, set the `DATABASE_PATH` environment variable
before starting the API.
