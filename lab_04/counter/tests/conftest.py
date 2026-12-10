import pytest

import main


@pytest.fixture
def counter_file(tmp_path, monkeypatch):
    path = tmp_path / "counter.txt"
    monkeypatch.setattr(main, "counter_file", path)
    return path
