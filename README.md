# 3R Frontend

Two pages for the 3R course: **Import** uploads a CSV to a backend; **Results** shows what comes back as a table and a barplot. Every group runs this page from a pinned tag; groups never fork or edit it.

## Code layout

| File | Job |
|---|---|
| `app.py` | Entry point: page setup and navigation only |
| `client.py` | Sends the CSV to the backend over HTTP; no Streamlit |
| `transform.py` | Finds the table and the barplot columns in the JSON; pure functions |
| `views/import_page.py` | The **Import** page |
| `views/results.py` | The **Results** page |

The pages link to each other by file path (`st.switch_page("views/results.py")`), so they never import each other.

## How it talks to the backend

- `POST {BACKEND_URL}/predict` with the CSV in the multipart field `file`.
- On success the app opens **Results**: a table of the first list of records in the JSON, a barplot of that table, and the raw JSON.
- The barplot puts the first text column on the x-axis and the first numeric column as bar height. A table without both shows no barplot, with a note.
- An error response stays on **Import** and shows its HTTP status and `detail`. A connection failure names the address it tried.
- Results live in the browser session; reloading the page clears them.

`BACKEND_URL` is the only setting. It defaults to `http://127.0.0.1:8000`; the image sets `http://backend:8000`, the backend's service name under Compose.

## Run it with the reference backend

`compose.yaml` builds both images: this frontend and the backend from a `device_analysis_demo` folder **next to** this one.

```bash
git clone https://github.com/drweihungpan-lab/3R-frontend.git
git clone https://github.com/drweihungpan-lab/device_analysis_demo.git
cd 3R-frontend
docker compose up --build
```

Open <http://localhost:8501>, upload `../device_analysis_demo/data/device_counts.csv` on **Import**, and the app opens **Results**. Ports 8000 and 8501 must be free. `Ctrl+C`, then `docker compose down`, stops both.

## Use it from a Backend repo

```yaml
services:
  frontend:
    build: https://github.com/drweihungpan-lab/3R-frontend.git#v1.0.0
    environment:
      BACKEND_URL: http://backend:8000
    ports:
      - "8501:8501"
```

## Run it locally

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-test.txt
pytest
BACKEND_URL=http://127.0.0.1:8000 streamlit run app.py
```

Use synthetic data only. Never upload real or sensitive data.
