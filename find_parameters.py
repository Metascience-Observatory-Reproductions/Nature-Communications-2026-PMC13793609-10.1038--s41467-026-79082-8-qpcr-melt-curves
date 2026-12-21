"""Recover each well's seed and Tm from the published cells and check them against well_parameters.csv.

1. Seed: the Derivative baseline is 55000 + 1400 * z, so (Derivative - 55000) / 1400 at the first
   three published readings equals the first three NumPy RandomState(seed).standard_normal draws
   (draws 2-4 for well A2, whose readings 1-2 are absent). Every seed 0-99,999 is tried.
2. Tm: with the seed fixed, Tm is scanned on finer and finer grids for the value that minimises the
   largest |published - generated| over the well's Derivative and Fluorescence cells. Tm_low and
   Tm_high bound the points of a 1e-11 degC grid at which every cell is within half a rounding step
   (0.005); Tm is the reproducing point nearest the middle.
3. The gene and group of each well come from the plate map in sheet "7A Ct Values".
NumPy only; takes about a minute.
"""

import csv
from collections import OrderedDict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
T = np.linspace(60.1522, 94.9011, 129)
K = np.arange(129)

wells = OrderedDict()
for r in csv.DictReader(open(HERE / "melt_curve.csv", encoding="utf-8")):
    wells.setdefault(r["Well Position"], []).append(r)

# 1. seeds
first = {}
for w, rows in wells.items():
    k0 = int(rows[0]["Reading"]) - 1
    first[w] = (k0, np.array([(float(r["Derivative"]) - 55000) / 1400 for r in rows[:3]]))
seeds = {w: [] for w in wells}
for seed in range(100000):
    z = np.random.RandomState(seed).standard_normal(5)
    for w, (k0, target) in first.items():
        if np.abs(z[k0:k0 + 3] - target).max() < 1e-5:
            seeds[w].append(seed)
for w, s in seeds.items():
    assert len(s) == 1, (w, s)
print(f"seeds: one match among 0-99,999 for each of {len(seeds)} wells; range {min(s[0] for s in seeds.values())}"
      f"-{max(s[0] for s in seeds.values())}")


# 2. Tm
def max_miss(seed, rows, tms):
    k = np.array([int(r["Reading"]) - 1 for r in rows])
    d_pub = np.array([float(r["Derivative"]) for r in rows])
    f_pub = np.array([float(r["Fluorescence"]) for r in rows])
    z = np.random.RandomState(seed).standard_normal(258)
    tt = T[k][None, :] - tms[:, None]
    d = 55000 + 1400 * z[k] + 130000 * np.exp(-0.5 * (tt / 1.15) ** 2)
    f = 440000 - 2200 * k + 1900 * z[k + 129] + 280000 / (1 + np.exp(-1.7 * tt))
    return np.maximum(np.abs(d - d_pub).max(1), np.abs(f - f_pub).max(1))


out = []
for w, rows in wells.items():
    seed = seeds[w][0]
    centre = 82.85
    for half_width, step in ((1.0, 1e-3), (2e-3, 1e-6), (1e-5, 1e-9), (3e-9, 1e-12)):
        grid = centre + np.arange(-half_width, half_width + step / 2, step)
        miss = max_miss(seed, rows, grid)
        centre = float(grid[np.argmin(miss)])
    # the interval of reproducing Tm values, on a 1e-11 grid around the best point
    grid = centre + np.arange(-4e-8, 4e-8 + 5e-12, 1e-11)
    miss = max_miss(seed, rows, grid)
    ok = grid[miss <= 0.005]
    if len(ok):
        lo, hi = float(ok.min()), float(ok.max())
        tm = float(ok[np.argmin(np.abs(ok - (lo + hi) / 2))])   # the reproducing point nearest the middle
    else:
        lo = hi = tm = centre
    out.append((w, seed, tm, lo, hi, float(miss.min())))

n_ok = sum(1 for o in out if o[5] <= 0.005)
print(f"Tm: {n_ok} of {len(out)} wells have a Tm at which every Derivative and Fluorescence cell is reproduced")
for o in out:
    if o[5] > 0.005:
        print(f"   {o[0]}: best Tm {o[2]:.10f} leaves a largest miss of {o[5]:.6f}")
widths = [o[4] - o[3] for o in out]
print(f"width of the reproducing Tm interval: {min(widths):.1e} to {max(widths):.1e} degC")


def gene(col):
    return "CD36" if col < 10 else "Actin"   # plate map in sheet "7A Ct Values": columns 2-9 CD36, 12-19 Actin


def group(row, col):
    top = row <= "E"                         # plate map: group labels at rows A and F
    if col in (2, 3, 4, 12, 13, 14):
        return "Sham" if top else "IR+Saline"
    return "IR+AAV-CD36KD" if top else "IR+Plt-AAV-CD36KD"


with open(HERE / "well_parameters.csv", "w", newline="", encoding="utf-8") as f:
    wr = csv.writer(f)
    wr.writerow(["Well Position", "gene (plate map)", "group (plate map)", "seed", "Tm", "Tm_low", "Tm_high"])
    for w, seed, tm, lo, hi, _ in out:
        wr.writerow([w, gene(int(w[1:])), group(w[0], int(w[1:])), seed, repr(tm), repr(lo), repr(hi)])
print("wrote well_parameters.csv")
