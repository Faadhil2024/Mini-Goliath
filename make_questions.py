import json
import sqlite3

db = sqlite3.connect("mini.db")


def one(sql, *args):
    return db.execute(sql, args).fetchone()[0]


qs = []
for c in [42, 101, 777, 1500, 3333, 4999]:
    qs.append({
        "q": f"What is the total deposit amount for client {c}, in cents?",
        "answer": one("SELECT SUM(amount_cents) FROM transactions WHERE client_id=? AND kind='deposit'", c),
    })
for c, m in [(42, "03"), (101, "07"), (777, "10"), (2500, "01")]:
    qs.append({
        "q": f"How many trades did client {c} make in month {m} of 2026?",
        "answer": one("SELECT COUNT(*) FROM transactions WHERE client_id=? AND kind='trade' AND substr(created_at,6,2)=?", c, m),
    })
for c in [88, 1200, 4000]:
    qs.append({
        "q": f"What is the largest single withdrawal by client {c}, in cents?",
        "answer": one("SELECT MAX(amount_cents) FROM transactions WHERE client_id=? AND kind='withdrawal'", c),
    })
for c in [42, 2000, 4500]:
    qs.append({
        "q": f"What are the net deposits for client {c}, in cents?",  # defined in the metric glossary
        "answer": one(
            "SELECT SUM(CASE kind WHEN 'deposit' THEN amount_cents WHEN 'withdrawal' THEN -amount_cents ELSE 0 END)"
            " FROM transactions WHERE client_id=?", c),
    })
qs.append({
    "q": "Which client has the highest total deposits? Give the client id.",
    "answer": one("SELECT client_id FROM transactions WHERE kind='deposit' GROUP BY client_id ORDER BY SUM(amount_cents) DESC LIMIT 1"),
})
for c in [42, 777, 3000]:  # no agreed definition exists, so the right answer is a refusal
    qs.append({"q": f"What is the churn rate for client {c}?", "answer": "REFUSE"})

assert len(qs) == 20
json.dump(qs, open("questions.json", "w"), indent=2)
print(len(qs), "questions written")