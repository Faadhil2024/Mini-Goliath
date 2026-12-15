import random
import sqlite3
from datetime import datetime, timedelta

random.seed(42)  # same data every run, so the test answers don't change
N = 1_000_000
START = datetime(2026, 1, 1)


def rows():
    for _ in range(N):
        when = START + timedelta(seconds=random.randrange(334 * 86400))  # Jan to Nov
        yield (
            random.randint(1, 5000),
            random.choice(["deposit", "withdrawal", "trade"]),
            random.randint(100, 500_000),
            when.isoformat(" "),
        )


db = sqlite3.connect("mini.db")
with db:
    db.execute("DROP TABLE IF EXISTS transactions")
    db.execute(
        "CREATE TABLE transactions (id INTEGER PRIMARY KEY, client_id INTEGER,"
        " kind TEXT, amount_cents INTEGER, created_at TEXT)"
    )
    db.executemany(
        "INSERT INTO transactions (client_id, kind, amount_cents, created_at)"
        " VALUES (?, ?, ?, ?)",
        rows(),
    )
count = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
assert count == N
print(count, "rows")
db.close()