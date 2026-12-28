import numpy as np
import pytest

from app.embeddings import pool, verify


def test_pool_ignores_padding_and_normalizes():
    hidden = np.array([[[3, 0], [0, 4], [1, 2]]])
    result = pool(hidden, np.array([[1, 1, 0]]))
    assert result.dtype == np.float32
    np.testing.assert_allclose(result, [[0.6, 0.8]])


def test_bad_weights_fail_offline(tmp_path):
    (tmp_path / "tokenizer.json").write_bytes(b"bad")
    with pytest.raises(ValueError):
        verify(tmp_path)
