import re
import sqlite3
from pathlib import Path

from engimind.schemas.documents import DocumentChunk


class SQLiteDocumentIndex:
    """Local persistent full-text index with mandatory collection scoping."""

    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    document_id TEXT NOT NULL,
                    collection_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    text TEXT NOT NULL,
                    page_number INTEGER,
                    section TEXT,
                    ordinal INTEGER NOT NULL,
                    source_sha256 TEXT
                )"""
            )
            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(chunks)").fetchall()
            }
            if "source_sha256" not in columns:
                connection.execute("ALTER TABLE chunks ADD COLUMN source_sha256 TEXT")
            connection.execute(
                """CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts
                USING fts5(chunk_id UNINDEXED, collection_id UNINDEXED, text)"""
            )

    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def add_chunks(self, chunks: list[DocumentChunk]) -> int:
        if not chunks:
            return 0
        with self._connect() as connection:
            for chunk in chunks:
                connection.execute(
                    """INSERT OR REPLACE INTO chunks
                    (chunk_id, document_id, collection_id, filename, text,
                     page_number, section, ordinal, source_sha256)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        chunk.chunk_id,
                        chunk.document_id,
                        chunk.collection_id,
                        chunk.filename,
                        chunk.text,
                        chunk.page_number,
                        chunk.section,
                        chunk.ordinal,
                        chunk.source_sha256,
                    ),
                )
                connection.execute("DELETE FROM chunks_fts WHERE chunk_id = ?", (chunk.chunk_id,))
                connection.execute(
                    "INSERT INTO chunks_fts (chunk_id, collection_id, text) VALUES (?, ?, ?)",
                    (chunk.chunk_id, chunk.collection_id, chunk.text),
                )
        return len(chunks)

    def search(self, collection_id: str, query: str, limit: int = 5):
        if not collection_id.strip():
            raise ValueError("collection_id must not be blank")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        terms = re.findall(r"[a-zA-Z0-9_]+", query.casefold())
        if not terms:
            return []
        expression = " AND ".join(f'"{term}"' for term in dict.fromkeys(terms))
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT c.*, bm25(chunks_fts) AS rank
                FROM chunks_fts
                JOIN chunks c ON c.chunk_id = chunks_fts.chunk_id
                WHERE chunks_fts MATCH ? AND c.collection_id = ?
                ORDER BY rank ASC, c.chunk_id ASC
                LIMIT ?""",
                (expression, collection_id, limit),
            ).fetchall()
        return [
            {
                "chunk": DocumentChunk(
                    chunk_id=row["chunk_id"],
                    document_id=row["document_id"],
                    collection_id=row["collection_id"],
                    filename=row["filename"],
                    text=row["text"],
                    page_number=row["page_number"],
                    section=row["section"],
                    ordinal=row["ordinal"],
                    source_sha256=row["source_sha256"],
                ),
                "score": float(-row["rank"]),
                "retrieval_method": "sqlite_fts",
            }
            for row in rows
        ]

    def delete_document(self, collection_id: str, document_id: str) -> int:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT chunk_id FROM chunks WHERE collection_id = ? AND document_id = ?",
                (collection_id, document_id),
            ).fetchall()
            for row in rows:
                connection.execute(
                    "DELETE FROM chunks_fts WHERE chunk_id = ?", (row["chunk_id"],)
                )
            connection.execute(
                "DELETE FROM chunks WHERE collection_id = ? AND document_id = ?",
                (collection_id, document_id),
            )
        return len(rows)
