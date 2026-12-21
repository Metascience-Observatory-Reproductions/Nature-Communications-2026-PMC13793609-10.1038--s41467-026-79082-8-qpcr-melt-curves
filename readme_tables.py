"""Print the README's two tables from compare.csv and well_parameters.csv (run replay.py first)."""

import csv
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
params = list(csv.DictReader(open(HERE / "well_parameters.csv", encoding="utf-8")))

# 1. Published vs generated, selected rows
SHOW = [("A18", r) for r in (1, 2, 3, 82, 83, 84, 127, 128, 129)] + [("A2", 3), ("A2", 129), ("J19", 1), ("J19", 129)]
idx = {(r["Well Position"], int(r["Reading"])): r for r in cmp_rows}
print("<table>")
print("<tr><th rowspan=2>sheet row</th><th rowspan=2>Well Position</th><th rowspan=2>Reading</th>"
      "<th rowspan=2>Temperature</th><th colspan=2>Fluorescence</th><th colspan=2>Derivative</th></tr>")
print("<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>")
for w, k in SHOW:
    r = idx[(w, k)]
    f_gen = f"{float(r['Fluorescence_generated']):.2f}"
    d_gen = f"{float(r['Derivative_generated']):.2f}"
    print(f"<tr><td>{r['sheet_row']}</td><td>{w}</td><td>{k}</td><td>{r['Temperature_published']}</td>"
          f"<td>{float(r['Fluorescence_published']):.2f}</td><td>{f_gen}</td>"
          f"<td>{float(r['Derivative_published']):.2f}</td><td>{d_gen}</td></tr>")
print("</table>\n")

# 2. Blocks by seed
rows_by_well = OrderedDict()
for r in cmp_rows:
    rows_by_well.setdefault(r["Well Position"], []).append(r)
by_seed = OrderedDict()
for p in sorted(params, key=lambda p: int(p["seed"])):
    by_seed.setdefault(int(p["seed"]), []).append(p["Well Position"])
print("| seed | generator | wells (blocks) | cells | draws used | where (well: sheet rows) |")
print("|---|---|---|---|---|---|")
tot_w = tot_c = 0
for seed, ws in by_seed.items():
    cells = 0
    where = []
    draws = set()
    for w in ws:
        rr = rows_by_well[w]
        cells += 2 * len(rr)
        ks = [int(r["Reading"]) - 1 for r in rr]
        draws.add(f"{ks[0]}-{ks[-1]}, {ks[0] + 129}-{ks[-1] + 129}")
        where.append(f"{w}: {rr[0]['sheet_row']}-{rr[-1]['sheet_row']}")
    tot_w += len(ws)
    tot_c += cells
    print(f"| {seed} | NumPy `RandomState` normal | {len(ws)} | {cells} | {'; '.join(sorted(draws))} | {'; '.join(where)} |")
print(f"| **total: {len(by_seed)} seeds** | | **{tot_w}** | **{tot_c}** | | |")
