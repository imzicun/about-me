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


    def list_conversations(
        self, *, workspace: str, collection_id: str, limit: int = 50
    ) -> list[dict[str, object]]:
        """List conversation summaries within one workspace and collection."""
        if not 1 <= limit <= 200:
            raise ValueError("limit must be between 1 and 200")
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT conversation_id, COUNT(*) AS message_count,
                    MIN(created_at) AS created_at, MAX(created_at) AS updated_at,
                    (SELECT latest.question FROM conversation_messages AS latest
                     WHERE latest.conversation_id = conversation_messages.conversation_id
                       AND latest.workspace = ?
                       AND latest.collection_id = ?
                     ORDER BY latest.id DESC LIMIT 1) AS last_question
                FROM conversation_messages
                WHERE workspace = ? AND collection_id = ?
                GROUP BY conversation_id
                ORDER BY MAX(id) DESC
                LIMIT ?""",
                (workspace, collection_id, workspace, collection_id, limit),
            ).fetchall()
        return [
            {
                "conversation_id": row["conversation_id"],
                "message_count": int(row["message_count"]),
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "last_question": row["last_question"],
            }
            for row in rows
        ]

    def get_messages(
        self, conversation_id: str, *, workspace: str, collection_id: str
    ) -> list[dict[str, object]]:
        """Read messages only from the requested workspace and collection."""
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT workspace, collection_id, question, response_json, created_at
                FROM conversation_messages
                WHERE conversation_id = ? AND workspace = ? AND collection_id = ?
                ORDER BY id""",
                (conversation_id, workspace, collection_id),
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
