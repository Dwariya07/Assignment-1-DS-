import sqlite3
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path as PathParameter, status
from pydantic import BaseModel, Field

from database import get_connection, initialize_database


class PublicationCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    authors: str = Field(min_length=1, max_length=500)
    journal: str | None = Field(default=None, max_length=300)
    publication_year: int | None = Field(default=None, ge=1450, le=2100)
    doi: str | None = Field(default=None, max_length=200)


class Publication(PublicationCreate):
    id: int
    created_at: str


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Research Publication Management API",
    description="Manage research publication records stored in SQLite.",
    lifespan=lifespan,
)


@app.get("/publications", response_model=list[Publication])
def list_publications() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM publications ORDER BY id"
        ).fetchall()
    return [dict(row) for row in rows]


@app.get("/publications/{publication_id}", response_model=Publication)
def get_publication(
    publication_id: Annotated[int, PathParameter(ge=1)],
) -> dict:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM publications WHERE id = ?", (publication_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Publication not found.")
    return dict(row)


@app.post(
    "/publications",
    response_model=Publication,
    status_code=status.HTTP_201_CREATED,
)
def create_publication(publication: PublicationCreate) -> dict:
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO publications
                    (title, authors, journal, publication_year, doi)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    publication.title,
                    publication.authors,
                    publication.journal,
                    publication.publication_year,
                    publication.doi,
                ),
            )
            row = connection.execute(
                "SELECT * FROM publications WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A publication with this DOI already exists.",
        ) from error

    if row is None:
        raise RuntimeError("The inserted publication could not be retrieved.")
    return dict(row)
