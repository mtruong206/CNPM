import json
import os
from datetime import datetime, timedelta

class BorrowManager:
    def __init__(self, path="data/borrows.json", book_manager=None, reader_manager=None):
        self.path = path
        self.book_manager = book_manager
        self.reader_manager = reader_manager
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

    def _next_slip_id(self):
        slips = self._load()
        return f"S{len(slips)+1:05d}"

    def borrow_book(self, reader_id, book_id, days=14):
        book = self.book_manager.find_book(book_id)
        reader = self.reader_manager.find_reader(reader_id)
        if not book:
            return "❌ Book not found."
        if not reader:
            return "❌ Reader not found."
        if book.get("available", 0) <= 0:
            return "❌ Book is currently unavailable."

        now = datetime.now()
        due = now + timedelta(days=days)
        slip = {
            "slip_id": self._next_slip_id(),
            "reader_id": reader_id,
            "book_id": book_id,
            "borrow_date": now.strftime("%Y-%m-%d"),
            "due_date": due.strftime("%Y-%m-%d"),
            "returned": False,
            "return_date": None,
            "fine": 0.0,
            "paid": False
        }
        slips = self._load()
        slips.append(slip)
        self._save(slips)

        # update book
        self.book_manager.update_book(book_id, available=book.get("available", 0) - 1)
        if book.get("available", 0) - 1 <= 0:
            self.book_manager.update_book(book_id, status="Unavailable")

        # update reader
        self.reader_manager.borrow_book_record(reader_id, book_id, due.strftime("%Y-%m-%d"))
        return f"✔ Borrow successful. Due date: {due.strftime('%Y-%m-%d')}"

    def return_book(self, reader_id, book_id):
        slips = self._load()
        for slip in slips:
            if (str(slip.get("reader_id")) == str(reader_id) and
                str(slip.get("book_id")) == str(book_id) and
                not slip.get("returned", False)):
                slip["returned"] = True
                ret_date = datetime.now().strftime("%Y-%m-%d")
                slip["return_date"] = ret_date
                fine = self.calculate_fine(slip["due_date"], slip["return_date"])
                slip["fine"] = fine
                self._save(slips)
                # update book
                book = self.book_manager.find_book(book_id)
                if book:
                    self.book_manager.update_book(book_id, available=book.get("available", 0) + 1, status="Available")
                # update reader
                self.reader_manager.return_book_record(reader_id, book_id, slip["return_date"], fine)
                if fine > 0:
                    return f"✔ Return successful. Fine: {fine}"
                return "✔ Return successful. No fine."
        return "❌ No matching borrow record found."

    def renew_book(self, reader_id, book_id, extra_days=7):
        slips = self._load()
        for slip in slips:
            if (str(slip.get("reader_id")) == str(reader_id) and
                str(slip.get("book_id")) == str(book_id) and
                not slip.get("returned", False)):
                due = datetime.fromisoformat(slip["due_date"])
                if datetime.now() > due:
                    return "❌ Cannot renew because the book is overdue."
                new_due = due + timedelta(days=extra_days)
                slip["due_date"] = new_due.strftime("%Y-%m-%d")
                self.reader_manager.add_to_history(reader_id, {"action": "renew", "book_id": book_id, "new_due": slip["due_date"]})
                self._save(slips)
                return f"✔ Renew successful. New due date: {slip['due_date']}"
        return "❌ No active borrow found to renew."

    def calculate_fine(self, due_date_str, return_date_str):
        due = datetime.fromisoformat(due_date_str)
        ret = datetime.fromisoformat(return_date_str)
        if ret <= due:
            return 0.0
        days = (ret - due).days
        fine_per_day = 1000.0
        return days * fine_per_day

    def list_overdue(self):
        res = []
        for s in self._load():
            if not s.get("returned", False):
                due = datetime.fromisoformat(s["due_date"])
                if datetime.now() > due:
                    res.append(s)
        return res

    def pay_fine(self, slip_id):
        slips = self._load()
        for slip in slips:
            if slip.get("slip_id") == slip_id:
                if slip.get("fine", 0) <= 0:
                    slip["paid"] = True
                    self._save(slips)
                    return "✔ Nothing to pay."
                slip["paid"] = True
                self._save(slips)
                return f"✔ Fine paid: {slip.get('fine')}"
        return "❌ Slip not found."
