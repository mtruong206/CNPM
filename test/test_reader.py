from reader import ReaderManager

def test_register_invalid_email(tmp_path):
    path = tmp_path / "readers.json"
    rm = ReaderManager(path=str(path))
    res = rm.register_reader("A", "invalid-email")
    assert isinstance(res, dict) and res.get("error") == "Invalid email"

def test_register_and_duplicate(tmp_path):
    path = tmp_path / "readers.json"
    rm = ReaderManager(path=str(path))

    r = rm.register_reader("Tùng Duy", "duy@example.com")
    assert r.get("reader_id").startswith("R")
    assert r["name"] == "Tùng Duy"
    assert r["email"] == "duy@example.com"

    # duplicate email
    dup = rm.register_reader("Someone", "duy@example.com")
    assert dup.get("error") == "Email already registered"
    assert "reader" in dup

def test_borrow_return_history_and_update_delete(tmp_path):
    path = tmp_path / "readers.json"
    rm = ReaderManager(path=str(path))

    r = rm.register_reader("A", "a@example.com")
    rid = r["reader_id"]

    # borrow record
    ok = rm.borrow_book_record(rid, "B001", "2025-12-31")
    assert ok is True
    found = rm.find_reader(rid)
    assert "B001" in found["borrowed_books"]
    assert any(h["action"] == "borrow" for h in found["history"])

    # return record (no fine)
    ok2 = rm.return_book_record(rid, "B001", "2025-12-31", 0.0)
    assert ok2 is True
    found2 = rm.find_reader(rid)
    assert "B001" not in found2["borrowed_books"]
    assert any(h["action"] == "return" for h in found2["history"])

    # add to history
    added = rm.add_to_history(rid, {"action": "note", "msg": "test"})
    assert added is True
    assert any(h.get("action") == "note" for h in rm.view_history(rid))

    # update reader
    updated = rm.update_reader(rid, name="Changed")
    assert updated["name"] == "Changed"

    # delete reader
    assert rm.delete_reader(rid) is True
    assert rm.find_reader(rid) is None
