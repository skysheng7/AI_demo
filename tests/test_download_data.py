"""Tests for src/download_data.py.

The tests never touch the internet: `requests.get` is replaced by a fake
that returns bytes we choose, so the tests are fast and always give the
same result.
"""

import hashlib
import io
import zipfile

import pytest
import requests

from src import download_data
from src.download_data import download_file


class FakeResponse:
    def __init__(self, content, status_code=200):
        self.content = content
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error")


def fake_get(content, status_code=200):
    return lambda url, timeout: FakeResponse(content, status_code)


def make_zip(files):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    return buffer.getvalue()


# Normal case 1: a plain file is saved exactly as downloaded
def test_saves_downloaded_bytes(tmp_path, monkeypatch):
    monkeypatch.setattr(download_data.requests, "get", fake_get(b"a,b\n1,2\n"))
    output = download_file("https://example.com/x.csv", tmp_path / "x.csv")
    assert output.read_bytes() == b"a,b\n1,2\n"


# Normal case 2: one file is taken out of a zip archive, after checking the checksum
def test_extracts_zip_member_with_checksum(tmp_path, monkeypatch):
    archive = make_zip({"temps.csv": "YEAR\n2000\n", "temps.xls": "binary"})
    monkeypatch.setattr(download_data.requests, "get", fake_get(archive))
    output = download_file(
        "https://example.com/t.zip", tmp_path / "temps.csv",
        sha256=hashlib.sha256(archive).hexdigest(), zip_member="temps.csv",
    )
    assert output.read_text() == "YEAR\n2000\n"


# Edge case: folders that don't exist yet are created
def test_creates_missing_folders(tmp_path, monkeypatch):
    monkeypatch.setattr(download_data.requests, "get", fake_get(b""))
    output = download_file("https://example.com/e.csv", tmp_path / "a" / "b" / "e.csv")
    assert output.exists()
    assert output.read_bytes() == b""


# Error case: a wrong checksum raises an error and saves nothing
def test_wrong_checksum_raises_and_saves_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(download_data.requests, "get", fake_get(b"changed file"))
    with pytest.raises(ValueError, match="Checksum mismatch"):
        download_file("https://example.com/x.csv", tmp_path / "x.csv", sha256="0" * 64)
    assert not (tmp_path / "x.csv").exists()


# Error case: the server answers 404
def test_http_error_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(download_data.requests, "get", fake_get(b"", status_code=404))
    with pytest.raises(requests.HTTPError):
        download_file("https://example.com/missing.csv", tmp_path / "m.csv")


# Error case: the zip archive doesn't contain the requested file
def test_missing_zip_member_raises(tmp_path, monkeypatch):
    monkeypatch.setattr(download_data.requests, "get", fake_get(make_zip({"a.csv": "x"})))
    with pytest.raises(ValueError, match="not in the zip archive"):
        download_file("https://example.com/t.zip", tmp_path / "b.csv", zip_member="b.csv")
