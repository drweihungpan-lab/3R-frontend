"""Entry point: register the pages and run the one the browser asked for.

Layout:
    app.py        this file — page setup and navigation only
    client.py     talks to the backend over HTTP
    transform.py  turns the backend's JSON into a table and chart columns
    views/        one script per page
"""

import streamlit as st

st.set_page_config(page_title="CSV upload")
st.navigation(
    [
        st.Page("views/import_page.py", title="Import", icon=":material/upload_file:", url_path="import", default=True),
        st.Page("views/results.py", title="Results", icon=":material/bar_chart:", url_path="results"),
    ]
).run()
