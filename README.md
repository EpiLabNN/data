# Data: Hassan's starting point

**Coordinator: Hassan Dakhil.** This folder turns simulated outbreaks into the
shared dataset used by the neural network, baseline, and evaluation. Generation,
loading, and saving already work; your next job is to check data quality, agree on
the final settings, and provide reproducible datasets. All teammates can contribute.

## What is in this folder

| File or interface | What it does |
| --- | --- |
| `dataset.py` | `OutbreakDataset`, `generate_dataset`, `save_dataset`, `load_dataset` |
| `generate_epilab_dataset.py` | Command-line dataset generation |
| `EPILAB_DATASET_README.md` | Full CSV schema and simulation specification |
| `__init__.py` | Exposes the public dataset interfaces |

Each row represents one independent outbreak: a unique `outbreak_id`, a fixed
`split`, `day_01` through `day_21`, and the known `beta` label. Daily features are
**reported new infections**, not active infections. `OutbreakDataset` exposes
`counts`, `beta`, `split`, `outbreak_id`, and `metadata` arrays/settings.

## What Hassan should do next

- [ ] Confirm the simulation assumptions with Jaden and Kaining: 21 days, fixed
  gamma/initial conditions, varying beta, and 70% independent reporting.
- [ ] Agree on dataset seeds and numeric settings with the team before final runs.
- [ ] Generate the full 5,000-outbreak datasets for the agreed seeds and check the
  expected 3,500 train / 750 validation / 750 test split sizes.
- [ ] Check unique IDs, nonnegative integer counts, finite beta labels in the chosen
  range, and that saving/loading preserves the same rows, labels, and splits.
- [ ] Summarize beta coverage, total reported cases, and the number of low-case or
  all-zero outbreaks. Keep those difficult outbreaks rather than discarding them.
- [ ] Keep the CSV and `.metadata.json` together; give teammates the seed, parameters,
  and exact regeneration command. Generated files are ignored by this repository.
- [ ] Supply Nicolas with dataset-summary information and write the data-method
  paragraph, including generation assumptions and split sizes, for the report.

The same held-out rows must be used for both estimators. Fit preprocessing only on
training data; select settings with validation data. Keep test outcomes out of
tuning decisions. Do not reshuffle splits after seeing model performance.

## Inputs, outputs, and handoffs

Receive `SIRConfig` and simulation behavior from [Jaden in simulator](../simulator/README.md).
`generate_dataset` samples beta, simulates outbreaks, and assigns seeded splits.
`save_dataset` creates a CSV and a sibling `.metadata.json` recording assumptions,
seed, beta range, observation definition, and split sizes.

Give [Alan in neural_network](../neural_network/README.md) the counts, beta labels,
and fixed splits. Give [Kaining in baseline](../baseline/README.md) and the
[evaluation team](../evaluation/README.md) those same test rows plus simulation
metadata. Existing CSVs without metadata need their assumptions supplied separately.

Your deliverable is reproducible datasets, a short quality summary, and an accurate
[dataset specification](EPILAB_DATASET_README.md). The runner reads shared settings
from [configs/default.json](../configs/default.json); the standalone generator uses
its own defaults and CLI options, so record which command/settings you used.

## Run and check

Keep the component repositories as sibling folders under EpiLab. Run from the
**EpiLab root**, after the [shared setup](../README.md#quick-start):

```powershell
.\venv\Scripts\python.exe -m data.generate_epilab_dataset --num-outbreaks 100 --seed 3346 --output artifacts/data_check/dataset.csv
.\venv\Scripts\python.exe -m data.generate_epilab_dataset --num-outbreaks 5000 --seed 3346 --output data/epilab_synthetic_5000.csv
.\venv\Scripts\python.exe -m unittest discover -s tests -p test_pipeline.py -k DatasetTests -v
```

The direct command `python data/generate_epilab_dataset.py` is also supported.
Record final decisions in the [project plan](../docs/PROJECT_PLAN.md). Commit data
code and documentation in this folder's repository; share generated data separately
or provide the command needed to regenerate it.
