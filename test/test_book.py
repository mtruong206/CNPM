import os
from datetime import datetime
from book import BookManager

def test_add_find_update_delete_search_and_stats(tmp_path):
    path = tmp_path / "books.json"
    bm = BookManager(path=str(path))

    # add books
    b1 = bm.add_book("Python Programming", "John Doe", "TechPub", 2020, quantity=3)
    b2 = bm.add_book("Data Structures", "Jane Roe", "UniPress", 2018, quantity=0, category="CS")

    # find
    assert bm.find_book(b1["id"])["title"] == "Python Programming"
    assert bm.find_book(b2["id"])["author"] == "Jane Roe"

    # search by title/author/category/publisher/id
    assert any("python" in x["title"].lower() for x in bm.search_book("python"))
    assert any("uni" in x["publisher"].lower() for x in bm.search_book("uni"))
    assert any(x["category"] == "CS" for x in bm.search_book("cs"))
    assert bm.search_book(b1["id"])  # search by id works

    # update quantity -> available and status must update
    updated = bm.update_book(b2["id"], quantity=2, available=2)
    assert updated["quantity"] == 2
    assert updated["available"] == 2
    assert updated["status"] == "Available"

    # stats
    stats = bm.stats()
    assert stats["total"] == 2
    assert stats["available_count"] == b1["available"] + updated["available"]

    # delete
    assert bm.delete_book(b1["id"]) is True
    assert bm.find_book(b1["id"]) is None
