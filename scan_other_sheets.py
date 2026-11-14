"""Look for runs of 16 consecutive numbers in every sheet of the Source Data workbook that follow
the seed-42 normal or uniform stream (any affine map), by correlation with every window of the
first 6000 normal / 8000 uniform draws. Needs numpy and openpyxl; reads sources/ (not committed).
Output is saved in screen/other_sheets_scan.txt.
"""
from pathlib import Path

import numpy as np
import openpyxl
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "41477_2026_2238_MOESM8_ESM.xlsx", data_only=True)
zs = np.random.RandomState(42).standard_normal(6000)
us = np.random.RandomState(42).random_sample(8000)
n = 16


def windows(s):
    w = sliding_window_view(s, n)
    return (w - w.mean(1, keepdims=True)) / w.std(1, keepdims=True)


WZ, WU = windows(zs), windows(us)
hits, n_runs = {}, 0
for ws in wb:
    for c in range(1, ws.max_column + 1):
        cur, runs = [], []
        for r in range(1, ws.max_row + 1):
            v = ws.cell(r, c).value
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                cur.append((r, float(v)))
            else:
                if len(cur) >= n:
                    runs.append(cur)
                cur = []
        if len(cur) >= n:
            runs.append(cur)
        for run in runs:
            n_runs += 1
            arr = np.array([v for _, v in run])
            for s in range(0, len(arr) - n + 1, 4):
                x = arr[s:s + n]
                if x.std() == 0:
                    continue
                xc = (x - x.mean()) / x.std()
                for name, W in (("normal", WZ), ("uniform", WU)):
                    cc = W @ xc / n
                    i = int(np.argmax(cc))
                    if cc[i] > 0.99:
                        hits.setdefault(ws.title, []).append(
                            f"{openpyxl.utils.get_column_letter(c)}{run[s][0]}..{run[s][0] + n - 1} ~ {name}[{i}] r={cc[i]:.4f}")
print(f"{n_runs} numeric runs of length >= {n} in {len(wb.sheetnames)} sheets; windows of {n} values with correlation > 0.99 "
      "to seed-42 draws, per sheet:")
for ws in wb:
    print(f"  {ws.title}: {len(hits.get(ws.title, []))}")
for t, hs in hits.items():
    print(f"\n{t}: columns with hits: {sorted({h.split('..')[0].rstrip('0123456789') for h in hs})}")
