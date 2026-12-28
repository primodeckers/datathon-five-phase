import hashlib
from io import BytesIO
from unittest.mock import Mock

import pytest

from app import source


def test_download_once(tmp_path, monkeypatch):
    data = b"example"
    monkeypatch.setattr(source, "SHA256", hashlib.sha256(data).hexdigest())
    download = Mock(return_value=BytesIO(data))
    monkeypatch.setattr(source, "urlopen", download)
    path = source.fetch_manual(tmp_path)
    assert path.read_bytes() == data
    assert source.fetch_manual(tmp_path) == path
    path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        source.fetch_manual(tmp_path)
    download.assert_called_once_with(source.URL, timeout=60)


def test_rejects_unknown_revision(tmp_path, monkeypatch):
    monkeypatch.setattr(source, "urlopen", Mock(return_value=BytesIO(b"changed")))
    with pytest.raises(ValueError):
        source.fetch_manual(tmp_path)
    assert not list(tmp_path.iterdir())
