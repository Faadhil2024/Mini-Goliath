# Mini Goliath

A small, independent experiment inspired by Deriv's Goliath, an MCP data layer for AI agents ([article by Yashim Wong](https://derivai.substack.com/p/goliath-mcp-data-layer-ai-agents)). Not affiliated with Deriv. Fake data, free tools only.

**Question tested:** Goliath hides about 300 tools behind three calls (list, describe, call). When does that beat giving the AI one tool per function?

## What it does

- 1 million fake client transactions in SQLite (seeded, so every run uses the same data)
- 6 real tools, plus decoy tools (real SQL, near-duplicate names) to pad the catalog to 25 and 50
- One glossary metric (`net_deposits`). Any metric with no definition returns "no agreed definition" and the agent should refuse
- An MCP server with two modes: **flat** (every tool exposed) and **catalog** (three calls: list, describe, call)
- A runner that uses a real MCP client and asks a free model (`gpt-oss-120b` on Groq) the same questions in both modes, counting tokens and tool calls
- 20 test questions with exact answers computed from the database, including 3 where the right answer is a refusal

## Results

Index on `client_id`: a single-client lookup went from 130 ms to 0.7 ms (SQLite, 1M rows).

Tool-list size test (same 10-question sample in every row):

| Tools | Mode | Correct | Tokens per question | Tool calls per question |
|---|---|---|---|---|
| 6 | flat | 9/10 | 917 | 1.0 |
| 6 | flat* | 10/10 | 956 | 1.1 |
| 6 | catalog | 10/10 | 1,248 | 2.1 |
| 25 | flat | 10/10 | 2,821 | 1.2 |
| 25 | catalog | 9/10 | 2,629 | 2.5 |
| 50 | flat | 10/10 | 5,157 | 1.2 |
| 50 | catalog | 9/10 | 4,025 | 2.5 |

\* run 1 with the wrong answers asked again after a glossary fix (see below).

Full 6-tool run on all 20 questions (run 1): flat 17/20 with 18,052 tokens, catalog 20/20 with 26,076 tokens.

## What I found

1. **Catalog costs more with few tools and less with many.** About 30% more tokens at 6 tools, 7% less at 25, 22% less at 50. A rough estimate from three points puts the break-even somewhere between 10 and 25 tools.
2. **Accuracy was about the same.** Each mode was within one question of the other.
3. **Every wrong answer I could trace came from my glossary tool, not from tool choice.** The model looked up a metric with a slightly different name (`net deposits`, or a tool name), my lookup returned "no agreed definition", and it refused. I fixed name matching once, then left the rest as is so later runs stayed comparable.
4. **Catalog mode has its own failure:** in one run the model called a hidden tool directly instead of going through the gateway. Those now count as wrong answers.

## Limitations

- One run per setup. Catalog-25 cost 2,224 tokens per question in one run and 2,629 in another, so treat gaps under about 20% as noise.
- 25 and 50 tool runs use a fixed 10-question sample (the free tier limits requests per day).
- One model, one provider. Results may differ elsewhere.
- Decoy tools are synthetic look-alikes, not a real tool catalog.
- My `catalog_list` returns every tool, so its cost still grows with tool count. Deriv's list can be filtered by category. I did not test that.
- `flat*` re-asks only the earlier wrong answers, which favours it slightly.
- The 6-tool flat run 1 has no tool-call log, so its 3 misses are not fully explained.
- Data is uniform random fake data in SQLite, with 1 governed metric. Deriv has about 70, real data, and real access control. Mine has none.

## Run it

```
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py make_data.py
py make_questions.py
py test_tools.py
```

Put `GROQ_API_KEY=...` in a `.env` file, then:

```
py run_eval.py flat 25
py run_eval.py catalog 25
py summary.py
```

The number is the total tool count (6, 25 or 50). Results are saved after every question and resume if the free-tier limit stops a run. Original runs are kept in `results_*_run1.json`.