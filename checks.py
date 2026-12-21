"""Consistency checks on the Figure 7 source data that need no random-number generator.

Reads melt_curve.csv (sheet "7A Melt Curve"), well_parameters.csv and ct_values.csv
(sheet "7A Ct Values"). NumPy and SciPy only.
"""

import csv
from collections import OrderedDict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent

wells = OrderedDict()
for r in csv.DictReader(open(HERE / "melt_curve.csv", encoding="utf-8")):
    wells.setdefault(r["Well Position"], []).append(r)


def col(rows, name):
    return np.array([float(r[name]) for r in rows])


params = {r["Well Position"]: r for r in csv.DictReader(open(HERE / "well_parameters.csv", encoding="utf-8"))}
n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {text}")


# 1. Layout
lengths = {w: len(v) for w, v in wells.items()}
temps = {tuple(col(v, "Temperature")[-127:]) for v in wells.values()}
a2 = [int(r["Reading"]) for r in wells["A2"]]
obs("Layout of the melt-curve sheet")
print(f"   {len(wells)} wells; {sum(lengths.values())} rows; {sum(1 for n in lengths.values() if n == 129)} wells have "
      f"129 readings; A2 has {lengths['A2']} (readings {a2[0]}-{a2[-1]})")
print(f"   distinct Temperature sequences across wells (readings 3-129): {len(temps)}")
T = col(wells["A18"], "Temperature")
print(f"   Temperature step: min {np.diff(T).min():.6f}, max {np.diff(T).max():.6f} degC; "
      f"largest |Temperature - linspace(60.1522, 94.9011, 129)| = {np.abs(T - np.linspace(60.1522, 94.9011, 129)).max():.1e}")

# 2. Derivative vs Fluorescence
obs("The Derivative column is not the derivative of the Fluorescence column")
r_all, rise_all, rmax = [], [], []
for w, v in wells.items():
    t, f, d = col(v, "Temperature"), col(v, "Fluorescence"), col(v, "Derivative")
    neg_dfdt = -np.gradient(f, t)
    r_all.append(np.corrcoef(neg_dfdt, d)[0, 1])
    j = int(np.argmax(d))
    rise_all.append(f[min(j + 5, len(f) - 1)] - f[max(j - 5, 0)])
print(f"   correlation of Derivative with -dF/dT (central differences), per well: "
      f"{min(r_all):.2f} to {max(r_all):.2f} (median {np.median(r_all):.2f})")
print(f"   Fluorescence change from 5 readings before to 5 readings after the Derivative maximum: "
      f"{min(rise_all):+,.0f} to {max(rise_all):+,.0f} (positive in {sum(x > 0 for x in rise_all)} of {len(rise_all)} wells)")

# 3. Same shape in every well
obs("Every well has the same baseline, noise level and peak size")
base_mean, base_sd, peak_max, slope = [], [], [], []
for w, v in wells.items():
    k = np.array([int(r["Reading"]) for r in v])
    d, f = col(v, "Derivative"), col(v, "Fluorescence")
    flat = (k <= 50) | (k >= 115)
    base_mean.append(d[flat].mean())
    base_sd.append(d[flat].std(ddof=1))
    peak_max.append(d.max())
    early = k <= 50
    slope.append(np.polyfit(k[early], f[early], 1)[0])
print(f"   Derivative, readings 1-50 and 115-129: mean {min(base_mean):,.0f} to {max(base_mean):,.0f}; "
      f"SD {min(base_sd):,.0f} to {max(base_sd):,.0f}")
print(f"   Derivative maximum per well: {min(peak_max):,.0f} to {max(peak_max):,.0f}")
print(f"   Fluorescence slope over readings 1-50: {min(slope):,.1f} to {max(slope):,.1f} per reading")

