# EpiLab synthetic training dataset

This reproducible starter dataset contains simulated SIR outbreaks with known
transmission parameters. It contains no personal or clinical records. The
simulation settings remain project assumptions to review with the team.

## Generate

Run from the EpiLab workspace root with NumPy installed:

```powershell
python -m data.generate_epilab_dataset --output data/epilab_synthetic_5000.csv --seed 3346
```

The default is 5,000 independent outbreaks. `--num-outbreaks` changes the size,
and `--reporting-probability` changes independent case reporting. The original
direct-script entry point is also supported:

```powershell
python data/generate_epilab_dataset.py --num-outbreaks 100 --output data/smoke.csv
```

The generator saves a sibling `.metadata.json` file containing the configuration,
seed, beta range, requested split fractions, and actual split sizes. Keep this
sidecar with its CSV. Generated files are excluded from version control.

## CSV columns

| Column | Meaning |
| --- | --- |
| `outbreak_id` | Unique simulated outbreak identifier |
| `split` | `train`, `validation`, or `test` |
| `day_01` through `day_21` | Reported **new infections** on each day, as nonnegative integers |
| `beta` | Known daily transmission parameter; supervised regression target |

Default split sizes are 3,500 training, 750 validation, and 750 test outbreaks.
The split is a seeded permutation of outbreak identities. Sizes are floored,
with the remainder assigned to test; small datasets retain at least one example
in each split. A dataset must contain at least three outbreaks.

## Default simulation assumptions

- Population: 100,000; initially infectious: 10; initially recovered: 0.
- Recovery rate: `gamma = 0.1` per day.
- A constant true `beta` is drawn uniformly from `[0.08, 0.45)` for each outbreak.
- Each new infection is reported independently with probability `0.70`.
- Daily new infections: `Binomial(S, 1 - exp(-beta * I / N))`.
- Daily recoveries: `Binomial(I, 1 - exp(-gamma))`.
- Both draws use the compartments at the start of the day. Compartment updates
  occur simultaneously, so newly infected individuals cannot recover that day.
- Each outbreak runs for 21 days. The default random seed is `3346`.

Reported incidence is different from the number currently infectious. Both the
neural estimator and fitting baseline must operate on reported new infections.
The baseline uses a deterministic recursion of expected daily flows with the
same hazards; this is a mean-field approximation to the stochastic generator.

## Python interface

```python
from data.dataset import generate_dataset, load_dataset, save_dataset
from simulator.sir import SIRConfig

dataset = generate_dataset(n_outbreaks=100, seed=3346, config=SIRConfig())
save_dataset(dataset, "data/smoke.csv")
loaded = load_dataset("data/smoke.csv")
train_counts = loaded.counts[loaded.split == "train"]
train_beta = loaded.beta[loaded.split == "train"]
```

The loader validates the CSV schema, nonnegative integer counts, nonnegative
finite beta labels, recognized split names, and unique outbreak identities.
It checks sidecar configuration and split sizes against the CSV when available.
Legacy CSVs without a sidecar load with empty metadata; their simulation
assumptions must be supplied explicitly before fitting comparisons.

Use the 21 daily counts for the proposed 21-input, 32-hidden, 1-output network.
Fit normalization and model weights using training outbreaks, choose settings
with validation outbreaks, and compare both estimators on identical held-out
test outbreaks. Stochastic outbreaks can die out early; zero-filled observations
are valid data and should not be silently removed.

These synthetic labels are not measured COVID-19 transmission rates. Optional
real-case experiments need a separate workflow because aggregate reported cases
do not supply ground-truth beta labels.
