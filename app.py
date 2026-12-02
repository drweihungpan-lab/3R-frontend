"""Upload a CSV to a backend over HTTP; show the answer as a table and a barplot."""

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


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def chart_columns(rows: list) -> tuple[str, str] | None:
    """Return (label column, value column) for a barplot, or None.

    The label column is the first column whose values are all text; the
    value column is the first whose values are all numbers.
    """
    columns = list(rows[0]) if rows else []
    label = next((c for c in columns if all(isinstance(r.get(c), str) for r in rows)), None)
    value = next((c for c in columns if all(_is_number(r.get(c)) for r in rows)), None)
    if label is None or value is None:
        return None
    return label, value


def import_page() -> None:
    st.title("Import")
    base_url = backend_url()
    st.caption(f"Backend: {base_url}{ENDPOINT}")
    upload = st.file_uploader("CSV file", type=["csv"])
    if st.button("Send to backend", type="primary", disabled=upload is None) and upload is not None:
        with st.spinner("Waiting for the backend…"):
            ok, result = send(base_url, upload.name, upload.getvalue())
        if not ok:
            st.error(result)
            return
        st.session_state["result"] = result
        st.session_state["file_name"] = upload.name
        st.switch_page(RESULTS)


def results_page() -> None:
    st.title("Results")
    if "result" not in st.session_state:
        st.info("Upload a CSV on the Import page first.")
        st.page_link(IMPORT, label="Go to Import", icon=":material/upload_file:")
        return
    result = st.session_state["result"]
    st.caption(f"File: {st.session_state['file_name']}")
    table = first_table(result)
    if table is not None:
        st.dataframe(table, hide_index=True)
        columns = chart_columns(table)
        if columns is None:
            st.caption("No barplot: the table needs one text column and one numeric column.")
        else:
            label, value = columns
            st.bar_chart(table, x=label, y=value)
    with st.expander("Raw response", expanded=table is None):
        st.json(result)


IMPORT = st.Page(import_page, title="Import", icon=":material/upload_file:", url_path="import", default=True)
RESULTS = st.Page(results_page, title="Results", icon=":material/bar_chart:", url_path="results")


def main() -> None:
    st.set_page_config(page_title="CSV upload")
    st.navigation([IMPORT, RESULTS]).run()


if __name__ == "__main__":
    main()
