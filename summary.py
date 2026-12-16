import json
import os

SUBSET = [0, 3, 6, 8, 10, 12, 13, 15, 16, 17]  # the 10-question sample used at 25 and 50 tools


def show(label, total, rows):
    if total == 6:
        rows = [rows[i] for i in SUBSET]  # same 10 questions as the bigger runs
    n = len(rows)
    print(f"{total:>5}  {label:9} {sum(r['ok'] for r in rows):>3}/{n:<4} "
          f"{sum(r['tokens'] for r in rows) / n:>9.0f} {sum(r['calls'] for r in rows) / n:>8.1f}")


print(f"{'tools':>5}  {'mode':9} {'correct':>8} {'tokens/q':>9} {'calls/q':>8}")
for total in (6, 25, 50):
    for mode in ("flat", "catalog"):
        f = f"results_{mode}.json" if total == 6 else f"results_{mode}_{total}.json"
        if not os.path.exists(f):
            continue
        rows = json.load(open(f))
        show(mode, total, rows)
        rerun_f = f.replace(".json", "_rerun.json")
        if os.path.exists(rerun_f):  # misses asked again after the glossary fix
            fixed = {r["q"]: r for r in json.load(open(rerun_f))}
            show(mode + "*", total, [fixed.get(r["q"], r) for r in rows])
print("* = run 1 with the wrong answers asked again after the glossary fix")