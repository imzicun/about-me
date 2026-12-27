import os

import httpx
import streamlit as st

API_URL = os.getenv("ENGIMIND_API_URL", "http://localhost:8000")
API_KEY = os.getenv("ENGIMIND_API_KEY", "")
API_HEADERS = {"x-api-key": API_KEY} if API_KEY else {}


def api_get(url: str, **kwargs):
    kwargs.setdefault("headers", API_HEADERS)
    return httpx.get(url, **kwargs)


def api_post(url: str, **kwargs):
    kwargs.setdefault("headers", API_HEADERS)
    return httpx.post(url, **kwargs)


def api_delete(url: str, **kwargs):
    kwargs.setdefault("headers", API_HEADERS)
    return httpx.delete(url, **kwargs)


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

with st.expander("Analyse engineering CSV data"):
    csv_upload = st.file_uploader(
        "Upload sensor or experiment data",
        type=["csv"],
        key="csv-analysis-upload",
        help="CSV is analysed separately and is not added to the document retrieval index.",
    )
    if st.button("Profile CSV data", disabled=csv_upload is None):
        try:
            response = httpx.post(
                f"{API_URL}/analysis/csv",
                files={
                    "file": (
                        csv_upload.name,
                        csv_upload.getvalue(),
                        csv_upload.type or "text/csv",
                    )
                },
                timeout=30,
            )
            response.raise_for_status()
            profile = response.json()
            st.success(
                f"Analysed {profile['row_count']} rows across "
                f"{len(profile['columns'])} columns."
            )
            st.write("Numeric channel statistics")
            if profile["numeric_columns"]:
                st.dataframe(profile["numeric_columns"], use_container_width=True)
            else:
                st.info("No numeric columns were detected.")
            st.write("Missing values by column")
            st.json(profile["missing_values"])
        except httpx.HTTPStatusError as exc:
            st.error(exc.response.text)
        except httpx.HTTPError as exc:
            st.error(f"CSV analysis failed: {exc}")


with st.sidebar.expander("Conversation history"):
    history_items = []
    try:
        history_response = httpx.get(
            f"{API_URL}/conversations",
            params={"workspace": workspace, "collection_id": collection_id, "limit": 50},
            timeout=15,
        )
        history_response.raise_for_status()
        history_items = history_response.json().get("conversations", [])
    except httpx.HTTPError as exc:
        st.error(f"Could not load conversation history: {exc}")

    if history_items:
        selected_history_id = st.selectbox(
            "Saved conversations",
            options=[item["conversation_id"] for item in history_items],
            format_func=lambda identifier: next(
                (
                    f"{item['last_question'][:65]} · {item['message_count']} messages"
                    for item in history_items
                    if item["conversation_id"] == identifier
                ),
                identifier,
            ),
            key="engimind-history-selection",
        )
        if st.button("Load conversation", key="load-engimind-history"):
            st.session_state.engimind_view_history_id = selected_history_id
    else:
        st.caption("No saved conversations in this collection yet.")

if st.session_state.get("engimind_view_history_id"):
    history_id = st.session_state.engimind_view_history_id
    with st.expander("Saved conversation", expanded=True):
        try:
            detail_response = httpx.get(
                f"{API_URL}/conversations/{history_id}",
                params={"workspace": workspace, "collection_id": collection_id},
                timeout=15,
            )
            detail_response.raise_for_status()
            history_messages = detail_response.json()["messages"]
            for message in history_messages:
                st.markdown(f"**You:** {message['question']}")
                st.markdown(message["response"]["answer"])
                st.caption(message["created_at"])
                st.divider()

            export_format = st.selectbox(
                "Export format",
                ["json", "csv"],
                key="engimind-export-format",
            )
            export_response = httpx.get(
                f"{API_URL}/conversations/{history_id}/export",
                params={
                    "workspace": workspace,
                    "collection_id": collection_id,
                    "format": export_format,
                },
                timeout=15,
            )
            export_response.raise_for_status()
            st.download_button(
                "Download conversation",
                data=export_response.content,
                file_name=f"engimind-{history_id}.{export_format}",
                mime="application/json" if export_format == "json" else "text/csv",
            )
        except httpx.HTTPError as exc:
            st.error(f"Could not load or export conversation: {exc}")

st.header(f"{workspace_label} workspace")
st.write(
    "Ask questions about your indexed engineering material. "
    "Answers are grounded in retrieved source passages; unsupported questions abstain."
)

with st.expander("Deterministic engineering calculators"):
    calculator = st.selectbox(
        "Calculation",
        ["Voltage divider", "First-order step response"],
    )
    with st.form("engineering-calculator"):
        if calculator == "Voltage divider":
            input_voltage = st.number_input("Input voltage (V)", value=12.0, min_value=-1e6)
            top_resistance = st.number_input("Top resistance (ohm)", value=1000.0, min_value=0.000001)
            bottom_resistance = st.number_input(
                "Bottom resistance (ohm)", value=1000.0, min_value=0.000001
            )
            tool_name = "voltage_divider"
            arguments = {
                "v_in": input_voltage,
                "r_top": top_resistance,
                "r_bottom": bottom_resistance,
            }
        else:
            gain = st.number_input("System gain", value=1.0)
            time_constant = st.number_input(
                "Time constant (s)", value=1.0, min_value=0.000001
            )
            duration = st.number_input("Simulation duration (s)", value=5.0, min_value=0.000001)
            samples = st.number_input(
                "Number of samples", value=200, min_value=2, max_value=5000, step=1
            )
            tool_name = "first_order_step_response"
            arguments = {
                "gain": gain,
                "time_constant": time_constant,
                "duration": duration,
                "samples": samples,
            }
        calculate = st.form_submit_button("Run calculation")
    if calculate:
        try:
            response = httpx.post(
                f"{API_URL}/chat",
                json={
                    "question": f"Run the {calculator.lower()} calculation.",
                    "workspace": workspace,
                    "collection_id": collection_id,
                    "conversation_id": st.session_state.engimind_conversation_id,
                    "tool_invocation": {"tool_name": tool_name, "arguments": arguments},
                },
                timeout=30,
            )
            response.raise_for_status()
            result = response.json()
            st.session_state.engimind_conversation_id = result.get("conversation_id")
            st.markdown(result["answer"])
            st.caption(f"Trace: {result['trace_id']}")
        except httpx.HTTPStatusError as exc:
            st.error(exc.response.text)
        except httpx.HTTPError as exc:
            st.error(f"Could not reach EngiMind API: {exc}")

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
