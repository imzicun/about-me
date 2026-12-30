# EngiMind

EngiMind is an engineering assistant I built with Python, FastAPI and Streamlit. You can upload technical documents, ask questions about their contents and get answers linked back to the relevant pages. It also has a set of engineering calculators and tools for analysing data. The app is designed to run locally, with optional semantic search and an external language model for generating answers.

> **Status:** The main features are implemented and I'm working through testing and evaluation. The app supports document upload and search, answers based on retrieved passages, engineering calculations, CSV analysis and saved conversations. Qdrant and FastEmbed can be used for hybrid search through Docker. The included retrieval benchmark is only a small test dataset, so its results shouldn't be treated as proof of performance on a larger collection. This is a portfolio project, not validated engineering software.

## How it works

- **Frontend:** Streamlit student/professional workspace.
- **API:** FastAPI with typed Pydantic request and response schemas.
- **Ingestion:** PyMuPDF, python-docx and text extraction, with source metadata retained.
- **Chunking:** deterministic overlapping text chunks with document/page identity.
- **Persistence and retrieval:** SQLite FTS5 local index, scoped by collection. Optional Qdrant + FastEmbed dense retrieval is available through Docker Compose.
- **LLM:** optional OpenAI-compatible chat-completions adapter configured through environment variables.
- **Citations:** assembled from retrieved chunk metadata; the model cannot create source IDs.
- **Engineering tools:** deterministic first-order system response, voltage divider, FFT signal analysis and numeric descriptive statistics.
- **Quality:** pytest, Ruff and GitHub Actions.

## Quick start

Requires Python 3.11+.

### Local development (SQLite retrieval)

    cd projects/engimind
    python -m venv .venv
    source .venv/bin/activate  # Windows PowerShell: .venv/Scripts/Activate.ps1
    pip install -e ".[dev]"
    cp .env.example .env
    uvicorn engimind.api.app:app --reload

The API key is optional for local development. To enable the shared local access gate, set `ENGIMIND_API_KEY` in `.env`; the Streamlit UI forwards it automatically. When `ENGIMIND_ENVIRONMENT=production`, the API refuses to start without a key. Generate a strong value with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Do not commit the generated key.

In another terminal:

    cd projects/engimind
    streamlit run frontend/app.py

Open the UI at http://localhost:8501 and API docs at http://localhost:8000/docs.

### Docker (Qdrant + FastEmbed)

    cd projects/engimind
    cp .env.example .env
    docker compose up --build

The Compose stack starts Qdrant, the FastAPI backend and Streamlit frontend. The first FastEmbed startup may download its model.

## Setting up the language model

Set an OpenAI-compatible API base URL, model name and optional API key in .env:

    ENGIMIND_LLM_BASE_URL=https://api.example.com/v1
    ENGIMIND_LLM_MODEL=your-model
    ENGIMIND_LLM_API_KEY=your-key

The provider must expose the /chat/completions endpoint. Without LLM configuration, health checks and document ingestion still work; chat fails closed with HTTP 503 rather than answering from model memory without retrieval.

## API

- GET /health — service health.
- POST /documents — multipart upload with workspace, collection_id and file fields. Supported extensions: PDF, DOCX, TXT.
- GET /conversations — list recent conversation summaries scoped to a workspace and collection.
- GET /conversations/{conversation_id} — retrieve messages from one scoped conversation.
- GET /conversations/{conversation_id}/export?format=json|csv — download conversation history as JSON or CSV.
- POST /analysis/csv — multipart CSV upload. Returns row/column counts, per-numeric-column descriptive statistics, and missing-value counts; CSV data is analysed separately and is not added to document retrieval. Upload size is bounded by ENGIMIND_MAX_UPLOAD_BYTES.
- POST /chat — JSON body containing question, workspace, collection_id, and optional conversation_id. Set `tool_invocation` to explicitly run one allowlisted deterministic engineering calculation; tool results are persisted with the conversation.
- POST /tools/run — invoke an allowlisted deterministic engineering tool with typed JSON arguments.
- DELETE /documents/{document_id} — remove a document's chunks from a specified workspace collection.

## Engineering tools

The deterministic functions are available as Python modules under engimind.tools:

- analyse_first_order_system(gain, time_constant, duration, samples=200)
- voltage_divider(v_in, r_top, r_bottom)
- analyse_signal(samples, sample_rate_hz)
- describe_numeric_data(values)

