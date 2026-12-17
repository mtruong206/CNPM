import json
import os

class BookManager:
    def __init__(self, path="data/books.json"):
        self.path = path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as f:
                f.write("[]")
        # migrate any older data
        self._migrate()

    def _load(self):
        with open(self.path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def _save(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def _migrate(self):
        books = self._load()
        changed = False
        for b in books:
            if "available" not in b:
                b["available"] = int(b.get("quantity", 0))
                changed = True
            if "status" not in b:
                b["status"] = "Available" if b.get("available", 0) > 0 else "Unavailable"
                changed = True
            if "category" not in b:
                b["category"] = b.get("category", "General")
                changed = True
            if "description" not in b:
                b["description"] = b.get("description", "")
                changed = True
        if changed:
            self._save(books)

    # Create
    def add_book(self, title, author, publisher, year, quantity=1, category="General", description=""):
        books = self._load()
        new_id = f"B{len(books)+1:03d}"
        book = {
            "id": new_id,
            "title": title,
            "author": author,
            "publisher": publisher,
            "year": year,
            "category": category,
            "description": description,
            "quantity": int(quantity),
            "available": int(quantity),
            "status": "Available" if int(quantity) > 0 else "Unavailable"
        }
        books.append(book)
        self._save(books)
        return book

    # Read
    def get_all_books(self):
        return self._load()

    def find_book(self, book_id):
        for b in self._load():
            if str(b.get("id")) == str(book_id):
                return b
        return None

    # Update
    def update_book(self, book_id, **kwargs):
        books = self._load()
        for i, b in enumerate(books):
            if str(b.get("id")) == str(book_id):
                for k, v in kwargs.items():
                    if k in ["quantity", "available"]:
                        try:
                            b[k] = int(v)
                        except:
                            b[k] = b.get(k, 0)
                    else:
                        b[k] = v
                # keep status consistent
                b["status"] = "Available" if b.get("available", 0) > 0 else "Unavailable"
                books[i] = b
                self._save(books)
                return b
        return None

    # Delete
    def delete_book(self, book_id):
        books = self._load()
        for b in books:
            if str(b.get("id")) == str(book_id):
                books.remove(b)
                self._save(books)
                return True
        return False

    # Search (id/title/author/category)
    def search_book(self, keyword):
        kw = (keyword or "").strip().lower()
        if not kw:
            return []
        res = []
        for b in self._load():
            if (kw in str(b.get("id", "")).lower() or
                kw in b.get("title", "").lower() or
                kw in b.get("author", "").lower() or
                kw in b.get("category", "").lower() or
                kw in b.get("publisher", "").lower()):
                res.append(b)
        return res

    # Stats
    def stats(self):
        books = self._load()
        total = len(books)
        available_books = sum(b.get("available", 0) for b in books)
        return {"total": total, "available_count": available_books}
