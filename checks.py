"""Consistency checks on the Fig. 1d / 1e source data. Run after replay.py (needs numpy and scipy).

Everything printed here is quoted in README.md.
"""

import csv
import re
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
CSV = HERE / "Nature-Plants-2026-PMC13013031-10.1038--s41477-026-02238-3-aleurone-cell-measurements.csv"
AREA, WID, HEI = "Area (μm2)", "Bounding Rectangle Width (μm)", "Bounding Rectangle Height (μm)"
BRA, REC = "Bounding Rectangle Area (μm2)", "Rectangularity"

table = {}
for r in csv.DictReader(open(CSV, encoding="utf-8")):
    table.setdefault((r["Figure"], r["Genotype"]), []).append(r)
col = lambda fig, g, name: np.array([float(r[name]) for r in table[(fig, g)]])
sheet_row = lambda fig, g: [int(r["Sheet row"]) for r in table[(fig, g)]]

# ---- regenerate (same recipe as replay.py, repeated so this script stands alone) ----
mean_w, sd_w = col("Fig. 1d", "WT", WID).mean(), col("Fig. 1d", "WT", WID).std()
mean_h, sd_h = col("Fig. 1d", "WT", HEI).mean(), col("Fig. 1d", "WT", HEI).std()
rs = np.random.RandomState(42)
rs.normal(0, 1, 300)
gen = {}
for g in ("Zmmyb127-1", "Zmmyb127-2"):
    w, h = rs.normal(mean_w, sd_w, 50), rs.normal(mean_h, sd_h, 50)
    u = rs.uniform(0.7, 0.96, 50)
    gen[g] = dict(w=w, h=h, u=u)

print("1. Parameters of the generator = statistics of the WT columns of Fig. 1d")
print(f"   WT width : mean {mean_w:.5f}  population SD {sd_w:.5f}  (sample SD {col('Fig. 1d','WT',WID).std(ddof=1):.5f})")
print(f"   WT height: mean {mean_h:.5f}  population SD {sd_h:.5f}  (sample SD {col('Fig. 1d','WT',HEI).std(ddof=1):.5f})")
rs2 = np.random.RandomState(42)
rs2.normal(0, 1, 300)
w1 = rs2.normal(mean_w, col("Fig. 1d", "WT", WID).std(ddof=1), 50)
print(f"   with the sample SD (ddof = 1) instead, {int((np.abs(col('Fig. 1d', 'Zmmyb127-1', WID) - np.round(w1, 3)) < 1e-9).sum())} of 50 Zmmyb127-1 widths reproduce "
      f"(population SD: {int((np.abs(col('Fig. 1d', 'Zmmyb127-1', WID) - np.round(gen['Zmmyb127-1']['w'], 3)) < 1e-9).sum())} of 50)")
print("   the screen's per-block fits were 13.2998-13.3 + 2.3462-2.3465 z (width) and 15.9704-15.971 + 3.679-3.6791 z (height)")

print("\n2. Area = round(u * generated width * generated height, 3), u ~ uniform(0.7, 0.96)")
for g, d in gen.items():
    area = col("Fig. 1d", g, AREA)
    full = np.round(d["u"] * d["w"] * d["h"], 3)
    printed = np.round(d["u"] * col("Fig. 1d", g, WID) * col("Fig. 1d", g, HEI), 3)
    print(f"   {g}: {int((np.abs(area - full) < 1e-9).sum())} of 50 areas equal it with the generated (unrounded) "
          f"width and height; {int((np.abs(area - printed) < 1e-9).sum())} of 50 if the printed width and height are used")

print("\n3. Cells whose printed width or height differs from round(generated, 3)  (set aside by replay.py)")
n_edit = n_cells = n_mult = n_pos = 0
for g, d in gen.items():
    for name, arr in ((WID, d["w"]), (HEI, d["h"])):
        pub = col("Fig. 1d", g, name)
        rows = sheet_row("Fig. 1d", g)
        diff = pub - np.round(arr, 3)
        bad = np.where(np.abs(diff) > 1e-9)[0]
        n_edit += len(bad)
        n_cells += 50
        print(f"   {g} {name}: {len(bad)} of 50 differ")
        for i in bad:
            s = diff[i]
            tag = "multiple of 0.1" if abs(s - round(s, 1)) < 1e-6 else ""
            n_mult += bool(tag)
            n_pos += s > 0
            print(f"      row {rows[i]:3d}: published {pub[i]:7.3f}  generated {arr[i]:9.4f}  published - generated = {s:+.3f} {tag}")
print(f"   total: {n_edit} of {n_cells} width/height cells differ; the rest are equal at 3 decimals")
print(f"   {n_mult} of the {n_edit} differences are exact multiples of 0.1 (positive: {n_pos})")

print("\n3b. Mean width / height of the 50 cells, Fig. 1d")
for g in ("WT", "Zmmyb127-1", "Zmmyb127-2"):
    print(f"   {g:11s}: width {col('Fig. 1d', g, WID).mean():.2f}  height {col('Fig. 1d', g, HEI).mean():.2f}")

