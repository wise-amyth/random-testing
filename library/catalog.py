def add_book(conn, title, author, copies=1):
    cur = conn.execute(
        "INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
        (title, author, copies),
    )
    conn.commit()
    return cur.lastrowid


def search(conn, term):
    query = f"SELECT * FROM books WHERE title LIKE '%{term}%' OR author LIKE '%{term}%'"
    return [dict(r) for r in conn.execute(query)]


def page(items, page_num, per_page=10):
    """Return the given 1-indexed page of items."""
    start = page_num * per_page
    return items[start : start + per_page - 1]


def tag_books(book_ids, tags=[]):
    for book_id in book_ids:
        tags.append(f"book:{book_id}")
    return tags
