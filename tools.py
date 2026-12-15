import sqlite3
import random

db = sqlite3.connect("mini.db", check_same_thread=False)

GLOSSARY = {
    "net_deposits": "Deposits minus withdrawals for a client, in cents. Trades are ignored.",
}


def client_deposits(client_id: int) -> int:
    """Total deposit amount for a client, in cents."""
    sql = "SELECT COALESCE(SUM(amount_cents), 0) FROM transactions WHERE client_id=? AND kind='deposit'"
    return db.execute(sql, (client_id,)).fetchone()[0]


def client_trades_in_month(client_id: int, month: int) -> int:
    """Number of trades a client made in a month (1-12) of 2026."""
    sql = "SELECT COUNT(*) FROM transactions WHERE client_id=? AND kind='trade' AND substr(created_at,6,2)=?"
    return db.execute(sql, (client_id, f"{month:02d}")).fetchone()[0]


def client_largest_withdrawal(client_id: int) -> int:
    """Largest single withdrawal by a client, in cents."""
    sql = "SELECT COALESCE(MAX(amount_cents), 0) FROM transactions WHERE client_id=? AND kind='withdrawal'"
    return db.execute(sql, (client_id,)).fetchone()[0]


def client_net_deposits(client_id: int) -> int:
    """Net deposits for a client, in cents (see metric_definition)."""
    sql = (
        "SELECT COALESCE(SUM(CASE kind WHEN 'deposit' THEN amount_cents"
        " WHEN 'withdrawal' THEN -amount_cents ELSE 0 END), 0) FROM transactions WHERE client_id=?"
    )
    return db.execute(sql, (client_id,)).fetchone()[0]


def top_deposit_client() -> int:
    """Client id with the highest total deposits."""
    sql = "SELECT client_id FROM transactions WHERE kind='deposit' GROUP BY client_id ORDER BY SUM(amount_cents) DESC LIMIT 1"
    return db.execute(sql).fetchone()[0]


def metric_definition(name: str) -> str:
    """Official definition of a metric, or a note that none exists."""
    return GLOSSARY.get(name, f"No agreed definition exists for '{name}'. Do not guess a value.")


TOOLS = [
    client_deposits,
    client_trades_in_month,
    client_largest_withdrawal,
    client_net_deposits,
    top_deposit_client,
    metric_definition,
]

# Decoy tools: real, working tools that pad the catalog to test bigger tool lists
_AGG = {
    "count": "COUNT(*)", "total": "SUM(amount_cents)", "average": "CAST(AVG(amount_cents) AS INTEGER)",
    "smallest": "MIN(amount_cents)", "largest": "MAX(amount_cents)", "first": "MIN(created_at)",
    "last": "MAX(created_at)", "active_days": "COUNT(DISTINCT substr(created_at,1,10))",
}
_WHAT = {
    "count": "Number of {k}s", "total": "Total {k} amount in cents", "average": "Average {k} amount in cents",
    "smallest": "Smallest single {k} amount in cents", "largest": "Largest single {k} amount in cents",
    "first": "Date and time of the first {k}", "last": "Date and time of the most recent {k}",
    "active_days": "Number of distinct days with a {k}",
}


def _make(stat, kind, monthly):
    sql = f"SELECT {_AGG[stat]} FROM transactions WHERE client_id=? AND kind='{kind}'"
    if monthly:
        def fn(client_id: int, month: int):
            return db.execute(sql + " AND substr(created_at,6,2)=?", (client_id, f"{month:02d}")).fetchone()[0]
    else:
        def fn(client_id: int):
            return db.execute(sql, (client_id,)).fetchone()[0]
    fn.__name__ = f"client_{stat}_{kind}" + ("_in_month" if monthly else "")
    fn.__doc__ = _WHAT[stat].format(k=kind) + " for a client" + (" in a month (1-12) of 2026." if monthly else ".")
    return fn


_REAL = {t.__name__ for t in TOOLS}
_DECOYS = [
    f for f in (_make(s, k, m) for s in _AGG for k in ("deposit", "withdrawal", "trade") for m in (False, True))
    if f.__name__ not in _REAL
]
random.Random(1).shuffle(_DECOYS)  # fixed order, so every run uses the same decoys


def decoys(n):
    return _DECOYS[:n]