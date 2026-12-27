# EngiMind retrieval benchmark

This bundled JSONL dataset is a **synthetic smoke test**, not a representative benchmark. It currently contains eight query records: four answerable control-theory questions and four deliberately unanswerable questions. The answerable examples point to the same demo chunk, so they do not measure coverage across a varied engineering corpus.

Each record contains:
- `id`: stable, unique query identifier.
- `question`: user-style retrieval query.
- `collection_id`: collection containing the labelled corpus.
- `expected_chunk_ids`: human-labelled relevant chunk IDs (empty for unanswerable queries).
- `answerable`: whether the indexed corpus contains enough evidence to answer the question.

## How to grow this into a credible evaluation

Do not inflate the score by adding paraphrases of the same fact or by generating labels from the retriever being evaluated. Build a separate, versioned corpus from licensed or self-authored engineering material, then:

1. Sample questions across distinct topics, document types, sections and difficulty levels (for example: control systems, circuits, signal processing, sensors, robotics and manufacturing).
2. Include answerable, partially answerable and unanswerable questions. Define the answerability policy before labelling.
3. Have a human reviewer identify all relevant supporting chunk IDs in the actual indexed corpus. Record the corpus version and document hashes.
4. Have a second reviewer independently check a subset of labels and resolve disagreements before scoring.
5. Keep a held-out test set that is not used to tune chunking, retrieval parameters or prompts.
6. Compare lexical and hybrid retrieval using the same corpus, query set, collection scope and cutoff (k). Report Recall@k and MRR, plus empty-result and unanswerable-candidate rates.
7. Evaluate generated answers separately: human-label factual support and citation support, and report abstention behaviour for unanswerable questions. Retrieval metrics alone do not establish answer correctness.
8. Report sample counts, confidence intervals where appropriate, corpus version, embedding model/version, retriever settings and known limitations.

A useful initial target is at least 100 independently written and human-labelled queries across several engineering topics, with a held-out subset. This is a planning target, not a claim that the current benchmark meets it. Increase the dataset further as the corpus and intended use expand.

## Reproducibility

Run the benchmark from the project root using the commands in the main README. The bundled IDs must match the seeded demo corpus. Record the exact Git commit and benchmark/corpus version with any reported results. Do not present smoke-test scores as evidence of production retrieval quality.
