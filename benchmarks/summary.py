"""Recalculate all five medians, excluding warmups."""
import csv
from pathlib import Path
from statistics import median

with Path(__file__).with_name("results.csv").open() as f:
    rows = list(csv.DictReader(f))

assert len(rows) == 20
print("slots clients aggregate_tps client_decode_tps elapsed_s last_first_text_s")
for slots, clients in [(1, 1), (1, 2), (2, 1), (2, 2), (4, 4)]:
    group = [r for r in rows if (int(r["slots"]), int(r["clients"])) == (slots, clients)]
    assert sorted(r["rep"] for r in group) == list("0123")
    print(slots, clients, *(median(float(r[k]) for r in group if r["rep"] != "0")
                            for k in list(rows[0])[3:]))