# 4. Tm by gene
obs("The melt temperature follows the gene in the plate map of sheet '7A Ct Values'")
for gene in ("CD36", "Actin"):
    tm = np.array([float(p["Tm"]) for p in params.values() if p["gene (plate map)"] == gene])
    peak_t = [col(wells[w], "Temperature")[np.argmax(col(wells[w], "Derivative"))]
              for w, p in params.items() if p["gene (plate map)"] == gene]
    print(f"   {gene}: {len(tm)} wells; fitted Tm mean {tm.mean():.3f}, SD {tm.std(ddof=1):.3f}, "
          f"range {tm.min():.3f}-{tm.max():.3f}; temperature of the Derivative maximum {min(peak_t):.3f}-{max(peak_t):.3f}")
widths = [float(p["Tm_high"]) - float(p["Tm_low"]) for p in params.values()]
print(f"   width of the Tm interval that reproduces each well: {min(widths):.0e} to {max(widths):.0e} degC")

# 5. Wells that share a seed
obs("Wells that share a seed share their noise")
by_seed = {}
for w, p in params.items():
    by_seed.setdefault(p["seed"], []).append(w)
for seed, ws in by_seed.items():
    if len(ws) > 1:
        a, b = wells[ws[0]], wells[ws[1]]
        same_d = sum(x["Derivative"] == y["Derivative"] for x, y in zip(a, b))
        same_f_dev = np.allclose(np.diff(col(a, "Fluorescence")[:50]), np.diff(col(b, "Fluorescence")[:50]), atol=0.011)
        print(f"   seed {seed}: wells {ws[0]} and {ws[1]}: {same_d} of {len(a)} Derivative cells identical; "
              f"Fluorescence reading-to-reading changes over readings 1-50 equal to within 0.01: {same_f_dev}")

# 6. Ct values and the 7A Stats sheet
obs("Ct values: Delta Ct group means and Welch's ANOVA against the '7A Stats' sheet")
ct = list(csv.DictReader(open(HERE / "ct_values.csv", encoding="utf-8")))
mean_ct = {}
for r in ct:
    mean_ct[(r["gene"], r["Group"], r["Bio Rep"])] = np.mean([float(r[f"Tech Rep {i}"]) for i in (1, 2, 3)])
groups = ["Sham", "IR+Saline", "IR+AAV-CD36KD", "IR+Plt-AAV-CD36KD"]
dct = {g: np.array([mean_ct[("CD36", g, f"Bio {i}")] - mean_ct[("Actin", g, f"Bio {i}")] for i in range(1, 6)])
       for g in groups}
print("   Delta Ct means (sheet '7A Stats' prints Sham 4.815, IR+Saline 4.853, IR+AAV-CD36KD 5.734, "
      "IR+Plt-AAV-CD36KD 7.134):")
print("   " + ", ".join(f"{g} {dct[g].mean():.3f}" for g in groups))
# Welch's ANOVA
n = np.array([len(dct[g]) for g in groups])
m = np.array([dct[g].mean() for g in groups])
v = np.array([dct[g].var(ddof=1) for g in groups])
wgt = n / v
mw = (wgt * m).sum() / wgt.sum()
k = len(groups)
lam = ((1 - wgt / wgt.sum()) ** 2 / (n - 1)).sum()
W = ((wgt * (m - mw) ** 2).sum() / (k - 1)) / (1 + 2 * (k - 2) / (k ** 2 - 1) * lam)
df2 = (k ** 2 - 1) / (3 * lam)
p = stats.f.sf(W, k - 1, df2)
print(f"   Welch's ANOVA: W = {W:.2f} ({k - 1}, {df2:.3f}), p = {p:.1e} "
      "(sheet: W (DFn, DFd) 31.17 (3.000, 8.325), P value <0.0001)")
print("   The Rel. Exp column subtracts the constant 4.8 from every Delta Ct (formula '=G30-4.8'); "
      f"the Sham Delta Ct mean is {dct['Sham'].mean():.4f}")

print(f"\n{n_obs} observations.")
