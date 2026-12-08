# SIR Simulator Integration Handoff for Hassan Dakhil

**From:** Jaden Bongco's SIR simulation work
**Status:** Simulator-to-dataset checks passed for seed 3346. The confirmation seeds still need a metadata check.

Each dataset row contains one outbreak. The simulator provides 21 daily counts of reported new infections, and the dataset generator supplies the known β label. Saving and reloading the 5,000-outbreak check preserved the counts, labels, outbreak IDs and splits.

## What to review

- Use `reported_cases` in day order for `day_01` through `day_21`. The 10 people infected on day zero are already present before any daily reports are counted.
- Check the confirmation metadata for population 100,000, 10 initially infected, 0 initially recovered, γ = 0.1 per day, 21 days and 70% reporting. The generator samples a fixed β per outbreak from 0.08 up to, and excluding, 0.45 per day.
- Keep low-case and all-zero outbreaks. In the full seed 3346 check, 554 of 5,000 outbreaks had at most 20 total reports, including one with zero reports.
- For confirmation seeds 4346, 4347 and 4348, check the recorded 3,500 training, 750 validation and 750 test rows per seed. Preserve the same held-out IDs and β labels for the reduced-reporting comparison.

## Resources

| Resource | Location |
| --- | --- |
| Simulator and dataset generator | `simulator/sir.py`, `data/dataset.py` |
| Check and exact generation command | `simulator/check_simulator.py`, `simulator/simulation_section.md` |
| Three example outbreaks with daily fields | `simulator/sample_trajectories.csv` |
| Confirmation metadata named in Alan's report | `artifacts/alan_candidate_final/seed_<seed>/dataset.metadata.json` |

Please confirm the saved observation definition, parameters and split sizes for the three confirmation seeds and pass the matching metadata to Nicolas.
