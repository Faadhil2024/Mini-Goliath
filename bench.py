import sqlite3
import time

db = sqlite3.connect("mini.db")
QUERY = "SELECT SUM(amount_cents) FROM transactions WHERE client_id = ? AND kind = 'deposit'"


def avg_ms(runs=20):
    start = time.perf_counter()
    for client in range(1, runs + 1):
        db.execute(QUERY, (client,)).fetchone()
    return (time.perf_counter() - start) / runs * 1000


db.execute("DROP INDEX IF EXISTS idx_client")
print(f"no index:   {avg_ms():.1f} ms per lookup")
db.execute("CREATE INDEX idx_client ON transactions (client_id, kind)")
print(f"with index: {avg_ms():.1f} ms per lookup")
db.close()