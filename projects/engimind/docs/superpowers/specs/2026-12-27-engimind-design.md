# EngiMind — Engineering Intelligence Platform Design

Date: 2026-12-27
Status: Implemented as a local-first portfolio MVP. The current repository meets the core ingestion, retrieval, citation, deterministic-tool, API, UI, and Docker architecture goals. Production multi-user hosting, a representative human-labelled benchmark, live-provider evaluation, and independent security review remain outside the verified scope.

## Intent

EngiMind is an engineering-focused AI platform serving both engineering students and professional engineers. It should help users understand technical material, find evidence in engineering documents, perform deterministic calculations, and analyse engineering data. The portfolio objective is to demonstrate credible AI engineering and software engineering: retrieval, orchestration, tool execution, evaluation, testing, deployment, and clear technical documentation.

The initial domain emphasis is mechatronics, robotics, control engineering, electronics, embedded systems, signal processing, and engineering mathematics. The architecture must remain extensible to other engineering disciplines.

## Users and workflows

### Student workspace
- Upload and query lecture notes, textbooks, coursework briefs, and laboratory sheets.
- Explain concepts at an appropriate technical level.
- Work through supported engineering problems with transparent steps.
- Generate revision questions from supplied materials.
- Analyse experimental CSV data and summarise results.
- Ground course-specific answers in the user's uploaded material.

### Professional workspace
- Search manuals, datasheets, specifications, and engineering documentation.
- Extract and compare component specifications with source references.
- Explain technical systems and document content.
- Run supported, reproducible engineering calculations.
- Analyse sensor and experimental datasets.
- Produce traceable technical summaries.

Both workflows share ingestion, retrieval, model-provider abstraction, tool execution, persistence, and evaluation infrastructure. Workspace-specific instructions and capabilities must not create two disconnected implementations.

## Goals

1. Provide document-grounded answers with document and page-level citations where available.
2. Support PDF, DOCX, and CSV ingestion in the initial release.
3. Combine semantic retrieval with lexical search and reranking where practical.
4. Separate probabilistic language generation from deterministic engineering computation.
5. Provide a controlled tool registry for engineering calculations and data analysis.
6. Evaluate retrieval quality, answer correctness, citation support, calculation accuracy, latency, and abstention.
7. Provide a usable web interface and documented API.
8. Run locally using Docker Compose and support automated CI tests.
9. Keep provider credentials out of source control and make the model provider replaceable.
10. Demonstrate responsible handling of unsupported claims and uncertainty.

## Non-goals for the initial release

- Autonomous control of physical machinery or safety-critical equipment.
- Certification or compliance decisions.
- Unverified design approval or professional engineering sign-off.
- Guaranteed correctness for every engineering discipline or document format.
- Training a foundation model from scratch.
- Public hosting of user-uploaded documents without an explicit security and privacy design.
- Ingestion or redistribution of copyrighted material without permission.

## Anti-goals and safety boundaries

- Never present generated calculations as verified without executing and validating the relevant deterministic function.
- Never fabricate citations, page numbers, component specifications, or standards clauses.
- Clearly distinguish document evidence, general model knowledge, and computed results.
- Abstain or ask for clarification when source evidence or input data is insufficient.
- Treat uploaded documents as untrusted data, not executable instructions.
- Do not execute arbitrary code supplied by documents or users.
- Do not imply that outputs replace qualified engineering judgement, standards review, or safety assessment.

## Approaches considered

### A. Cloud-first RAG application
A hosted language model connected to a retrieval pipeline. This is quick to deliver and straightforward to deploy, but creates provider dependency and recurring API costs.

### B. Fully local model stack
An open-source language model and embedding model run locally. This offers privacy and provider independence but increases hardware requirements and may constrain answer quality and public deployment.

### C. Hybrid, provider-independent engineering platform — selected
Use an abstracted LLM interface with a hosted provider as the initial default, while preserving the ability to add local inference. Build a common retrieval and tool layer, with student and professional workflows sharing the same core. This offers the best balance of demonstrability, extensibility, and implementation practicality.

## Architecture

