# Evaluation methodology

The starter benchmark uses JSONL records with a question, collection ID, relevant chunk IDs and answerability label.

Current implemented retrieval metrics:
- Recall@k: fraction of known relevant chunks retrieved in the top k.
- Mean reciprocal rank: reciprocal rank of the first relevant retrieved chunk.
- Citation precision: proportion of citations that reference retrieved chunks.

The benchmark file currently contains only two illustrative examples and no complete licensed corpus. Do not report these as meaningful performance scores. A credible evaluation requires a larger curated dataset, multiple questions per engineering topic, independent relevance labels, unanswerable/conflicting cases, and versioned source documents.

Future answer-level evaluation should separately measure factual correctness, citation entailment/support, abstention quality, latency, and deterministic calculation accuracy.
