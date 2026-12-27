import os

import httpx
import streamlit as st

API_URL = os.getenv("ENGIMIND_API_URL", "http://localhost:8000")

st.set_page_config(page_title="EngiMind", page_icon="⚙️", layout="wide")
st.title("⚙️ EngiMind")
st.caption("Evidence-grounded engineering intelligence")

workspace_label = st.sidebar.radio("Workspace", ["Student", "Professional"])
workspace = workspace_label.lower()
collection_id = st.sidebar.text_input(
    "Document collection",
    value="demo-control",
    help="Use the same collection name when uploading and asking questions.",
)
st.sidebar.markdown("---")
st.sidebar.caption("Local-first engineering assistant")

if "engimind_documents" not in st.session_state:
    st.session_state.engimind_documents = []
if "engimind_conversation_id" not in st.session_state:
    st.session_state.engimind_conversation_id = None

with st.sidebar.expander("Upload engineering documents", expanded=True):
    uploaded = st.file_uploader("PDF, DOCX or TXT", type=["pdf", "docx", "txt"])
    if st.button("Index document", disabled=uploaded is None):
        try:
            response = httpx.post(
                f"{API_URL}/documents",
                data={"workspace": workspace, "collection_id": collection_id},
                files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
                timeout=60,
            )
            response.raise_for_status()
            result = response.json()
            st.session_state.engimind_documents.append(
                {
                    "document_id": result["document"]["document_id"],
                    "filename": result["document"]["filename"],
                    "workspace": workspace,
                    "collection_id": collection_id,
                }
            )
            st.success(f"Indexed {result['chunks_created']} text chunks.")
            for warning in result.get("warnings", []):
                st.warning(warning)
        except httpx.HTTPError as exc:
            st.error(f"Document indexing failed: {exc}")

with st.sidebar.expander("This session's documents"):
    visible_documents = [
        item
        for item in st.session_state.engimind_documents
        if item["workspace"] == workspace and item["collection_id"] == collection_id
    ]
    for document in visible_documents:
        st.write(document["filename"])
        if st.button("Remove", key=f"delete-{document['document_id']}"):
            try:
                response = httpx.delete(
                    f"{API_URL}/documents/{document['document_id']}",
                    params={
                        "workspace": document["workspace"],
                        "collection_id": document["collection_id"],
                    },
                    timeout=20,
                )
                response.raise_for_status()
                st.session_state.engimind_documents = [
                    item
                    for item in st.session_state.engimind_documents
                    if item["document_id"] != document["document_id"]
                ]
                st.rerun()
            except httpx.HTTPError as exc:
                st.error(f"Document deletion failed: {exc}")

st.header(f"{workspace_label} workspace")
st.write(
    "Ask questions about your indexed engineering material. "
    "Answers are grounded in retrieved source passages; unsupported questions abstain."
)
question = st.text_area(
    "Engineering question",
    placeholder="e.g. How does proportional gain affect steady-state error?",
    height=110,
)
if st.button("Ask EngiMind", type="primary", disabled=not question.strip()):
    try:
        response = httpx.post(
            f"{API_URL}/chat",
            json={
                "question": question,
                "workspace": workspace,
                "collection_id": collection_id,
                "conversation_id": st.session_state.engimind_conversation_id,
            },
            timeout=90,
        )
        response.raise_for_status()
        result = response.json()
        st.session_state.engimind_conversation_id = result.get("conversation_id")
        st.markdown(result["answer"])
        st.caption(f"Answer status: {result['answer_status']} · Trace: {result['trace_id']}")
        if result.get("citations"):
            st.subheader("Sources")
            for citation in result["citations"]:
                location = (
                    f" · page {citation['page_number']}"
                    if citation.get("page_number") is not None
                    else ""
                )
                with st.expander(f"{citation['filename']}{location}"):
                    st.write(citation["quoted_text"])
                    st.caption(
                        f"Document: {citation['document_id']} · Chunk: {citation['chunk_id']}"
                    )
                    if citation.get("source_sha256"):
                        st.code(f"SHA-256: {citation['source_sha256']}")
    except httpx.HTTPStatusError as exc:
        st.error(exc.response.text)
    except httpx.HTTPError as exc:
        st.error(f"Could not reach EngiMind API: {exc}")

st.divider()
st.caption(
    "Educational tool only. Verify calculations, source material, units and assumptions "
    "before using results in real engineering work."
)
