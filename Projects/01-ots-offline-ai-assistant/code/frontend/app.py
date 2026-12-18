import streamlit as st
import requests
from config import settings

BACKEND_URL = settings.BACKEND_URL.rstrip("/")

st.set_page_config(
    page_title="OTS AI Assistant",
    page_icon="OTS",
    layout="centered",
)

st.title("OTS AI Assistant")
st.caption("Local Operations Training Simulator Assistant")

# If already authenticated, offer the correct dashboard.
if st.session_state.get("token"):
    username = st.session_state.get("username", "")
    role = st.session_state.get("role", "")

    st.success(f"Logged in as {username} ({role})")

    if role == "admin":
        if st.button("Open Admin Dashboard", type="primary"):
            st.switch_page("pages/admin.py")
    else:
        if st.button("Open AI Assistant", type="primary"):
            st.switch_page("pages/user.py")

    if st.button("Log out"):
        for key in ("token", "role", "username"):
            st.session_state.pop(key, None)
        st.rerun()

    st.stop()

# Login form
with st.form("login_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    submitted = st.form_submit_button("Login", type="primary")

if submitted:
    if not username.strip() or not password:
        st.error("Enter both your username and password.")
    else:
        try:
            response = requests.post(
                f"{BACKEND_URL}/auth/login",
                data={
                    "username": username.strip(),
                    "password": password,
                },
                timeout=30,
            )

            if response.status_code == 200:
                result = response.json()

                st.session_state["token"] = result["access_token"]
                st.session_state["role"] = result["role"]
                st.session_state["username"] = result.get(
                    "username", username.strip()
                )

                st.rerun()
            else:
                try:
                    detail = response.json().get("detail", "")
                except ValueError:
                    detail = ""

                if response.status_code == 401:
                    st.error(
                        "Login failed. Check your username and password."
                    )
                else:
                    st.error(
                        f"Login request failed (HTTP "
                        f"{response.status_code}). {detail}"
                    )

        except requests.RequestException:
            st.error(
                "Cannot connect to the backend. "
                "Check that the backend container is running "
                "and BACKEND_URL is configured correctly."
            )
