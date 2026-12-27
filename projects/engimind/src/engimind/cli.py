import argparse
import json
from pathlib import Path

from engimind.config import get_settings
from engimind.evaluation.dataset import load_jsonl
from engimind.evaluation.runner import evaluate_retriever
from engimind.ingestion.service import ingest_path_with_chunks
from engimind.storage.sqlite_index import SQLiteDocumentIndex


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="engimind")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed-demo", help="Index the bundled synthetic control notes")
    evaluate = commands.add_parser(
        "evaluate-retrieval",
        help="Run retrieval metrics against a JSONL benchmark",
    )
    evaluate.add_argument(
        "--dataset",
        type=Path,
        default=Path("benchmarks/questions.jsonl"),
    )
    evaluate.add_argument("--k", type=int, default=5)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = get_settings()
    database = settings.data_dir / "engimind.sqlite3"
    index = SQLiteDocumentIndex(database)
    if args.command == "seed-demo":
        root = Path(__file__).resolve().parents[2]
        source = root / "demo_corpus" / "control_basics.txt"
        result, chunks = ingest_path_with_chunks(
            source,
            workspace="student",
            collection_id="control-demo",
            document_id="engimind-demo",
        )
        index.add_chunks(chunks)
        print(f"Indexed {result.chunks_created} demo chunks into control-demo")
        return
    if args.command == "evaluate-retrieval":
        records = load_jsonl(args.dataset)
        metrics = evaluate_retriever(index, records, k=args.k)
        print(json.dumps(metrics, indent=2))
        return


if __name__ == "__main__":
    main()
