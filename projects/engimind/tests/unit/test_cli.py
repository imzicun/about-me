from pathlib import Path

import pytest

from engimind.cli import _build_hybrid_retriever, build_parser
from engimind.config import Settings


def test_cli_exposes_demo_seed_and_retrieval_evaluation():
    parser = build_parser()
    args = parser.parse_args(["seed-demo"])
    assert args.command == "seed-demo"
    evaluation = parser.parse_args(["evaluate-retrieval", "--dataset", "questions.jsonl"])
    assert evaluation.dataset == Path("questions.jsonl")


def test_evaluation_cli_accepts_lexical_hybrid_and_both_modes():
    parser = build_parser()
    for mode in ("lexical", "hybrid", "both"):
        args = parser.parse_args(["evaluate-retrieval", "--retriever", mode])
        assert args.retriever == mode


def test_hybrid_evaluation_requires_vector_search_configuration(tmp_path):
    settings = Settings(data_dir=tmp_path, vector_search_enabled=False)
    with pytest.raises(ValueError, match="Hybrid evaluation requires"):
        _build_hybrid_retriever(settings, object())
