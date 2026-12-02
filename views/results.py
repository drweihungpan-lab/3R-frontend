"""Results page: show the backend's answer as a table, a barplot, and raw JSON."""

import streamlit as st

from transform import chart_columns, first_table

st.title("Results")
if "result" not in st.session_state:
    st.info("Upload a CSV on the Import page first.")
    st.page_link("views/import_page.py", label="Go to Import", icon=":material/upload_file:")
    st.stop()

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
