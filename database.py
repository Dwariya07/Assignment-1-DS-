import os
import sqlite3
from pathlib import Path


DATABASE_PATH = Path(
    os.environ.get("DATABASE_PATH", Path(__file__).with_name("research_publications.db"))
)


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS publications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                authors TEXT NOT NULL,
                journal TEXT,
                publication_year INTEGER CHECK (
                    publication_year IS NULL OR publication_year BETWEEN 1450 AND 2100
                ),
                doi TEXT UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        has_publications = connection.execute(
            "SELECT 1 FROM publications LIMIT 1"
        ).fetchone()
        if has_publications is None:
            connection.executemany(
                """
                INSERT INTO publications
                    (title, authors, journal, publication_year, doi)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (
                        "Sample Research on Digital Libraries",
                        "A. Student, B. Researcher",
                        "Journal of Information Science",
                        2024,
                        "10.0000/sample.001",
                    ),
                    (
                        "Open Access Publishing Trends",
                        "C. Scholar",
                        "Academic Publishing Review",
                        2023,
                        "10.0000/sample.002",
                    ),
                ],
            )
