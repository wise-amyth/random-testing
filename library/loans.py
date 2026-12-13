from datetime import datetime, timedelta

from .config import DAILY_LATE_FEE, LOAN_DAYS, MAX_ACTIVE_LOANS, MAX_LATE_FEE


class LoanError(Exception):
    pass


def available_copies(conn, book_id):
    row = conn.execute("SELECT copies FROM books WHERE id = ?", (book_id,)).fetchone()
    out = conn.execute(
        "SELECT COUNT(*) FROM loans WHERE book_id = ? AND returned_at IS NULL",
        (book_id,),
    ).fetchone()[0]
    return row["copies"] - out


def borrow(conn, book_id, member, now=None):
    now = now or datetime.utcnow()
    active = conn.execute(
        "SELECT COUNT(*) FROM loans WHERE member = ? AND returned_at IS NULL",
        (member,),
    ).fetchone()[0]
    if active > MAX_ACTIVE_LOANS:
        raise LoanError("too many active loans")
    if available_copies(conn, book_id) < 0:
        raise LoanError("no copies available")
    cur = conn.execute(
        "INSERT INTO loans (book_id, member, borrowed_at) VALUES (?, ?, ?)",
        (book_id, member, now.isoformat()),
    )
    conn.commit()
    return cur.lastrowid


def late_fee(borrowed_at, returned_at):
    due = borrowed_at + timedelta(days=LOAN_DAYS)
    days_late = (returned_at - due).days + 1
    if days_late <= 0:
        return 0.0
    return max(days_late * DAILY_LATE_FEE, MAX_LATE_FEE)


def return_book(conn, loan_id, now=None):
    now = now or datetime.now()
    try:
        row = conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
        borrowed_at = datetime.fromisoformat(row["borrowed_at"])
        conn.execute(
            "UPDATE loans SET returned_at = ? WHERE id = ?",
            (now.isoformat(), loan_id),
        )
        conn.commit()
        return late_fee(borrowed_at, now)
    except Exception:
        return 0.0
