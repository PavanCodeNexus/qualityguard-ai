"""
Knowledge Base Page - Upload documents and view indexed knowledge
"""
import streamlit as st
import requests
import os
from dashboard.components.utils import api_get, inject_css, section_header, API_BASE


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">📚 Knowledge Base</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#8b949e;">Upload manufacturing documents to enhance AI assistant responses</p>',
                unsafe_allow_html=True)

    section_header("Upload Document")
    st.markdown("""
    <div class="info-box">
    Supported formats: <strong>PDF</strong>, <strong>TXT</strong>, <strong>CSV</strong><br/>
    Documents are automatically chunked, embedded, and stored in a vector database for RAG retrieval.
    </div>""", unsafe_allow_html=True)

    with st.form("upload_form"):
        uploaded_file = st.file_uploader(
            "Choose a document",
            type=["pdf", "txt", "csv"],
            help="Machine manuals, quality standards, historical reports",
        )
        description = st.text_input("Description (optional)",
                                     placeholder="e.g., ISO 9001 Quality Management Standard")
        submit = st.form_submit_button("📤 Upload & Index", type="primary", use_container_width=True)

        if submit and uploaded_file:
            with st.spinner(f"Uploading and indexing {uploaded_file.name} …"):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.read(),
                                      uploaded_file.type or "application/octet-stream")}
                    data  = {"description": description}
                    r = requests.post(f"{API_BASE}/api/documents/upload",
                                      files=files, data=data, timeout=60)
                    r.raise_for_status()
                    result = r.json()
                    st.success(
                        f"✅ {result['filename']} uploaded! "
                        f"{result['chunk_count']} chunks indexed."
                    )
                except Exception as e:
                    st.error(f"Upload failed: {e}")
        elif submit:
            st.warning("Please select a file first.")

    # Document list
    section_header("Indexed Documents")
    docs = api_get("/api/documents")
    if docs:
        if docs:
            for doc in docs:
                col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
                col1.write(f"📄 **{doc.get('original_filename', doc.get('filename'))}**")
                col2.write(doc.get("file_type", "").upper())
                col3.write(f"{doc.get('chunk_count', 0)} chunks")
                indexed = doc.get("is_indexed", False)
                col4.markdown(
                    f'<span class="badge badge-{"green" if indexed else "amber"}">{"Indexed" if indexed else "Pending"}</span>',
                    unsafe_allow_html=True,
                )
                if doc.get("description"):
                    st.caption(doc["description"])
                st.markdown('<hr style="margin:4px 0;"/>', unsafe_allow_html=True)
        else:
            st.info("No documents indexed yet. Upload documents above to enhance the AI assistant.")
    else:
        st.info("No documents indexed yet.")

    # Sample documents tip
    section_header("Sample Document Topics")
    st.markdown("""
    Consider uploading documents such as:
    - Machine operation manuals
    - ISO 9001 / ISO 9004 quality management standards
    - Historical defect analysis reports (CSV)
    - Maintenance schedules (TXT or CSV)
    - Process control procedures (PDF)
    - Material specification sheets
    """)
