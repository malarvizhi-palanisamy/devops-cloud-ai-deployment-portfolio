import streamlit as st
import requests
from config import settings

BACKEND_URL = settings.BACKEND_URL.rstrip("/")
REQUEST_TIMEOUT = 30


st.set_page_config(page_title="OTS Admin Dashboard", layout="wide")
st.title("OTS AI Assistant - Admin Dashboard")

if "token" not in st.session_state:
    st.warning("Please log in first.")
    st.stop()

if st.session_state.get("role") != "admin":
    st.error("Access denied. Admin privileges are required.")
    st.stop()

TOKEN = st.session_state.token
HEADERS = {"Authorization": f"Bearer {TOKEN}"}


def show_api_error(response):
    try:
        detail = response.json().get("detail", response.text)
    except (ValueError, AttributeError):
        detail = response.text
    st.error(f"API error ({response.status_code}): {detail}")


def load_documents():
    try:
        response = requests.get(
            f"{BACKEND_URL}/documents/",
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            return response.json()
        show_api_error(response)
    except requests.RequestException as exc:
        st.error(f"Could not connect to the backend: {exc}")
    return None


# Upload section
st.header("Upload a Manual")

uploaded_file = st.file_uploader(
    "Select a PDF or another supported document",
    type=["pdf", "docx", "xlsx", "xls", "pptx", "csv", "txt"],
)

if st.button("Upload Document", type="primary"):
    if uploaded_file is None:
        st.warning("Please select a file first.")
    else:
        try:
            with st.spinner("Uploading document..."):
                response = requests.post(
                    f"{BACKEND_URL}/documents/upload",
                    headers=HEADERS,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type or "application/octet-stream",
                        )
                    },
                    timeout=120,
                )

            if response.status_code in (200, 201):
                result = response.json()
                st.success(
                    f"Uploaded {result.get('filename', uploaded_file.name)}. "
                    f"Status: {result.get('status', 'PENDING')}"
                )
                st.rerun()
            else:
                show_api_error(response)
        except requests.RequestException as exc:
            st.error(f"Upload request failed: {exc}")


st.divider()

# Document list and approval workflow
st.header("Document Management")

if st.button("Refresh Document List"):
    st.rerun()

documents = load_documents()

if documents is not None:
    if not documents:
        st.info("No documents found.")
    else:
        total = len(documents)
        pending = sum(d.get("status") == "PENDING" for d in documents)
        approved = sum(d.get("status") == "APPROVED" for d in documents)
        rejected = sum(d.get("status") == "REJECTED" for d in documents)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Documents", total)
        c2.metric("Pending", pending)
        c3.metric("Approved", approved)
        c4.metric("Rejected", rejected)

        st.subheader("All Documents")
        st.dataframe(
            [
                {
                    "ID": d.get("id"),
                    "Filename": d.get("filename"),
                    "Status": d.get("status"),
                    "Uploaded By": d.get("uploaded_by"),
                    "Approved By": d.get("approved_by"),
                    "Active": d.get("active"),
                    "Upload Date": d.get("upload_date"),
                    "Approved Date": d.get("approved_date"),
                    "Rejection Reason": d.get("rejection_reason"),
                }
                for d in documents
            ],
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Pending Document Actions")
        pending_documents = [
            d for d in documents if d.get("status") == "PENDING"
        ]

        if not pending_documents:
            st.info("There are no pending documents.")
        else:
            for document in pending_documents:
                document_id = document["id"]
                filename = document.get("filename", "Unknown filename")

                with st.container(border=True):
                    st.write(f"**{filename}**")
                    st.caption(f"Document ID: {document_id}")

                    approve_col, reject_col = st.columns(2)

                    with approve_col:
                        if st.button(
                            "Approve and Index",
                            key=f"approve_{document_id}",
                            type="primary",
                        ):
                            try:
                                with st.spinner(
                                    f"Indexing {filename}..."
                                ):
                                    response = requests.post(
                                        f"{BACKEND_URL}/documents/approve/"
                                        f"{document_id}",
                                        headers=HEADERS,
                                        timeout=300,
                                    )

                                if response.status_code == 200:
                                    result = response.json()
                                    st.success(
                                        f"Approved: {filename}. "
                                        f"Indexed chunks: "
                                        f"{result.get('indexed_chunks', 'not reported')}"
                                    )
                                    st.rerun()
                                else:
                                    show_api_error(response)
                            except requests.RequestException as exc:
                                st.error(
                                    f"Approval/indexing request failed: {exc}"
                                )

                    with reject_col:
                        reason = st.text_input(
                            "Rejection reason",
                            key=f"reason_{document_id}",
                            placeholder="Enter a reason before rejecting",
                        )

                        if st.button(
                            "Reject Document",
                            key=f"reject_{document_id}",
                        ):
                            if not reason.strip():
                                st.warning(
                                    "Enter a rejection reason first."
                                )
                            else:
                                try:
                                    response = requests.post(
                                        f"{BACKEND_URL}/documents/reject/"
                                        f"{document_id}",
                                        headers=HEADERS,
                                        json={"reason": reason.strip()},
                                        timeout=REQUEST_TIMEOUT,
                                    )

                                    if response.status_code == 200:
                                        st.success(
                                            f"Rejected: {filename}"
                                        )
                                        st.rerun()
                                    else:
                                        show_api_error(response)
                                except requests.RequestException as exc:
                                    st.error(
                                        f"Rejection request failed: {exc}"
                                    )
