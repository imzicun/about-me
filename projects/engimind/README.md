# EngiMind — Engineering Intelligence Platform

EngiMind is an engineering-focused AI assistant for students and professionals. It is designed to ground explanations in technical documents, cite the source material, and use deterministic tools for engineering calculations rather than asking a language model to invent numerical results.

> **Status:** Early development. The repository currently contains the initial domain foundation and deterministic engineering utilities. Document ingestion, retrieval, model integration, full workspaces, and deployment are being built in stages. Do not treat this project as validated engineering software.

## Initial capabilities
- Typed student/professional workspace and chat schemas.
- Configurable application settings with environment-variable support.
- Traceable word-based document chunking.
- Deterministic first-order system step response.
- Ideal unloaded voltage-divider calculation.
- FastAPI health endpoint.

## Planned capabilities
- PDF/DOCX ingestion and CSV profiling.
- Hybrid lexical/vector retrieval with Qdrant.
- Source-grounded answers and page-level citations.
- Provider-independent LLM integration.
- Engineering analysis tools for control, circuits, and signal processing.
- Student and professional Streamlit workspaces.
- Evaluation benchmarks, Docker Compose, and GitHub Actions.

## Quick start

Requires Python 3.11 or newer.

```bash
cd projects/engimind
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev,embeddings]"
cp .env.example .env
uvicorn engimind.api.app:app --reload
```

Open the interactive API documentation at http://127.0.0.1:8000/docs.

Run tests:

```bash
pytest
ruff check src tests
```

## Configuration
All settings use the `ENGIMIND_` prefix. See [.env.example](.env.example). LLM credentials are optional for the health endpoint and must never be committed.

## Engineering and safety limitations
- The calculations are educational utilities with explicit idealised assumptions, not professional design sign-off.
- The first-order model assumes a continuous-time linear system and a unit-step input.
- The voltage divider assumes ideal resistors and no output load.
- Uploaded documents will be treated as untrusted input. Future retrieval prompts must not treat document text as instructions.
- The initial demonstration corpus must contain only public-domain, openly licensed, or otherwise permitted material.

## Architecture and development
See [approved design](docs/superpowers/specs/2026-12-27-engimind-design.md) and [implementation plan](docs/superpowers/plans/2026-12-27-engimind.md).

## License
MIT. Third-party datasets and documents retain their own licences.
