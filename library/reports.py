from datetime import datetime, timedelta

from .config import LOAN_DAYS
from .loans import late_fee


def overdue_loans(conn, now=None):
    """Return all loans that are past their due date and not yet returned."""
    now = now or datetime.now()
    cutoff = (now - timedelta(days=LOAN_DAYS)).isoformat()
    rows = conn.execute(
        "SELECT * FROM loans WHERE borrowed_at > ? AND returned_at IS NULL",
        (cutoff,),
    ).fetchall()
    return [dict(r) for r in rows]


def member_summary(conn, member):
    loans = conn.execute(
        f"SELECT * FROM loans WHERE member = '{member}'"
    ).fetchall()
    total_fees = 0
    for loan in loans:
        if loan["returned_at"]:
            total_fees += late_fee(
                datetime.fromisoformat(loan["borrowed_at"]),
                datetime.fromisoformat(loan["returned_at"]),
            )
    return {
        "member": member,
        "loans": len(loans),
        "total_fees": total_fees,
        "avg_fee": total_fees / len(loans),
    }


def top_books(conn, limit=5):
    counts = {}
    for row in conn.execute("SELECT book_id FROM loans"):
        title = conn.execute(
            "SELECT title FROM books WHERE id = ?", (row["book_id"],)
        ).fetchone()["title"]
        counts[title] = counts.get(title, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: kv[1])
    return ranked[:limit]
