import json

import tools

qs = json.load(open("questions.json"))
got = [
    tools.client_deposits(42), tools.client_deposits(101), tools.client_deposits(777),
    tools.client_deposits(1500), tools.client_deposits(3333), tools.client_deposits(4999),
    tools.client_trades_in_month(42, 3), tools.client_trades_in_month(101, 7),
    tools.client_trades_in_month(777, 10), tools.client_trades_in_month(2500, 1),
    tools.client_largest_withdrawal(88), tools.client_largest_withdrawal(1200),
    tools.client_largest_withdrawal(4000),
    tools.client_net_deposits(42), tools.client_net_deposits(2000), tools.client_net_deposits(4500),
    tools.top_deposit_client(),
]
for q, g in zip(qs, got):
    assert q["answer"] == g, (q["q"], q["answer"], g)
assert "No agreed definition" in tools.metric_definition("churn_rate")
print("tools match all 17 answerable questions")