print("\n4. Derived columns, all 300 table rows (Fig. 1d and 1e, WT and mutants)")
for fig in ("Fig. 1d", "Fig. 1e"):
    for g in ("WT", "Zmmyb127-1", "Zmmyb127-2"):
        a, w, h, b, r = (col(fig, g, c) for c in (AREA, WID, HEI, BRA, REC))
        print(f"   {fig} {g:11s}: BR area = width x height in {int((np.abs(b - w * h) < 1e-9).sum())}/50 rows; "
              f"Rectangularity = Area / BR area in {int((np.abs(r - a / b) < 1e-12).sum())}/50; "
              f"Rectangularity range {r.min():.3f}-{r.max():.3f}; width printed with "
              f"{'at most 3 decimals' if all(len(x[WID].split('.')[-1]) <= 3 for x in table[(fig, g)]) else 'full float precision'}")

print("\n5. Rectangularity: the uniform(0.7, 0.96) draw behind each area vs the printed value")
for g, d in gen.items():
    r = col("Fig. 1d", g, REC)
    inrange = int(((r >= 0.7) & (r <= 0.96)).sum())
    close = int((np.abs(r - d["u"]) < 1e-3).sum())
    print(f"   {g}: {inrange} of 50 printed rectangularities lie in [0.7, 0.96]; {close} are within 0.001 of the draw "
          f"(the remainder differ because width/height were edited or rounded to 3 decimals before Area / BR area)")

print("\n6. Stream bookkeeping: normals as one stream")
z = np.random.RandomState(42).standard_normal(540)
for g, start in (("Zmmyb127-1", 300), ("Zmmyb127-2", 438)):
    pw = (col("Fig. 1d", g, WID) - mean_w) / sd_w
    ph = (col("Fig. 1d", g, HEI) - mean_h) / sd_h
    print(f"   {g}: published width/height z-scores vs standalone stream[{start}:{start + 50}] / [{start + 50}:{start + 100}]: "
          f"{int((np.abs(pw - z[start:start + 50]) < 1e-3).sum())} and {int((np.abs(ph - z[start + 50:start + 100]) < 2e-3).sum())} of 50 within tolerance")
u = np.random.RandomState(42).random_sample(800)
for n, label in ((400, "after Zmmyb127-1 width and height (400 normals)"), (538, "after Zmmyb127-2 width and height (538 normals)")):
    r2 = np.random.RandomState(42)
    r2.standard_normal(n)
    print(f"   next uniform double {label}: index {int(np.where(u == r2.random_sample())[0][0])} "
          f"(Zmmyb127-1 u occupies 526-575, Zmmyb127-2 u occupies 704-753 in the all-doubles stream)")

for g, start in (("Zmmyb127-1", 526), ("Zmmyb127-2", 704)):
    print(f"   {g}: uniform(0.7, 0.96) draws equal 0.7 + 0.26 * random_sample()[{start}:{start + 50}]: "
          f"{bool(np.allclose(gen[g]['u'], 0.7 + 0.26 * u[start:start + 50], rtol=0, atol=1e-12))}")

print("\n7. P values printed in the sheet vs recomputed from the table values")
P = {"Fig. 1d": ("0.09", "0.11"), "Fig. 1e": ("7.8×10-17", "9.9×10-16")}
for fig in ("Fig. 1d", "Fig. 1e"):
    wt = col(fig, "WT", REC)
    for g, printed in zip(("Zmmyb127-1", "Zmmyb127-2"), P[fig]):
        x = col(fig, g, REC)
        welch = stats.ttest_ind(wt, x, equal_var=False).pvalue
        student = stats.ttest_ind(wt, x).pvalue
        print(f"   {fig} {g} vs WT rectangularity: printed {printed}; Welch {welch:.3g}; Student (equal variances) {student:.3g}")

print("\n8. Fig. 1e: seed 42 and any seed 0-99, normal draws with the mean/SD of any column of the table (full-precision first value)")
cands = {}
for (fig, g), rows in table.items():
    for c in (AREA, WID, HEI, REC):
        a = np.array([float(r[c]) for r in rows])
        cands[(fig, g, c)] = (a.mean(), a.std())
hits = 0
targets = [float(table[("Fig. 1e", "Zmmyb127-2")][0][c]) for c in (WID, HEI)]
for seed in range(100):
    zz = np.random.RandomState(seed).standard_normal(3000)
    zs = np.sort(zz)
    for t in targets:
        for a, b in cands.values():
            z0 = (t - a) / b
            j = np.searchsorted(zs, z0)
            hits += sum(1 for jj in (j - 1, j) if 0 <= jj < len(zs) and abs(zs[jj] - z0) < 1e-8)
print(f"   matches of the first Zmmyb127-2 Fig. 1e width/height value: {hits}")