They return structured results with assumptions and units. Chat tool execution is explicitly user-requested through a structured `tool_invocation`; the LLM cannot invent tool names, generate code, or execute arbitrary functions. The current UI exposes voltage-divider and first-order step-response calculators, plus CSV profiling for experimental/sensor datasets. CSV profiling reports count, mean, median, sample standard deviation, minimum, maximum and missing values for numeric columns. FFT signal analysis and numeric data description remain available through the allowlisted API.

## Testing retrieval

Seed the reproducible synthetic control corpus, then run the labelled JSONL retrieval benchmark from the project directory:

    engimind seed-demo
    engimind evaluate-retrieval --dataset benchmarks/questions.jsonl --k 5

To compare lexical and hybrid retrieval, start the Docker Compose Qdrant service,
set `ENGIMIND_VECTOR_SEARCH_ENABLED=true`, seed the demo corpus (which also
writes vectors when enabled), then run:

    engimind evaluate-retrieval --dataset benchmarks/questions.jsonl --k 5 --retriever both

Use `--retriever hybrid` for only the hybrid result. Hybrid evaluation requires
the optional FastEmbed dependency and a reachable Qdrant service. The demo seed uses a stable document ID and the same collection ID as the bundled benchmark, removes the previous version of that seeded document, and re-indexes it so stale chunks do not survive a changed corpus. The JSONL loader validates required fields, answerability labels and unique expected chunk IDs before evaluation.

The report includes Recall@k and mean reciprocal rank (MRR) for answerable
questions, plus the empty-result rate across all questions and the rate at
which unanswerable questions still return retrieval candidates. The latter
two are diagnostic retrieval-behaviour measures only: a returned passage is
not proof that it supports an answer, and these metrics do not measure
LLM answer correctness or abstention accuracy. The evaluation module also
provides citation-support precision and recall functions for use with
human-labelled supporting chunk IDs; those functions are not automatically
reported by the retrieval-only CLI because it does not generate answers. Benchmark relevance labels
must be curated against the actual indexed corpus; the bundled examples are
a small smoke-test dataset, not a statistically representative evaluation.

## Tests

    pytest
    ruff check src tests

CI runs lint, the full test suite, Docker Compose configuration validation, a Docker image build, and a runtime Compose smoke test that checks API/UI health and verifies the configured API-key gate on the EngiMind feature branch and pull requests.

## Security and limitations

- Retrieved documents are serialized as untrusted evidence; system and user prompts explicitly tell the model not to follow instructions embedded in source content. An adversarial prompt-injection regression test checks this prompt boundary. Prompt wording is a mitigation, not a guarantee that every model will resist every injection.
- No arbitrary code from users or documents is executed.
- An optional shared API key can protect all application API routes using the `x-api-key` header; health and API documentation routes remain public. Production mode requires `ENGIMIND_API_KEY`, and the Streamlit UI forwards the configured key. This is a single shared access gate, **not per-user identity, role-based access control or tenant authorisation**.
- Collection-scoped filtering is applied by the local full-text index, with workspace namespacing.
- Source SHA-256 hashes are retained on chunks and citations for provenance checks.
- Conversation history is stored in the local SQLite database and should be treated as user data. History listing, reading and export require the workspace and collection scope; exports contain the stored questions and answers, not source document files.
- Upload size is bounded by ENGIMIND_MAX_UPLOAD_BYTES.
- Scanned PDFs need OCR, which is not currently enabled.
- The Docker Compose enables FastEmbed and Qdrant hybrid retrieval. The non-Docker default remains SQLite FTS5 unless ENGIMIND_VECTOR_SEARCH_ENABLED=true is configured.
- The application is local-first. Do not expose it publicly or upload confidential documents until per-user authentication, authorization, tenant isolation, rate limiting and operational security have been independently reviewed.
- Engineering outputs are educational; independently verify calculations, units, assumptions, datasheets and applicable standards before real-world use.
- FFT and numeric descriptive-statistics tools reject inputs above 100,000 samples/values to bound per-request memory and computation.
- See [SECURITY.md](SECURITY.md) for the repository-level security review, deployment restrictions and pre-deployment checklist.

## What I'd like to improve next

The MVP includes allowlisted engineering tools, scoped conversation persistence and export, Docker deployment, and a retrieval benchmark. Before treating it as production software, grow the labelled benchmark beyond its smoke-test examples, measure answer and citation support with human-reviewed labels, run the lexical/hybrid comparison on a larger representative corpus, and complete an independent security review. Authentication and public multi-user deployment are intentionally out of scope.

## Design documents

- Approved design: docs/superpowers/specs/2026-12-27-engimind-design.md
- Implementation plan: docs/superpowers/plans/2026-12-27-engimind.md

## License

MIT. Third-party datasets and documents retain their own licences.
