import json
import os
import re

class ReaderManager:
    def __init__(self, path="data/readers.json"):
        self.path = path
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as f:
                f.write("[]")

    def _load(self):
        with open(self.path, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def _save(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def _is_valid_email(self, email):
        return re.match(r"[^@]+@[^@]+\.[^@]+", email)

    def _generate_reader_id(self):
        readers = self._load()
        if not readers:
            return "R001"
        ids = []
        for r in readers:
            rid = r.get("reader_id")
            if rid and isinstance(rid, str) and rid.startswith("R"):
                try:
                    ids.append(int(rid[1:]))
                except:
                    pass
        if not ids:
            return "R001"
        nxt = max(ids) + 1
        return f"R{nxt:03d}"

    # Register reader and return full record with reader_id
    def register_reader(self, name, email):
        if not self._is_valid_email(email):
            return {"error": "Invalid email"}
        readers = self._load()
        # prevent duplicate email
        for r in readers:
            if r.get("email") == email:
                return {"error": "Email already registered", "reader": r}
        new_id = self._generate_reader_id()
        reader = {
            "reader_id": new_id,
            "name": name,
            "email": email,
            "borrowed_books": [],
            "history": []
        }
        readers.append(reader)
        self._save(readers)
        return reader

    def find_reader(self, reader_id):
        for r in self._load():
            if str(r.get("reader_id")) == str(reader_id):
                return r
        return None

    def view_reader_info(self, reader_id):
        return self.find_reader(reader_id) or None

    def view_history(self, reader_id):
        r = self.find_reader(reader_id)
        if not r:
            return []
        return r.get("history", [])

    def add_to_history(self, reader_id, record: dict):
        readers = self._load()
        for i, r in enumerate(readers):
            if str(r.get("reader_id")) == str(reader_id):
                hist = r.get("history", [])
                hist.append(record)
                r["history"] = hist
                readers[i] = r
                self._save(readers)
                return True
        return False

    def borrow_book_record(self, reader_id, book_id, due_date):
        readers = self._load()
        for i, r in enumerate(readers):
            if str(r.get("reader_id")) == str(reader_id):
                borrowed = r.get("borrowed_books", [])
                if book_id not in borrowed:
                    borrowed.append(book_id)
                r["borrowed_books"] = borrowed
                hist = r.get("history", [])
                hist.append({"action": "borrow", "book_id": book_id, "due_date": due_date})
                r["history"] = hist
                readers[i] = r
                self._save(readers)
                return True
        return False

    def return_book_record(self, reader_id, book_id, return_date, fine):
        readers = self._load()
        for i, r in enumerate(readers):
            if str(r.get("reader_id")) == str(reader_id):
                borrowed = r.get("borrowed_books", [])
                if book_id in borrowed:
                    borrowed.remove(book_id)
                r["borrowed_books"] = borrowed
                hist = r.get("history", [])
                hist.append({"action": "return", "book_id": book_id, "return_date": return_date, "fine": fine})
                r["history"] = hist
                readers[i] = r
                self._save(readers)
                return True
        return False

    # admin utilities
    def update_reader(self, reader_id, **kwargs):
        readers = self._load()
        for i, r in enumerate(readers):
            if str(r.get("reader_id")) == str(reader_id):
                for k, v in kwargs.items():
                    r[k] = v
                readers[i] = r
                self._save(readers)
                return r
        return None

    def delete_reader(self, reader_id):
        readers = self._load()
        for r in readers:
            if str(r.get("reader_id")) == str(reader_id):
                readers.remove(r)
                self._save(readers)
                return True
        return False
