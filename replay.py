"""Regenerate the Zmmyb127-1 and Zmmyb127-2 aleurone-cell measurements of Fig. 1d from NumPy's
legacy random stream (seed 42), using the WT column of the same table as its parameters.

Paper: Shi J., Li Z., Wang Z., Pan S., Wu X., Wang X., Ye Y., Xu Z., He J., Zhang Z. "ZmMYB127
controls maize endosperm filling via dual-transcriptional regulation to improve grain yield and
quality". Nature Plants 12(3): 617-634 (2026). https://doi.org/10.1038/s41477-026-02238-3

Source data: Source Data file 41477_2026_2238_MOESM8_ESM.xlsx, sheet "Fig. 1", transcribed to
Nature-Plants-2026-PMC13013031-10.1038--s41477-026-02238-3-aleurone-cell-measurements.csv.

The recipe (one program, drawn in this order, one seed):

    rs = np.random.RandomState(42)
    rs.normal(0, 1, 300)                         # 300 draws whose use is not identified
    for each mutant, Zmmyb127-1 and then Zmmyb127-2, with no draws in between:
        width  = rs.normal(mean_WT_width,  sd_WT_width,  50)
        height = rs.normal(mean_WT_height, sd_WT_height, 50)
        u      = rs.uniform(0.7, 0.96, 50)
        area   = round(u * width * height, 3)          # unrounded width and height
        printed width, height = round(width, 3), round(height, 3)
        Bounding Rectangle Area = printed width * printed height
        Rectangularity          = area / Bounding Rectangle Area

mean_WT / sd_WT are the mean and population SD (ddof = 0) of the WT columns of Fig. 1d.

Run:  python replay.py      (needs only numpy; exits non-zero if a claimed cell fails)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CSV = HERE / "Nature-Plants-2026-PMC13013031-10.1038--s41477-026-02238-3-aleurone-cell-measurements.csv"

AREA = "Area (μm2)"
WID = "Bounding Rectangle Width (μm)"
HEI = "Bounding Rectangle Height (μm)"
BRA = "Bounding Rectangle Area (μm2)"
REC = "Rectangularity"

# --- the published values -------------------------------------------------------------------
table = {}
for r in csv.DictReader(open(CSV, encoding="utf-8")):
    table.setdefault((r["Figure"], r["Genotype"]), []).append(r)


def column(fig, genotype, name):
    return np.array([float(r[name]) for r in table[(fig, genotype)]])


wt_w, wt_h = column("Fig. 1d", "WT", WID), column("Fig. 1d", "WT", HEI)
mean_w, sd_w = wt_w.mean(), wt_w.std()      # np.std: population SD (ddof = 0)
mean_h, sd_h = wt_h.mean(), wt_h.std()

# --- the generating recipe ------------------------------------------------------------------
rs = np.random.RandomState(42)
rs.normal(0, 1, 300)                                    # prefix, purpose unknown (stream 0-299)
gen = {}
for genotype in ("Zmmyb127-1", "Zmmyb127-2"):
    w = rs.normal(mean_w, sd_w, 50)
    h = rs.normal(mean_h, sd_h, 50)
    u = rs.uniform(0.7, 0.96, 50)
    gen[genotype] = dict(w=w, h=h, u=u, area=u * w * h)

# Sheet rows whose printed width or height differs from the generated value.  They are
# set aside, not claimed; checks.py tabulates how they differ.  Everything else must reproduce.
EDITED = {
    "Zmmyb127-1": {WID: [8, 11, 13, 14, 19, 24, 33, 36, 50, 51, 53, 54],
                   HEI: [6, 8, 11, 19, 24, 36, 41, 50, 51, 53]},
    "Zmmyb127-2": {WID: [6, 16, 17, 18, 21, 24, 26, 32, 38, 49, 52],
                   HEI: [23, 26, 49]},
}
EDITED = {g: {c: [n - 5 for n in rows] for c, rows in d.items()} for g, d in EDITED.items()}  # sheet row -> 0-based index


def reproduced(pub, generated):
    """published == generated rounded to the printed 3 decimals"""
    return abs(pub - round(generated, 3)) < 1e-9


out, fails = [], 0
tally = {}
for genotype, g in gen.items():
    rows = table[("Fig. 1d", genotype)]
    w3, h3 = np.round(g["w"], 3), np.round(g["h"], 3)
    bra_gen = w3 * h3                                       # product of the printed (rounded) values
    rec_gen = np.round(g["area"], 3) / bra_gen
    cols = {
        WID: (g["w"], lambda i: reproduced(float(rows[i][WID]), g["w"][i])),
        HEI: (g["h"], lambda i: reproduced(float(rows[i][HEI]), g["h"][i])),
        AREA: (g["area"], lambda i: reproduced(float(rows[i][AREA]), g["area"][i])),
        BRA: (bra_gen, lambda i: abs(float(rows[i][BRA]) - bra_gen[i]) < 1e-9),
        REC: (rec_gen, lambda i: abs(float(rows[i][REC]) - rec_gen[i]) < 1e-12),
    }
    for i, r in enumerate(rows):
        rec = {"Figure": "Fig. 1d", "Genotype": genotype, "Cell": r["Cell"], "Sheet row": r["Sheet row"]}
        edited_row = i in EDITED[genotype][WID] or i in EDITED[genotype][HEI]
        for name, (arr, test) in cols.items():
            pub = float(r[name])
            ok = test(i)
            # expected to reproduce: width/height unless listed as edited; area always; the two
            # derived columns on rows whose width and height both reproduce
            if name in (WID, HEI):
                expect = i not in EDITED[genotype][name]
            elif name == AREA:
                expect = True
            else:
                expect = not edited_row
            k = tally.setdefault((genotype, name), [0, 0, 0])
            k[0] += expect and ok          # claimed and reproduced
            k[1] += expect                 # claimed
            k[2] += (not expect) and ok    # set-aside cell that reproduces anyway
            if expect and not ok:
                fails += 1
            if (not expect) and ok:
                fails += 1                 # the documented list of edited cells must be exact
            d = pub - arr[i]
            rec[f"{name}_published"] = r[name]
            rec[f"{name}_generated"] = repr(float(arr[i]))
            rec[f"{name}_diff"] = "0" if d == 0 else f"{d:.2e}"
        out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

ok_total = n_total = 0
print(f"WT parameters: width mean {mean_w:.5f} sd {sd_w:.5f}; height mean {mean_h:.5f} sd {sd_h:.5f}")
for (genotype, name), (a, n, extra) in tally.items():
    print(f"{genotype:11s} {name:34s} {a:3d} of {n:3d} claimed cells reproduced"
          + (f"; {extra} set-aside cell(s) also match" if extra else ""))
    ok_total += a
    n_total += n
print(f"\n{ok_total} of {n_total} claimed cells reproduced.")
sys.exit(0 if fails == 0 and ok_total == n_total else 1)
