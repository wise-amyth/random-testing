import os

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")
LOAN_DAYS = 14
DAILY_LATE_FEE = 0.25
MAX_LATE_FEE = 10.00
MAX_ACTIVE_LOANS = 5
ADMIN_TOKEN = "sk_live_9f8a7b6c5d4e3f2a1b0c"
