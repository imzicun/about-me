import argparse
import json
from pathlib import Path

from engimind.config import Settings, get_settings
from engimind.evaluation.dataset import load_jsonl
from engimind.evaluation.runner import evaluate_retriever
from engimind.ingestion.service import ingest_path_with_chunks
from engimind.retrieval.embeddings import FastEmbedProvider
from engimind.retrieval.hybrid import HybridRetriever
from engimind.retrieval.qdrant_store import QdrantStore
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
    evaluate.add_argument(
        "--retriever",
        choices=("lexical", "hybrid", "both"),
        default="lexical",
        help="Compare the SQLite lexical baseline with Qdrant/FastEmbed hybrid retrieval",
    )
    return parser


def _build_hybrid_retriever(settings: Settings, index: SQLiteDocumentIndex):
    if not settings.vector_search_enabled:
        raise ValueError(
            "Hybrid evaluation requires ENGIMIND_VECTOR_SEARCH_ENABLED=true "
            "and a running Qdrant service"
        )
    vectors = QdrantStore(
        settings.qdrant_url,
        settings.qdrant_collection,
        vector_size=settings.embedding_dimensions,
    )
    embeddings = FastEmbedProvider(settings.embedding_model)
    return HybridRetriever(index, vectors, embeddings), vectors, embeddings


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
        index.delete_document("control-demo", "engimind-demo")
        index.add_chunks(chunks)
        if settings.vector_search_enabled:
            vectors = QdrantStore(
                settings.qdrant_url,
                settings.qdrant_collection,
                vector_size=settings.embedding_dimensions,
            )
            embeddings = FastEmbedProvider(settings.embedding_model)
            vectors.delete_document("control-demo", "engimind-demo")
            vectors.upsert(
                chunks,
                embeddings.embed_documents([chunk.text for chunk in chunks]),
            )
        print(f"Indexed {result.chunks_created} demo chunks into control-demo")
        return
    if args.command == "evaluate-retrieval":
        records = load_jsonl(args.dataset)
        if args.retriever == "lexical":
            metrics = evaluate_retriever(index, records, k=args.k)
        else:
            hybrid, _, _ = _build_hybrid_retriever(settings, index)
            hybrid_metrics = evaluate_retriever(hybrid, records, k=args.k)
            if args.retriever == "hybrid":
                metrics = {"hybrid": hybrid_metrics}
            else:
                metrics = {
                    "lexical": evaluate_retriever(index, records, k=args.k),
                    "hybrid": hybrid_metrics,
                }
        print(json.dumps(metrics, indent=2))
        return


if __name__ == "__main__":
    main()
