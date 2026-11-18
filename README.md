# Reproducing data in "ZmMYB127 controls maize endosperm filling via dual-transcriptional regulation to improve grain yield and quality" with a random number generator

**Summary**

- In the paper's Source Data workbook (sheet "Fig. 1", panel d, 10 DAP), the Zmmyb127-1 and Zmmyb127-2 columns of "Bounding Rectangle Width", "Bounding Rectangle Height" and "Area" are reproduced by one seeded NumPy program (`np.random.seed(42)`): 412 of 412 claimed cells (100 areas, 164 widths and heights, and 148 derived cells) equal the generated values at the printed precision.
- The recipe is: widths and heights are `np.random.normal` draws whose mean and standard deviation are those of the **WT columns of the same table**; Rectangularity is a `np.random.uniform(0.7, 0.96)` draw; Area is that draw times the generated width times height.
- The paper presents these columns as ImageJ measurements of 50 aleurone cells per genotype ("n = 50 independent AL cells (d,e)"). It does not say they were simulated.
- 36 of the 200 printed widths and heights differ from the generated values, most by an exact multiple of 0.1; the Area of those rows still equals the draw-based value, and the derived columns are recomputed from the printed numbers.

## Paper

Jian Shi, Zhiqiang Li, Zeyu Wang, Shuxing Pan, Xu Wu, Xi Wang, Yafeng Ye, Zhuoping Xu, Junjun He, Zhiyong Zhang. "ZmMYB127 controls maize endosperm filling via dual-transcriptional regulation to improve grain yield and quality". *Nature Plants* 12(3): 617–634 (2026). DOI: [10.1038/s41477-026-02238-3](https://doi.org/10.1038/s41477-026-02238-3). Europe PMC: [PMC13013031](https://europepmc.org/article/PMC/PMC13013031).

## Table or Dataset

Source Data workbook `41477_2026_2238_MOESM8_ESM.xlsx`, sheet "Fig. 1", two tables of 50 rows × 3 genotypes (WT, Zmmyb127-1, Zmmyb127-2) × 5 columns: Area (μm2), Bounding Rectangle Width (μm), Bounding Rectangle Height (μm), Bounding Rectangle Area (μm2), Rectangularity. Table "Fig. 1d" is the 10-DAP stage (rows 5–54), "Fig. 1e" the 16-DAP stage (rows 61–110). They are transcribed in full in `Nature-Plants-2026-PMC13013031-10.1038--s41477-026-02238-3-aleurone-cell-measurements.csv` (300 rows) and the four printed p values in `p_values.csv`.

What the paper says (Methods, "Light and transmission electron microscopy of developing endosperms"): "The degree of aleurone cell disorganization and the thicknesses of the aleurone layer and sub-aleurone layer were quantified using ImageJ. Aleurone cell disorganization was measured as rectangularity, calculated as: Rectangularity = Area/(Bounding Rectangle Width × Bounding Rectangle Height)." Fig. 1 legend: "Cytological analysis of AL cells at 10 DAP (d) and 16 DAP (e)", with "quantitative analysis of AL cell rectangularity" among the panels, and "n = 50 independent AL cells (d,e)". Results: "the AL cells of Zmmyb127 mutant lines displayed normal morphology comparable to those of the WT at 10 DAP (Fig. 1d)". Data availability: "All data supporting the findings of this study are available within the main text or its Supplementary Information." and "Source data are provided with this paper." Nothing in the Methods, legends or data availability statement mentions simulated or generated values.

## Finding

```python
import numpy as np
rs = np.random.RandomState(42)                       # np.random.seed(42)
rs.normal(0, 1, 300)                                 # 300 draws, use not identified
for mutant in ("Zmmyb127-1", "Zmmyb127-2"):          # in this order, no draws in between
    width  = rs.normal(mean_WT_width,  sd_WT_width,  50)   # WT = Fig. 1d WT column,
    height = rs.normal(mean_WT_height, sd_WT_height, 50)   # np.mean and np.std (ddof = 0)
    rect   = rs.uniform(0.7, 0.96, 50)
    area   = np.round(rect * width * height, 3)            # unrounded width and height
    # printed: round(width, 3), round(height, 3)
    # Bounding Rectangle Area = printed width * printed height
    # Rectangularity          = area / Bounding Rectangle Area
```

- Parameters: WT width mean 13.29992, SD 2.34626; WT height mean 15.97042, SD 3.67906 (population SD; with the sample SD, 2.37009, only 1 of 50 Zmmyb127-1 widths reproduces).
- Widths, heights: 38 + 40 of the Zmmyb127-1 cells and 39 + 47 of the Zmmyb127-2 cells equal the generated value rounded to 3 decimals. The 100 Areas all equal `round(rect × generated width × generated height, 3)`; with the printed widths and heights only 3 of 100 do.
- Bounding Rectangle Area and Rectangularity are products and quotients of printed values in all 300 table rows. They are claimed only for the 74 mutant rows whose width and height both reproduce (36 + 38).
- The screen flagged 113 values of the width, height and Rectangularity columns in nine blocks (93 exact, 20 only within its tolerance). The 20 Rectangularity values are the derived column: it follows the draw, but it is Area / BR area computed from rounded values.
- The paper does not say these values were simulated, and the sheet gives no sign of it.

Run `python replay.py`; it writes `compare.csv` and ends with: `412 of 412 claimed cells reproduced.`

## Published vs generated values

Zmmyb127-1, Fig. 1d (cells 1–4 and 50; bold = not reproduced, see "Not explained"). Generated values are shown at the printed precision; `compare.csv` holds all 100 rows with exact floats.

<table>
<tr><th rowspan="2">Cell</th><th colspan="2">Area (μm2)</th><th colspan="2">Bounding Rectangle Width (μm)</th><th colspan="2">Bounding Rectangle Height (μm)</th><th colspan="2">Bounding Rectangle Area (μm2)</th><th colspan="2">Rectangularity</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>156.990</td><td>156.990</td><td>11.355</td><td>11.355</td><td>17.114</td><td>17.114</td><td>194.3295</td><td>194.3295</td><td>0.80785</td><td>0.80785</td></tr>
<tr><td>2</td><td>197.762</td><td>197.762</td><td>11.986</td><td>11.986</td><td><b>21.898</b></td><td><b>21.398</b></td><td><b>262.4694</b></td><td><b>256.4764</b></td><td><b>0.75347</b></td><td><b>0.77107</b></td></tr>
<tr><td>3</td><td>205.754</td><td>205.754</td><td>15.053</td><td>15.053</td><td>19.126</td><td>19.126</td><td>287.9037</td><td>287.9037</td><td>0.71466</td><td>0.71466</td></tr>
<tr><td>4</td><td>209.573</td><td>209.573</td><td><b>15.732</b></td><td><b>14.732</b></td><td><b>15.982</b></td><td><b>15.382</b></td><td><b>251.4288</b></td><td><b>226.6076</b></td><td><b>0.83353</b></td><td><b>0.92483</b></td></tr>
<tr><td>50</td><td>248.739</td><td>248.739</td><td><b>14.399</b></td><td><b>12.799</b></td><td>20.524</td><td>20.524</td><td><b>295.5251</b></td><td><b>262.6867</b></td><td><b>0.84168</b></td><td><b>0.94690</b></td></tr>
</table>

Zmmyb127-2, Fig. 1d (cells 1–3, 12 and 50):

<table>
<tr><th rowspan="2">Cell</th><th colspan="2">Area (μm2)</th><th colspan="2">Bounding Rectangle Width (μm)</th><th colspan="2">Bounding Rectangle Height (μm)</th><th colspan="2">Bounding Rectangle Area (μm2)</th><th colspan="2">Rectangularity</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>147.827</td><td>147.827</td><td>9.303</td><td>9.303</td><td>22.178</td><td>22.178</td><td>206.3219</td><td>206.3219</td><td>0.71649</td><td>0.71649</td></tr>
<tr><td>2</td><td>242.259</td><td>242.259</td><td><b>13.070</b></td><td><b>13.170</b></td><td>19.214</td><td>19.214</td><td><b>251.1270</b></td><td><b>253.0484</b></td><td><b>0.96469</b></td><td><b>0.95736</b></td></tr>
<tr><td>3</td><td>177.439</td><td>177.439</td><td>14.201</td><td>14.201</td><td>15.941</td><td>15.941</td><td>226.3781</td><td>226.3781</td><td>0.78382</td><td>0.78382</td></tr>
<tr><td>12</td><td>110.832</td><td>110.832</td><td><b>11.815</b></td><td><b>10.815</b></td><td>10.883</td><td>10.883</td><td><b>128.5826</b></td><td><b>117.6996</b></td><td><b>0.86195</b></td><td><b>0.94165</b></td></tr>
<tr><td>50</td><td>123.297</td><td>123.297</td><td>10.762</td><td>10.762</td><td>14.556</td><td>14.556</td><td>156.6517</td><td>156.6517</td><td>0.78708</td><td>0.78708</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Parameters from WT.** The generator's mean and SD equal the mean and population SD of the WT width and height columns in the same table (13.29992 / 2.34626 and 15.97042 / 3.67906).
2. **Area uses unrounded inputs.** 50 of 50 areas per mutant equal `round(rect × w × h, 3)` with the generated, unrounded w and h; with the printed w and h, 2 of 50 (Zmmyb127-1) and 1 of 50 (Zmmyb127-2).
3. **Edited cells.** 36 of 200 widths and heights differ from the generated value: Zmmyb127-1 12 widths and 10 heights, Zmmyb127-2 11 widths and 3 heights. 27 of the 36 differences are exact multiples of 0.1 (26 positive, from +0.1 to +5.5). The Area in those rows still follows the generated values.
4. **Derived columns.** In every one of the 300 rows (both stages, all genotypes) Bounding Rectangle Area equals width × height of the printed values and Rectangularity equals Area / Bounding Rectangle Area to floating-point precision.
5. **Rectangularity range.** 49 of 50 (Zmmyb127-1) and 47 of 50 (Zmmyb127-2) printed Rectangularity values lie in [0.7, 0.96]; the WT range is 0.655–0.939.
6. **Stream order.** In a standalone normal stream the mutant widths and heights sit at positions 300–399 and 438–537, and the uniform draws at double positions 526–575 and 704–753, which is where one continuous program leaves them (the 50 uniform draws account for the 38-draw gap between 400 and 438).
7. **P values.** The printed p values (0.09, 0.11, 7.8×10-17, 9.9×10-16) equal a Welch t-test of WT vs mutant Rectangularity computed from the table (0.092, 0.114, 7.76e-17, 9.87e-16). An equal-variance Student test gives 1.03e-17 and 9.3e-17 for Fig. 1e. The legend says "P values were determined using two-tailed Student's t-test".
8. **Group means.** The mutant means are close to WT's (width 13.78 and 13.13 vs 13.30; height 16.69 and 15.19 vs 15.97), as expected if they are drawn with WT's parameters. The paper describes the 10-DAP cells as "comparable to those of the WT".

## Not explained

- **The 36 changed cells** (listed in `checks.py` output, section 3), and the Bounding Rectangle Area and Rectangularity of the 26 rows they touch (14 in Zmmyb127-1, 12 in Zmmyb127-2). The shifts are mostly exact multiples of 0.1; how they came about is not shown by the data.
- **The 300 draws before the first mutant block** (stream positions 0–299): no column of the workbook matched them.
- **WT, Fig. 1d** (250 cells) is the source of the parameters; no generator matched it in the CPU `rngdetect screen` run (`screen/`).
- **Fig. 1e, all three genotypes**: no generator matched in that screen or in the seed 0–99 search of check 8. The Zmmyb127-2 columns there are stored with full float precision, unlike every other block.
- **Other sheets** (Fig. 2–7, Extended Data): a coarse scan for 16 consecutive values on the seed-42 streams found none (`screen/other_sheets_scan.txt`); it would miss columns with many edited cells.

## Open checks

- Raw ImageJ output or the images are not available, so the Fig. 1d values cannot be checked against the sections.
- Whether the plotted violins of Fig. 1d match the table was not compared.
- No earlier version of this work (preprint, thesis) was looked for.
- The 300 draws and the full-precision Fig. 1e block remain unattributed.

## Technical notes

- Legacy NumPy `RandomState` (Mersenne Twister); `normal(loc, scale)` = loc + scale × polar-method draw, two draws per pair. The detector reports the normal blocks as `numpy_legacy:normal:even`, seed 42, and the Rectangularity block as `numpy_legacy:uniform`.
- A uniform draw advances the stream by one double; a normal pair uses a variable number of doubles (rejection). That is why the normal blocks in a stand-alone stream are at 300–399 and 438–537 with a 38-draw gap, while the program has no gap.
- `uniform(0.7, 0.96)` = 0.7 + 0.26 × `random_sample()`.
- Per-block fits in the screen differ in the 4th decimal of mean and SD (e.g. 13.2998–13.3); the single parameter set above reproduces all blocks.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Height (μm)' | `np.random.seed(42)`, then `np.random.normal(15.9704, 3.679, 532)` | — | 510–531 | 22 of 22 |
| F1B2 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Height (μm)' | `np.random.seed(42)`, then `np.random.normal(15.9704, 3.6791, 506)` | — | 488–505 | 18 of 18 |
| F1B3 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Width (μm)' | `np.random.seed(42)`, then `np.random.normal(13.3, 2.3465, 345)` | — | 332–344 | 13 of 13 |
| F1B4 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Height (μm)' | `np.random.seed(42)`, then `np.random.normal(15.971, 3.679, 381)` | — | 370–380 | 11 of 11 |
| F1B5 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Width (μm)' | `np.random.seed(42)`, then `np.random.normal(13.2998, 2.3462, 331)` | — | 320–330 | 10 of 10 |
| F1B6 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Width (μm)' | `np.random.seed(42)`, then `np.random.normal(13.3, 2.3462, 482)` | — | 472–481 | 10 of 10 |
| F1B7 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Rectangularity' | `np.random.seed(42)`, then `0.7000069073181845 + 0.2600056083981686 * np.random.random_sample(715)` | `rng(42)`, then `0.7000069073181845 + 0.2600056083981686 * rand(715, 1)` | 704–714 | 0 of 10 |
| F1B8 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Rectangularity' | `np.random.seed(42)`, then `0.6999925145044112 + 0.25999269755503174 * np.random.random_sample(748)` | `rng(42)`, then `0.6999925145044112 + 0.25999269755503174 * rand(748, 1)` | 738–747 | 0 of 10 |
| F1B9 | 41477_2026_2238_MOESM8_ESM.xlsx [Fig. 1], column 'Bounding Rectangle Width (μm)' | `np.random.seed(42)`, then `np.random.normal(13.2999, 2.3463, 449)` | — | 440–448 | 9 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Nature-Plants-2026-PMC13013031-10.1038--s41477-026-02238-3-aleurone-cell-measurements.csv` | Fig. 1d and 1e tables transcribed from the Source Data workbook (300 rows) |
| `p_values.csv` | the four p values printed under the tables |
| `replay.py` | NumPy-only regeneration and comparison; writes `compare.csv` |
| `compare.csv` | published, generated and diff for the 100 mutant rows of Fig. 1d |
| `checks.py` | the supporting observations (needs numpy, scipy) |
| `scan_other_sheets.py` | coarse scan of all sheets for seed-42 runs (needs openpyxl and `sources/`) |
| `screen/` | input and log of the CPU `rngdetect screen` run, and the other-sheet scan output |
| `requirements.txt` | python dependencies |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This research was supported by the Bio-breeding Laboratory of Anhui Province (2025SWYZ0200 to Z.Z.), the Outstanding Young Scientist Fund of Anhui Province (2408085J019 to Z.Z.), the National Natural Science Foundation of China (31671703 and 32072010 to Z.Z.) and the Fundamental Research Funds for the Central Universities (WK9100000076 to J.S.)."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
