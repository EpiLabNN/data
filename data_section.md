# Synthetic dataset

Supporting evidence is in [DATASET_SUMMARY.md](DATASET_SUMMARY.md).

## Methods

Each experiment used 5,000 independent outbreaks from the stochastic SIR simulator. Each
outbreak's transmission rate β was drawn uniformly from 0.08 ≤ β < 0.45 per day. All other
settings were fixed: a population of 100,000, 10 initial infections, γ = 0.1 per day,
21 days, and a 70% chance that each new infection was reported.

The input is the 21 daily counts of **reported new infections**, not active or cumulative
cases, and the target is the known β. The 10 infections present on day zero are never
reported.

Outbreaks were split at random into 3,500 training, 750 validation and 750 test outbreaks
(70/15/15), so no outbreak appears in more than one set. The network fitted its
preprocessing on training data and chose its settings using validation data. Both
estimators were scored on the same test outbreaks. The 50% reporting condition was created
by the experiment runner, which thinned those test reports. Seeds 3346-3348 were used for
the baseline comparison and tuning, and seeds 4346-4348 for confirmation. Outbreaks with
few or no reports were kept.

## Data quality

Every dataset passed checks on its shape, integer counts, unique IDs, β range, split sizes,
metadata and save/load integrity. β covered its range evenly. Total reports were strongly
right-skewed: the median outbreak had about 260 reports, while the largest had 11,176.

| Seed | Median total reports | Low-case (≤ 20 reports): all / test | All-zero |
| ---: | ---: | ---: | ---: |
| 4346 | 275 | 532 / 93 | 2 |
| 4347 | 257 | 579 / 80 | 3 |
| 4348 | 271 | 528 / 87 | 3 |

The confirmation test sets contain 260 low-case outbreaks out of 2,250 (11.6%) and no
all-zero outbreaks.

## Limitations

- **Synthetic labels:** β is known only because the outbreaks are simulated, so the
  results describe recovery of β within this simulator, not from real data.
- **One fixed setting:** Training and test data share the same population, initial
  conditions, γ and β distribution, so other settings are not tested.
- **Low-case means low β:** In the confirmation data, 94.4% of low-case outbreaks have β
  between 0.080 and 0.154, with a median near 0.104. That is close to γ = 0.1, where the
  basic reproduction number β/γ equals 1. Their higher error therefore cannot be blamed
  on few reports alone.
- **Unstratified splits:** Test sets vary by seed. Seed 4346's leans toward low β, so some
  differences between seeds reflect test-set composition.
- **Simple reporting:** Reports are independent and same-day, with a constant probability.
  The data contain no delays or changes in testing over time.
- **NumPy-dependent:** The same seed gave 554 low-case outbreaks under NumPy 2.3.5 and 557
  under NumPy 2.5.5. Reproducing the exact data requires the recorded version.

## Reproducibility

The command is: `python -m data.check_dataset`, run from the workspace root. It regenerates and
checks all six datasets. The data and confirmation were generated with Python 3.13.15 and NumPy 2.5.5. CSV fingerprints are listed in `DATASET_SUMMARY.md`.

## Contribution Record
Hassan Dakhil coordinated the dataset. He generated and checked the six project datasets,
summarised their coverage and low-case outbreaks, traced a count difference to the NumPy
version, and wrote the check script, the quality summary and this section.