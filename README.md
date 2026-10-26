# 3R Frontend

One page for the 3R course: upload a CSV, the page sends it to a backend and shows what comes back. Every group runs this page from a pinned tag; groups never fork or edit it.

## How it talks to the backend

- `POST {BACKEND_URL}/predict` with the CSV in the multipart field `file`.
- A JSON response is shown as a table (the first list of records it contains) and as raw JSON.
- An error response shows its HTTP status and `detail`. A connection failure names the address it tried.

`BACKEND_URL` is the only setting. It defaults to `http://127.0.0.1:8000`; the image sets `http://backend:8000`, the backend's service name under Compose.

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
