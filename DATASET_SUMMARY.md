# Dataset Quality

Hassan Dakhil (hdakhil), December 7, 2026.

## Checks

These checks passed for seeds 3346-3348 (tuning and initial baseline) and 4346-4348
(confirmation): 5000 x 21 nonnegative integer counts, splits of exactly 3500 / 750 / 750,
unique outbreak IDs, β within [0.08, 0.45), metadata matching the agreed settings, an
identical save/load round trip, and saved files equal to a fresh regeneration. No outbreaks
were removed. Counts are reported new infections per day, not active or cumulative cases.

| Seed | Mean β | Median / max total reports | Low-case (<= 20 reports): all / test | All-zero: all / test |
| ---: | ---: | --- | ---: | ---: |
| 3346 | 0.264 | 258 / 11,176 | 557 / 84 | 1 / 1 |
| 3347 | 0.267 | 278.5 / 8,955 | 511 / 66 | 1 / 0 |
| 3348 | 0.264 | 248.5 / 8,645 | 538 / 76 | 0 / 0 |
| 4346 | 0.267 | 275 / 8,985 | 532 / 93 | 2 / 0 |
| 4347 | 0.265 | 257 / 7,809 | 579 / 80 | 3 / 0 |
| 4348 | 0.266 | 271 / 9,926 | 528 / 87 | 3 / 0 |

β covers the range evenly, with about 1,000 outbreaks per fifth of the range. Splits are
random rather than stratified, so test sets vary by seed. EXAMPLE: Seed 4346's test set
leans toward low β, with a mean of 0.256 against 0.270 for training.

## Low-case outbreaks are low-β outbreaks

Across the confirmation seeds, 94.4% of low-case outbreaks (1,547 of 1,639) have β between
0.080 and 0.154, and their median β is about 0.104. That is right at γ = 0.1, where the basic reproduction number β/γ equals 1.
The low-case MAE comparison therefore cannot separate "few reports" from "β near the
threshold".

For captions, the confirmation test sets contain 260 low-case outbreaks out of 2,250
(11.6%) and no all-zero outbreaks.

## The data depend

Jaden found 554 low-case outbreaks for seed 3346, and this check finds 557. The code
(`sir.py`, `dataset.py`) the seed and the rule are identical here in this instance. However we found out that
our NumPy versions differed.

Matching metadata files therefore don't prove that two datasets are equal, because they
record settings only. Compare CSV fingerprints instead, and record the NumPy version in the
appendix.

## CSV fingerprints (SHA-256, NumPy 2.5.5)

| Seed | SHA-256 of `dataset.csv` |
| ---: | --- |
| 3346 | `8e91daec4ad8cc671ffd36938ce8c7e650faa30fd72f6c1fc32d73271647a7d7` |
| 3347 | `d47816125f4a4430c821396c647bda3cb933ff8037a9a4699bb3925813927ba6` |
| 3348 | `28e8520d7883e0ba61319fa768b119c62718aae962aac056b5994890413be6e3` |
| 4346 | `88e6ae3ae055295535fe20d9e27f1b5b2fa6c37a50deea5a6886a00f34e56fe2` |
| 4347 | `92fefe7460cd54fc0d1aaf1baa9c47a5442571b4cc7f12996d80d4bd713f4cbb` |
| 4348 | `9a2926fc3d05e765bd27bfc017c0d90b917fc4fdec79a117246e41a75bca4f06` |

## How to Reproduce

Run from the workspace root: `python -m data.check_dataset`. Full statistics are written to
`artifacts/data_final/data_quality_summary.json`.
