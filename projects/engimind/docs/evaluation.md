# Evaluation methodology

The bundled synthetic benchmark currently contains eight JSONL query records: four answerable questions and four unanswerable questions. The four answerable examples all target the same demonstration chunk. It is a pipeline smoke test, not a representative measure of engineering retrieval quality.

## Implemented retrieval metrics

- **Recall@k:** fraction of human-labelled relevant chunks retrieved in the top k.
- **Mean reciprocal rank (MRR):** reciprocal rank of the first relevant retrieved chunk.
- **Empty-result rate:** fraction of all queries for which the retriever returns no candidates.
- **Unanswerable-candidate rate:** fraction of labelled unanswerable queries for which the retriever nevertheless returns candidates. This is diagnostic only; candidate presence does not mean an answer is supported.
- **Citation-support precision and recall helpers:** compare generated citation chunk IDs with human-labelled supporting chunk IDs. These helpers require answer-level labels and are not automatically emitted by the retrieval-only CLI.

## Current limitations

The bundled dataset is synthetic and small, and all answerable examples refer to one demo chunk. Its scores must not be reported as evidence of production performance. Retrieval metrics do not measure whether an LLM's generated answer is factually correct, whether its citations entail the claims, or whether it abstains appropriately.

## Recommended evaluation design

A credible evaluation requires a larger curated dataset, multiple independently written questions per engineering topic, licensed or self-authored versioned source documents, human-labelled relevant chunk IDs, and answerable, partially answerable, conflicting and unanswerable cases. Keep a held-out set that is not used to tune retrieval parameters or prompts. Have a second reviewer independently check a subset of relevance labels and record disagreements.

Report dataset and corpus versions, query counts, answerability breakdown, retriever settings, embedding model/version, Recall@k and MRR, empty-result rate, and unanswerable-candidate rate. Compare lexical and hybrid retrieval using the same corpus, query set and k.

Future answer-level evaluation should separately measure factual correctness, citation entailment/support, abstention quality, latency and deterministic calculation accuracy. Use human-reviewed labels and report sample counts and confidence intervals where appropriate. See [the benchmark expansion protocol](../benchmarks/README.md).
