# EpiLab — synthetic training dataset (starter version)

This is an independently generated **starter** training set aligned with the Group 28 EpiLab proposal. It is not a downloaded clinical dataset and contains no personal records.

## Files
- `epilab_synthetic_5000.csv`: 5,000 independent simulated SIR outbreaks.
- `generate_epilab_dataset.py`: reproducible NumPy generator (requires `numpy`).

## CSV columns
- `outbreak_id`: unique simulated outbreak identifier.
- `split`: `train` (3,500 rows), `validation` (750 rows), or `test` (750 rows).
- `day_01` through `day_21`: **reported new infections per day**, integer input features (21 columns).
- `beta`: known ground-truth daily transmission parameter; supervised regression target.

## Simulation assumptions (provisional; confirm with team)
- Population: 100,000, initially susceptible: 99,990, initially infectious: 10, initially recovered: 0.
- Constant recovery parameter `gamma = 0.1` per day.
- A different true `beta` is sampled uniformly in [0.08, 0.45] per day for each outbreak.
- Each simulated new infection is independently reported with probability 0.70.
- For each day, new infections ~ Binomial(S, 1 − exp(−beta × I / N)); recoveries ~ Binomial(I, 1 − exp(−gamma)). The two draws use the state at the *start* of the day; then the S/I/R compartments are updated simultaneously.
- Simulation length: 21 days per outbreak; pseudorandom seed 3346.

## Reproduce
```bash
pip install numpy
python generate_epilab_dataset.py --output epilab_synthetic_5000.csv --seed 3346
```

## How to use
Use the 21 `day_*` columns for the 21-input/32-hidden/1-output neural network and the `beta` column as the regression label. Keep the held-out `test` split separate from training/model selection. Compare the neural network and least-squares SIR baseline on the *same* test rows.

## Important boundaries
These parameters are starter assumptions, not settled project choices. Agree on them with your teammates before making comparisons or treating this as final data. In particular, real-world reporting can be delayed, irregular, and systematically biased, unlike this independent-binomial observation model. Do **not** treat `beta` in this synthetic dataset as verified COVID-19 transmission rates.

## Optional real-world cases
For a separate, optional exploratory experiment, access aggregated historical COVID-19 cases from Our World in Data's maintained catalog: https://catalog.ourworldindata.org/garden/covid/latest/compact/compact.csv . That public file is *not* a replacement for the synthetic supervised training set because it does not provide the ground-truth beta labels required by the proposed estimator.
