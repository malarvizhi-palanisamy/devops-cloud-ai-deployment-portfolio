
import streamlit as st
import requests
from config import settings


BACKEND_URL = settings.BACKEND_URL.rstrip("/")

st.title("OTS AI Assistant")
st.caption("Local Operations Training Simulator Assistant")


# Check authentication
if "token" not in st.session_state:
    st.warning("Please login first.")
    st.stop()


# Initialize conversation history
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []


# Display previous messages
for message in st.session_state["chat_history"]:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Display sources when available
        sources = message.get("sources", [])

        if sources:
            with st.expander("View sources"):

                filenames = sorted({
                    source.get("filename")
                    for source in sources
                    if source.get("filename")
                })

                for filename in filenames:

                    st.markdown(f"**📄 {filename}**")

                    pages = sorted({
                    source.get("page_number")
                    for source in sources
                    if source.get("filename") == filename
                    and source.get("page_number") is not None
                })

                if pages:
                    st.caption(
                        "Pages: " + ", ".join(map(str, pages))
                    )

# Chat input
question = st.chat_input("Ask your OTS question...")


if question:

    # Save and display the user's question
    st.session_state["chat_history"].append({
        "role": "user",
        "content": question
    })

    # Display loading indicator while processing
    with st.spinner(
        "Searching approved manuals and generating your answer..."
    ):

        try:
            response = requests.post(
                f"{BACKEND_URL}/chat",
                headers={
                    "Authorization": (
                        f"Bearer {st.session_state['token']}"
                    )
                },
                json={
                    "question": question
                },
                timeout=180
            )

            if response.status_code == 200:

                result = response.json()

                answer = result.get(
                    "answer",
                    "The assistant returned an empty response."
                )

                sources = result.get("sources", [])

            else:

                try:
                    detail = response.json().get(
                        "detail",
                        "Unknown backend error"
                    )
                except ValueError:
                    detail = response.text

                answer = (
                    f"Chat request failed "
                    f"(HTTP {response.status_code}): {detail}"
                )

                sources = []

        except requests.Timeout:

            answer = (
                "The request took too long. "
                "Please try again."
            )

            sources = []

        except requests.RequestException as error:

            answer = (
                "Cannot connect to the backend. "
                "Please check whether the backend is running."
            )

            sources = []

    # Save assistant response
    st.session_state["chat_history"].append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })

    # Refresh the page to display the complete conversation
    st.rerun()
