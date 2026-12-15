import sqlite3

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