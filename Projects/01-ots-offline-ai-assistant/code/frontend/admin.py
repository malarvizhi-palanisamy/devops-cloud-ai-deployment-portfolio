import streamlit as st
import requests



st.title(
"Admin Document Upload"
)



file=st.file_uploader(
"Upload Manual"
)



if st.button("Upload"):


    response=requests.post(

    "http://localhost:8000/upload",

    files={
    "file":file
    }

    )


    st.success(
    "Uploaded"
    )
