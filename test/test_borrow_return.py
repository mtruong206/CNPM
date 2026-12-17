from datetime import datetime, timedelta
from book import BookManager
from reader import ReaderManager
from borrow_return import BorrowManager

def test_borrow_and_return_flow(tmp_path):
    books_path = tmp_path / "books.json"
    readers_path = tmp_path / "readers.json"
    borrows_path = tmp_path / "borrows.json"

    bm = BookManager(path=str(books_path))
    rm = ReaderManager(path=str(readers_path))
    br = BorrowManager(path=str(borrows_path), book_manager=bm, reader_manager=rm)

    # prepare book & reader
    book = bm.add_book("Python", "A", "Pub", 2024, quantity=1)
    reader = rm.register_reader("A", "a@example.com")
    rid = reader["reader_id"]
    bid = book["id"]

    # borrow success
    res = br.borrow_book(rid, bid)
    assert "Borrow successful" in res
    # book available decreased
    b_after = bm.find_book(bid)
    assert b_after["available"] == 0
    assert b_after["status"] == "Unavailable"

    # borrow when none available
    res2 = br.borrow_book(rid, bid)
    assert "unavailable" in res2.lower()

    # manipulate slip to be overdue to produce fine on return
    slips = br._load()
    assert len(slips) >= 1
    slips[0]["due_date"] = (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")
    br._save(slips)

    # return -> should calculate a fine
    ret = br.return_book(rid, bid)
    assert "Fine" in ret or "fine" in ret.lower()

def test_renew_and_overdue(tmp_path):
    books_path = tmp_path / "books.json"
    readers_path = tmp_path / "readers.json"
    borrows_path = tmp_path / "borrows.json"

    bm = BookManager(path=str(books_path))
    rm = ReaderManager(path=str(readers_path))
    br = BorrowManager(path=str(borrows_path), book_manager=bm, reader_manager=rm)

    book = bm.add_book("Data", "B", "Pub", 2023, quantity=2)
    reader = rm.register_reader("B", "b@example.com")
    rid = reader["reader_id"]
    bid = book["id"]

    # borrow
    br.borrow_book(rid, bid)
    slips = br._load()
    slip = next(s for s in slips if s["book_id"] == bid and s["reader_id"] == rid)
    # renew before due -> success
    res = br.renew_book(rid, bid, extra_days=3)
    assert "Renew successful" in res

    # make it overdue then try to renew -> fail
    slips = br._load()
    for s in slips:
        if s["book_id"] == bid and s["reader_id"] == rid:
            s["due_date"] = (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d")
    br._save(slips)
    res2 = br.renew_book(rid, bid, extra_days=3)
    assert "overdue" in res2.lower()
