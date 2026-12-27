# EngiMind security review

**Review type:** repository-level design and code review  
**Scope:** the portfolio MVP on `feature/engimind`  
**Date:** 2026-12-27  
**Status:** local-development safeguards reviewed; not an independent penetration test or production security certification.

## Executive assessment

EngiMind has useful baseline controls: bounded upload reads, extension and content checks for supported document formats, collection-scoped retrieval and conversation access, allowlisted deterministic tools, no model-only fallback when retrieval is unavailable, and spreadsheet-formula neutralisation for CSV exports.

**The application is not safe for public or multi-user deployment yet.** Workspace and collection identifiers are organisational scopes, not authentication or authorisation. Anyone who can reach the API can submit requests and can access data if they know or can guess the relevant scope identifiers. Do not expose the API, Streamlit interface, or unauthenticated Qdrant service to an untrusted network.

## Findings and required controls

| Area | Current behaviour | Assessment / next control |
|---|---|---|
| Authentication and authorisation | Optional shared API key on application routes, constant-time comparison, and a production-startup guard. Workspace and collection values still do not prove ownership. | The key is a single shared gate, not user identity or per-collection authorisation. Add per-user identities and server-side permissions before any multi-user deployment. |
| Network exposure | Docker Compose now binds the published API, UI and Qdrant ports to 127.0.0.1 by default; processes still bind to all interfaces inside their containers. | This reduces accidental LAN exposure on the Docker host. Do not change the host bindings to 0.0.0.0 or place the stack behind a public proxy without authentication and network controls. |
| Upload handling | API reads at most the configured limit plus one byte, checks extensions, and validates PDF/DOCX content. | Good baseline. Keep limits configured; consider decompression-ratio, page-count and extracted-text limits for hostile documents. |
| Document parsing | PyMuPDF and python-docx parse user-provided files. | Parser libraries expand the attack surface. Keep dependencies patched; process untrusted files in a constrained environment for any shared deployment. |
| Prompt injection | Retrieved passages are treated as untrusted evidence and a regression test checks the prompt boundary. | Prompt instructions are not a security boundary. Never allow retrieved text to select tools, access secrets, or override application policy. Add model/provider-specific adversarial evaluations. |
| Tool execution | Only explicitly invoked registered tools run; arbitrary Python execution is not exposed. | Positive control. Keep tool schemas strict and add a new tool only with bounded inputs and tests. |
| Data isolation | SQLite and Qdrant retrieval and conversation lookups apply workspace/collection filters. | This is data partitioning, not user authorisation. Add negative cross-tenant tests once identity exists. |
| Secrets | LLM key is represented as a secret setting and `.env` is ignored. | Never commit `.env`, credentials, real user documents, or production data. Rotate any accidentally exposed key. |
| CSV export | Formula-like question and answer values are prefixed before CSV output. | Positive control. Keep regression tests for `=`, `+`, `-`, `@`, tab and carriage-return prefixes. |
| Errors | Chat returns generic service errors and logs server-side exceptions. | Avoid returning exception text or secrets to clients. Review logs before using real user data. |
| Dependencies and images | Dependencies use version ranges; Docker base and Qdrant images use floating tags. | Pin and regularly update dependencies and image digests for repeatable, controlled deployments. Run a dependency vulnerability scanner in CI. |
| Data lifecycle | Conversation history persists in SQLite; document deletion removes indexed chunks. | Define retention, backup, restore and secure deletion policies before handling sensitive information. Backups may retain deleted data. |

## Verification checklist

The CI workflow verifies Ruff, pytest, Docker Compose configuration and Docker image construction, and includes a runtime smoke test for the API and Streamlit services. A successful CI run does not establish that the application is penetration-tested or that external services are correctly configured.

Before any shared deployment:

- [ ] Replace the shared API key with authenticated user identities and enforce per-user collection permissions on every document, chat, history and export endpoint.
- [ ] Bind published services to localhost or put them behind a properly configured authenticated reverse proxy.
- [ ] Do not expose Qdrant directly; restrict its network and administrative access.
- [ ] Add document parser resource limits (including decompressed DOCX size, page count and extracted text).
- [ ] Add rate limits and request/concurrency limits.
- [ ] Pin dependencies and container image digests; add automated vulnerability scanning.
- [ ] Define encryption, backup, retention and deletion procedures.
- [ ] Run adversarial prompt-injection and cross-tenant access tests with the actual configured model and deployment topology.
- [ ] Validate the application with representative, consented test documents and monitor operational logs.

## Intended use

EngiMind is a local-first educational portfolio project. Do not upload confidential, regulated, or otherwise sensitive documents. Engineering calculations and retrieved information must be independently checked before use in real equipment or safety-critical decisions.
