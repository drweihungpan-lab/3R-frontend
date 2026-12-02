"""Check the upload against a stub backend running on a local port."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from app import first_table, send

DEVICES = {"devices": [{"device_id": "DEV-A", "limit_date": "2026-06-30"}]}


class StubBackend(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path != "/predict" or b'name="file"' not in body:
            self._reply(404, {"detail": "Not Found"})
        elif b"daily_count" not in body:
            self._reply(422, {"detail": "upload.csv is missing the column daily_count"})
        else:
            self._reply(200, DEVICES)

    def _reply(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def stub_url():
    server = HTTPServer(("127.0.0.1", 0), StubBackend)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_upload_returns_the_backend_response(stub_url):
    ok, body = send(stub_url, "device_counts.csv", b"device_id,date,daily_count\n")
    assert ok
    assert first_table(body) == DEVICES["devices"]


def test_rejected_upload_shows_the_backend_detail(stub_url):
    ok, message = send(stub_url, "upload.csv", b"device_id,date\n")
    assert not ok
    assert "HTTP 422" in message and "daily_count" in message


def test_wrong_port_names_the_address():
    ok, message = send("http://127.0.0.1:9", "upload.csv", b"x\n")
    assert not ok
    assert "Could not connect to the backend at http://127.0.0.1:9/predict" in message


def test_backend_url_comes_from_one_variable(monkeypatch):
    from app import backend_url

    monkeypatch.setenv("BACKEND_URL", "http://backend:8000/")
    assert backend_url() == "http://backend:8000"


def test_barplot_uses_first_text_and_first_numeric_column():
    from app import chart_columns

    rows = [
        {"device_id": "DEV-A", "mean_daily_count": 174.0, "nonzero_days": 9},
        {"device_id": "DEV-B", "mean_daily_count": 209.94, "nonzero_days": 10},
    ]
    assert chart_columns(rows) == ("device_id", "mean_daily_count")


def test_no_barplot_without_a_numeric_column():
    from app import chart_columns

    assert chart_columns(DEVICES["devices"]) is None


def test_true_and_false_are_not_bar_heights():
    from app import chart_columns

    assert chart_columns([{"device_id": "DEV-A", "ok": True}]) is None
