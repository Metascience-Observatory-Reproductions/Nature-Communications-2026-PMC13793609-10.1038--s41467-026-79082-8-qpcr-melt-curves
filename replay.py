"""Regenerate the "7A Melt Curve" sheet of the Figure 7 source data and compare every cell.

For each of the 120 wells in the sheet (seed and Tm in well_parameters.csv):
    z = np.random.RandomState(seed).standard_normal(258)
    Derivative   = 55000 + 1400 * z[0:129]   + 130000 * exp(-0.5 * ((T - Tm) / 1.15) ** 2)
    Fluorescence = 440000 - 2200 * k + 1900 * z[129:258] + 280000 / (1 + exp(-1.7 * (T - Tm)))
with T = np.linspace(60.1522, 94.9011, 129) and k = Reading - 1, printed to 2 decimals
(Temperature to 6 decimals).

Writes compare.csv (published, generated, diff for each cell) and exits non-zero unless every
Derivative and Fluorescence cell equals the generated value rounded to 2 decimals.
NumPy only.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
HALF_STEP = 0.005          # half of the printed step 0.01
EPS = 1e-9                 # float slack when comparing with the half step


T = np.linspace(60.1522, 94.9011, 129)
K = np.arange(129)


def well_columns(seed, tm):
    z = np.random.RandomState(seed).standard_normal(258)
    derivative = 55000 + 1400 * z[0:129] + 130000 * np.exp(-0.5 * ((T - tm) / 1.15) ** 2)
    fluorescence = 440000 - 2200 * K + 1900 * z[129:258] + 280000 / (1 + np.exp(-1.7 * (T - tm)))
    return derivative, fluorescence


params = {r["Well Position"]: r for r in csv.DictReader(open(HERE / "well_parameters.csv", encoding="utf-8"))}
gen = {w: well_columns(int(p["seed"]), float(p["Tm"])) for w, p in params.items()}


def diff_text(d):
    return "0" if d == 0 else f"{d:.2e}"


rows_out = []
tally = {"Derivative": [0, 0], "Fluorescence": [0, 0], "Temperature": [0, 0]}
bad = []
for r in csv.DictReader(open(HERE / "melt_curve.csv", encoding="utf-8")):
    w, reading = r["Well Position"], int(r["Reading"])
    k = reading - 1
    derivative, fluorescence = gen[w]
    out = {"sheet_row": r["sheet_row"], "Well Position": w, "Reading": reading}
    for col, g, half in (("Temperature", T[k], 5e-7), ("Fluorescence", fluorescence[k], HALF_STEP),
                         ("Derivative", derivative[k], HALF_STEP)):
        pub = float(r[col])
        d = pub - float(g)
        out[f"{col}_published"] = r[col]
        out[f"{col}_generated"] = repr(float(g))
        out[f"{col}_diff"] = diff_text(d)
        ok = abs(d) <= half + EPS
        tally[col][1] += 1
        tally[col][0] += ok
        if not ok and col != "Temperature":   # Temperature takes no draws; its count is reported only
            bad.append((w, reading, col, r[col], float(g)))
    rows_out.append(out)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, list(rows_out[0]))
    wr.writeheader()
    wr.writerows(rows_out)

print(f"wells: {len(gen)}, sheet rows: {len(rows_out)}")
for col in ("Derivative", "Fluorescence"):
    print(f"{col}: {tally[col][0]} of {tally[col][1]} cells reproduced (rounded to 2 decimals)")
t_ok, t_n = tally["Temperature"]
print(f"Temperature (no random draws): {t_ok} of {t_n} cells equal linspace(60.1522, 94.9011, 129) to 6 decimals")
for b in bad[:10]:
    print("MISMATCH", b)
n_ok = tally["Derivative"][0] + tally["Fluorescence"][0]
n = tally["Derivative"][1] + tally["Fluorescence"][1]
print(f"\n{n_ok} of {n} Derivative and Fluorescence cells reproduced by NumPy RandomState(seed).standard_normal.")
sys.exit(0 if (n_ok == n and not bad) else 1)
