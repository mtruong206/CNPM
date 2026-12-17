from admin import load_users, save_users, USERS_FILE
import admin
from reader import ReaderManager

def test_load_save_users(tmp_path, monkeypatch):
    fake = tmp_path / "users.json"
    monkeypatch.setattr(admin, "USERS_FILE", str(fake))

    users = [{"username": "t", "password": "1", "role": "admin", "reader_id": None}]
    save_users(users)
    loaded = load_users()
    assert loaded[0]["username"] == "t"

