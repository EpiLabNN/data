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

Line endings are converted to LF before hashing, so a copy whose line endings Git
changed still matches. Alan's confirmation CSVs for 4346-4348 match these.

| Seed | SHA-256 of `dataset.csv` |
| ---: | --- |
| 3346 | `f834dd9e14923fa0e558938f9580dd63d10639f1177433c3c7a62e648036dac4` |
| 3347 | `66d479163b5114cc5418e5b62282ea4d71ed8f24d5bf82b061d72ba152372410` |
| 3348 | `70076c739d6791728ad2f257b621fc9302acfc5c659166dd283b2e04cff9a1d7` |
| 4346 | `e059514f3da138346253af9fe373993a7f688e404e962676c8fe51a73db3e494` |
| 4347 | `e7695f6a4bea1da0a847bf2d0018de10d9cdeac85bfa6303da114d130d29d702` |
| 4348 | `d17b5fa88187d30245a622d363cac19b349dc8cad59025bd6fd71faef9e31bb2` |

## How to Reproduce

Run from the workspace root: `python -m data.check_dataset`. Full statistics are written to
`artifacts/data_final/data_quality_summary.json`.
