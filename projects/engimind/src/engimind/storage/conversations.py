import json
import sqlite3
from pathlib import Path
from uuid import uuid4

from engimind.schemas.chat import ChatResponse


class SQLiteConversationStore:
    """Local conversation history; content is stored only in the configured data directory."""

    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS conversation_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    workspace TEXT NOT NULL,
                    collection_id TEXT NOT NULL,
                    question TEXT NOT NULL,
                    response_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            connection.execute(
                """CREATE INDEX IF NOT EXISTS idx_conversation_messages_id
                ON conversation_messages(conversation_id, id)"""
            )

    def _connect(self):
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def save(
        self,
        *,
        conversation_id: str | None,
        workspace: str,
        collection_id: str,
        question: str,
        response: ChatResponse,
    ) -> str:
        identifier = conversation_id or str(uuid4())
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO conversation_messages
                (conversation_id, workspace, collection_id, question, response_json)
                VALUES (?, ?, ?, ?, ?)""",
                (
                    identifier,
                    workspace,
                    collection_id,
                    question,
                    json.dumps(response.model_dump(mode="json")),
                ),
            )
        return identifier

    def list_messages(self, conversation_id: str) -> list[dict[str, object]]:
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT workspace, collection_id, question, response_json, created_at
                FROM conversation_messages WHERE conversation_id = ? ORDER BY id""",
                (conversation_id,),
            ).fetchall()
        return [
            {
                "workspace": row["workspace"],
                "collection_id": row["collection_id"],
                "question": row["question"],
                "response": json.loads(row["response_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def delete(self, conversation_id: str) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM conversation_messages WHERE conversation_id = ?",
                (conversation_id,),
            )
        return cursor.rowcount > 0
