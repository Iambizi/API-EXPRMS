import json
import os
import pytest
from backend.shared.storage import load_saves, write_saves


@pytest.fixture
def temp_save_file(tmp_path):
    save_path = tmp_path / "test_saves.json"
    return str(save_path)


def test_load_saves_nonexistent_file(temp_save_file):
    saves = load_saves(temp_save_file)
    assert saves == []


def test_write_and_load_saves(temp_save_file):
    test_data = [
        {"media_id": "123", "url": "https://test.com", "note": "test note"},
        {"media_id": "456", "url": "https://test2.com", "note": "test note 2"},
    ]
    write_saves(temp_save_file, test_data)
    loaded = load_saves(temp_save_file)
    assert loaded == test_data


def test_write_saves_creates_file(temp_save_file):
    test_data = [{"media_id": "123"}]
    write_saves(temp_save_file, test_data)
    assert os.path.exists(temp_save_file)
    with open(temp_save_file, "r") as f:
        loaded = json.load(f)
    assert loaded == test_data
