import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="Knowledge Assistant", page_icon="📚", layout="centered")
st.title("📚 Knowledge Assistant")
st.caption("Upload your documents, then ask questions about their content.")

def api(method, path, **kwargs):
    try:
        response = requests.request(method, API_URL + path, timeout=60, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Could not reach the backend: {exc}")
        return None

with st.container(border=True):
    st.subheader("1. Upload documents")
    files = st.file_uploader(
        "Choose PDF or DOCX files",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        help="Your files are indexed locally so the assistant can search their content.",
    )
    if files and st.button("Upload documents", type="primary", use_container_width=True):
        with st.spinner("Uploading and indexing documents…"):
            result = api(
                "POST",
                "/documents/upload",
                files=[("files", (file.name, file.getvalue(), file.type)) for file in files],
            )
        if result:
            for item in result["results"]:
                if item["status"] == "indexed":
                    st.success(f"{item['filename']} is ready · {item['chunks']} searchable sections")
                elif item["status"] == "duplicate":
                    st.info(f"{item['filename']} was already uploaded.")
                else:
                    st.error(f"{item['filename']}: {item.get('error', 'Upload failed.')}")

documents = api("GET", "/documents") or []
if documents:
    with st.expander(f"Indexed documents ({len(documents)})", expanded=False):
        for document in documents:
            st.write(f"• {document['filename']} · {document.get('chunks', 0)} sections")

if documents:
    st.divider()
    st.subheader("2. Ask your documents")
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if st.session_state.messages and st.button("Clear chat", key="clear_chat"):
        st.session_state.messages = []
        st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander("Sources"):
                    for source in message["sources"]:
                        st.markdown(f"**{source['document']}**")
                        st.caption(source["excerpt"])

    question = st.chat_input("Ask a question about your documents…")
    if question:
        history = st.session_state.messages[-12:]
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Searching your documents…"):
                result = api("POST", "/chat", json={"question": question, "history": history})
            if result:
                st.markdown(result["answer"])
                if result["sources"]:
                    with st.expander("Sources"):
                        for source in result["sources"]:
                            st.markdown(f"**{source['document']}**")
                            st.caption(source["excerpt"])
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                })
else:
    st.info("Upload at least one document to start chatting.")
