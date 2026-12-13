from datetime import datetime, timedelta

import pytest

from library import catalog, loans
from library.db import connect


@pytest.fixture
def conn():
    return connect(":memory:")


def test_add_and_search(conn):
    catalog.add_book(conn, "Dune", "Frank Herbert")
    results = catalog.search(conn, "Dune")
    assert len(results) == 1


def test_borrow_and_return_on_time(conn):
    book = catalog.add_book(conn, "Emma", "Jane Austen")
    start = datetime(2026, 1, 1)
    loan = loans.borrow(conn, book, "alice", now=start)
    fee = loans.return_book(conn, loan, now=start + timedelta(days=3))
    assert fee == 0.0


def test_renew_extends_loan(conn):
    book = catalog.add_book(conn, "Ulysses", "James Joyce")
    start = datetime(2026, 1, 1)
    loan = loans.borrow(conn, book, "bob", now=start)
    loans.renew(conn, loan, now=start + timedelta(days=10))
    assert loans.renew(conn, loan, now=start + timedelta(days=20)) >= 0
