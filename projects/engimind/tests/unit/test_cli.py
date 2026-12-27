from pathlib import Path

from engimind.cli import build_parser


def test_cli_exposes_demo_seed_and_retrieval_evaluation():
    parser = build_parser()
    args = parser.parse_args(["seed-demo"])
    assert args.command == "seed-demo"
    evaluation = parser.parse_args(["evaluate-retrieval", "--dataset", "questions.jsonl"])
    assert evaluation.dataset == Path("questions.jsonl")
