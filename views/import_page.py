"""Import page: pick a CSV, send it to the backend, then open Results."""

import streamlit as st

from client import ENDPOINT, backend_url, send

st.title("Import")
base_url = backend_url()
st.caption(f"Backend: {base_url}{ENDPOINT}")
upload = st.file_uploader("CSV file", type=["csv"])
if st.button("Send to backend", type="primary", disabled=upload is None) and upload is not None:
    with st.spinner("Waiting for the backend…"):
        ok, result = send(base_url, upload.name, upload.getvalue())
    if ok:
        st.session_state["result"] = result
        st.session_state["file_name"] = upload.name
        st.switch_page("views/results.py")
    else:
        st.error(result)
