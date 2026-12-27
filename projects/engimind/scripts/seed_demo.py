from pathlib import Path

from engimind.config import get_settings
from engimind.ingestion.service import ingest_path_with_chunks
from engimind.storage.sqlite_index import SQLiteDocumentIndex

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "demo_corpus" / "control_basics.txt"


def main() -> None:
    settings = get_settings()
    result, chunks = ingest_path_with_chunks(
        SOURCE,
        workspace="student",
        collection_id="student:demo-control",
    )
    index = SQLiteDocumentIndex(settings.data_dir / "engimind.sqlite3")
    index.add_chunks(chunks)
    print(
        f"Indexed {result.chunks_created} chunks from {result.document.filename} "
        "into collection student:demo-control"
    )


if __name__ == "__main__":
    main()