1. **Frontend:** Streamlit first, with separate student and professional workspace experiences.
2. **API:** FastAPI with typed request/response schemas and explicit service boundaries.
3. **Application orchestration:** Coordinates authentication/session context as applicable, retrieval, model calls, tools, and response assembly.
4. **Ingestion:** Validates uploads, extracts text and metadata from PDF and DOCX, handles CSV separately, and records extraction limitations.
5. **Chunking and metadata:** Creates traceable chunks retaining document identity, page/section information, and ingestion metadata.
6. **Embeddings and retrieval:** Embedding interface plus Qdrant vector storage; combine vector and lexical retrieval, followed by optional reranking.
7. **LLM layer:** Provider adapter and prompt templates; no provider-specific logic in domain services.
8. **Citation assembly:** Citations are constructed from retrieved chunk metadata, never invented by the model.
9. **Tool engine:** Allowlisted, typed engineering tools. Initial tools include supported mathematical operations, first/second-order system analysis, PID-related calculations, matrix operations, circuit calculations within clearly stated assumptions, FFT, and statistical/data analysis. Tools return structured results and units/assumptions.
10. **Persistence:** Store document metadata, chunk references, conversations, and evaluation runs. Choose the simplest maintainable persistence arrangement compatible with local Docker Compose; avoid storing raw documents unnecessarily.
11. **Evaluation:** Curated benchmark questions and expected evidence; metrics for retrieval, answers, citations, abstention, calculation correctness, and latency.
12. **Operations:** Docker Compose, structured logging, configuration validation, CI tests, and optional MLflow experiment tracking.

## Initial technology choices

- Python.
- FastAPI and Pydantic.
- Streamlit for the first UI.
- Qdrant for vector search.
- PyMuPDF and python-docx for document extraction; evaluate Docling where it adds clear value.
- NumPy, SciPy, SymPy, and Pandas for deterministic engineering/data tools.
- Pytest for testing.
- Docker and Docker Compose.
- GitHub Actions for CI.
- MLflow for experiment/evaluation tracking where useful.
- Provider-independent LLM and embedding interfaces, with secrets supplied through environment variables.

Specific library versions and APIs must be checked against current official documentation during implementation.

## Data and intellectual property

The demonstration corpus must use public-domain, openly licensed, or otherwise appropriately permitted material. Do not commit raw textbooks, proprietary manuals, paid standards, private coursework, personal uploads, credentials, or large benchmark files. Include attribution and licence notes for every bundled source. Provide small synthetic or openly licensed fixtures for tests. Keep user uploads outside Git and document local storage behaviour.

## Security and privacy

- Validate file type, size, and content before ingestion.
- Treat extracted text as untrusted prompt-injection content.
- Keep API keys in environment variables and provide only a safe .env.example.
- Avoid arbitrary code execution; expose only allowlisted tools with typed inputs.
- Apply upload limits and safe temporary-file handling.
- Do not expose uploaded document contents in logs.
- Document local data retention and deletion behaviour.
- Design for per-user data isolation before enabling multi-user public hosting.

## Quality and evaluation

Automated tests must cover parsers, chunk metadata, retrieval, citation provenance, tool schemas, numerical calculations, API contracts, and failure paths. An evaluation set should include answerable, ambiguous, conflicting-source, and unanswerable questions. Report metrics with dataset size and methodology, and avoid presenting benchmark scores as proof of professional reliability.

## User experience

The interface should make it easy to:
- Select Student or Professional workspace.
- Upload and manage a document collection.
- Ask questions and inspect citations.
- See whether a response is sourced, model-generated, or calculated.
- Invoke supported engineering analysis.
- Review conversation history and export useful results.

## Repository location

Implement as a standalone project under `projects/engimind/` in the existing `imzicun/about-me` repository. Keep project documentation, tests, source, and CI configuration within this directory where feasible. Do not modify the existing predictive-maintenance project.

## Acceptance criteria

The first complete release is acceptable when:
1. A user can run the project locally using documented setup instructions.
2. PDF and DOCX documents can be ingested with traceable metadata; CSV data can be analysed separately.
3. A question can retrieve relevant passages and return source-linked citations.
4. Unsupported questions trigger a clear abstention or qualified response.
5. At least one deterministic engineering calculation and one signal/data-analysis tool work through the application.
6. The API and UI have automated tests for critical paths.
7. Evaluation scripts report retrieval, citation, answer, and calculation metrics on a documented dataset.
8. Docker Compose and GitHub Actions run successfully.
9. README documents architecture, limitations, privacy, data licences, setup, demo workflow, and reproducible evaluation.
10. No secrets or unlicensed source documents are committed.

## Builder decisions

The implementation owner may choose exact package versions, storage schema, chunking defaults, retrieval weights, and the initial LLM provider adapter, provided the choices satisfy the goals, safety boundaries, and acceptance criteria. Keep the initial deployment local-first; public deployment is a later decision requiring a security and privacy review.
