import json
import os
from book import BookManager
from reader import ReaderManager
from borrow_return import BorrowManager

DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")
os.makedirs(DATA_DIR, exist_ok=True)

# ensure users.json and a default admin
if not os.path.exists(USERS_FILE):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump([{"username": "admin", "password": "123", "role": "admin", "reader_id": None}], f, ensure_ascii=False, indent=4)

def load_users():
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

def login_prompt():
    print("===== LOGIN =====")
    u = input("Username: ").strip()
    p = input("Password: ").strip()
    users = load_users()
    for user in users:
        if user.get("username") == u and user.get("password") == p:
            return user
    return None

def register_user_admin():
    users = load_users()
    username = input("New username: ").strip()
    if any(u.get("username") == username for u in users):
        return "❌ Username exists"
    password = input("Password: ").strip()
    role = input("Role (admin/librarian/staff): ").strip()
    if role not in ["admin", "librarian", "staff"]:
        return "❌ Invalid role"
    users.append({"username": username, "password": password, "role": role, "reader_id": None})
    save_users(users)
    return "✔ User created"

def register_reader_flow(reader_manager):
    # create reader profile first
    name = input("Full name: ").strip()
    email = input("Email: ").strip()
    reader = reader_manager.register_reader(name, email)
    if isinstance(reader, dict) and reader.get("error"):
        return reader
    rid = reader.get("reader_id")
    # create linked user account
    username = input("Choose username: ").strip()
    password = input("Choose password: ").strip()
    users = load_users()
    if any(u.get("username") == username for u in users):
        return "❌ Username exists"
    users.append({"username": username, "password": password, "role": "reader", "reader_id": rid})
    save_users(users)
    return {"status": "ok", "reader_id": rid, "username": username}

def menu_guest():
    print("\n===== LIBRARY =====")
    print("1. Login")
    print("2. Register (create reader account)")
    print("0. Exit")
    return input("Choose: ").strip()

def menu_reader():
    print("\n----- Reader -----")
    print("1. Search books")
    print("2. Borrow book")
    print("3. Return book")
    print("4. Renew book")
    print("5. View history")
    print("0. Logout")
    return input("Choose: ").strip()

def menu_librarian():
    print("\n----- Librarian -----")
    print("1. Add book")
    print("2. Edit book")
    print("3. Delete book")
    print("4. List books")
    print("0. Logout")
    return input("Choose: ").strip()

def menu_admin():
    print("\n----- Admin -----")
    print("1. Create user (admin/librarian/staff)")
    print("2. Register reader profile + account")
    print("3. List users")
    print("4. Show stats")
    print("0. Logout")
    return input("Choose: ").strip()

def run():
    bm = BookManager()
    rm = ReaderManager()
    br = BorrowManager(book_manager=bm, reader_manager=rm)

    # seed sample books if none
    if not bm.get_all_books():
        bm.add_book("Python Programming", "John Doe", "TechPub", 2020, quantity=3)
        bm.add_book("Data Structures", "Jane Roe", "UniPress", 2018, quantity=2)

    while True:
        choice = menu_guest()
        if choice == "1":  # login
            user = login_prompt()
            if not user:
                print("❌ Wrong username/password")
                continue
            role = user.get("role")
            print(f"✔ Logged in as {role}")

            if role == "reader":
                reader_id = user.get("reader_id")
                if not reader_id:
                    print("❌ Your account is not linked to a Reader profile.")
                    continue
                while True:
                    c = menu_reader()
                    if c == "1":
                        kw = input("Keyword: ").strip()
                        res = bm.search_book(kw)
                        for b in res:
                            print(f"{b.get('id')} | {b.get('title')} | {b.get('author')} | {b.get('available')}/{b.get('quantity')}")
                        if not res:
                            print("No books found.")
                    elif c == "2":
                        bid = input("Book ID: ").strip()
                        print(br.borrow_book(reader_id, bid))
                    elif c == "3":
                        bid = input("Book ID: ").strip()
                        print(br.return_book(reader_id, bid))
                    elif c == "4":
                        bid = input("Book ID: ").strip()
                        print(br.renew_book(reader_id, bid))
                    elif c == "5":
                        hist = rm.view_history(reader_id)
                        for h in hist:
                            print(h)
                    elif c == "0":
                        break
                    else:
                        print("Invalid.")
            elif role in ["librarian", "staff"]:
                # staff and librarian share actions but librarian could have more later
                while True:
                    c = menu_librarian()
                    if c == "1":
                        title = input("Title: ").strip()
                        author = input("Author: ").strip()
                        publisher = input("Publisher: ").strip()
                        year = input("Year: ").strip()
                        qty = input("Quantity: ").strip()
                        try:
                            qty = int(qty)
                        except:
                            qty = 1
                        print(bm.add_book(title, author, publisher, year, quantity=qty))
                    elif c == "2":
                        bid = input("Book ID: ").strip()
                        field = input("Field to edit (title/author/publisher/year/quantity): ").strip()
                        val = input("New value: ").strip()
                        if field in ["quantity"]:
                            try:
                                val = int(val)
                            except:
                                pass
                        print(bm.update_book(bid, **{field: val}))
                    elif c == "3":
                        bid = input("Book ID: ").strip()
                        print("Deleted" if bm.delete_book(bid) else "Not found")
                    elif c == "4":
                        for b in bm.get_all_books():
                            av = b.get("available", b.get("quantity", 0))
                            print(f"{b.get('id')} | {b.get('title')} | {b.get('author')} | {av}/{b.get('quantity')}")
                    elif c == "0":
                        break
                    else:
                        print("Invalid.")
            elif role == "admin":
                while True:
                    c = menu_admin()
                    if c == "1":
                        print(register_user_admin())
                    elif c == "2":
                        print(register_reader_flow(rm))
                    elif c == "3":
                        for u in load_users():
                            print(u)
                    elif c == "4":
                        print(bm.stats())
                    elif c == "0":
                        break
                    else:
                        print("Invalid.")
        elif choice == "2":  # quick register: create reader profile + user mapping
            res = register_reader_flow(rm)
            print(res)
        elif choice == "0":
            print("Bye")
            break
        else:
            print("Invalid.")

if __name__ == "__main__":
    run()
