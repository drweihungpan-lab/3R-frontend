"""Upload a CSV to a backend over HTTP and show what it returns."""

import os

import requests
import streamlit as st

ENDPOINT = "/predict"
TIMEOUT_SECONDS = 30


def backend_url() -> str:
    """Return the configured backend base address, without a trailing slash."""
    return os.environ.get("BACKEND_URL", "http://127.0.0.1:8000").strip().rstrip("/")


def send(base_url: str, name: str, content: bytes) -> tuple[bool, object]:
    """POST one CSV to the backend; return (ok, JSON body or error message)."""
    address = f"{base_url}{ENDPOINT}"
    try:
        response = requests.post(
            address, files={"file": (name, content, "text/csv")}, timeout=TIMEOUT_SECONDS
        )
    except requests.ConnectionError:
        return False, f"Could not connect to the backend at {address}. Is it running, and is BACKEND_URL right?"
    except requests.Timeout:
        return False, f"The backend at {address} did not answer within {TIMEOUT_SECONDS} seconds."
    try:
        body = response.json()
    except requests.exceptions.JSONDecodeError:
        return False, f"The backend at {address} returned HTTP {response.status_code} without JSON."
    if not response.ok:
        detail = body.get("detail", body) if isinstance(body, dict) else body
        return False, f"The backend rejected the file (HTTP {response.status_code}): {detail}"
    return True, body


def first_table(body: object) -> list | None:
    """Return the first list of records in the body, if there is one."""
    if isinstance(body, list) and body and all(isinstance(row, dict) for row in body):
        return body
    if isinstance(body, dict):
        for value in body.values():
            table = first_table(value)
            if table is not None:
                return table
    return None


def main() -> None:
    st.set_page_config(page_title="CSV upload")
    st.title("Send a CSV to the backend")
    base_url = backend_url()
    st.caption(f"Backend: {base_url}{ENDPOINT}")
    upload = st.file_uploader("CSV file", type=["csv"])
    if st.button("Send to backend", type="primary", disabled=upload is None) and upload is not None:
        with st.spinner("Waiting for the backend…"):
            ok, result = send(base_url, upload.name, upload.getvalue())
        if not ok:
            st.error(result)
            return
        table = first_table(result)
        if table is not None:
            st.dataframe(table, hide_index=True)
        with st.expander("Raw response", expanded=table is None):
            st.json(result)


if __name__ == "__main__":
    main()
