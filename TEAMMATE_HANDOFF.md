# Neural Network Integration Handoff for Hassan Dakhil

**From:** Alan Lu's neural-network and integration work
**Status:** Dataset review required before final submission

The selected network consumes 21 daily reported-infection counts and depends on the generated beta labels and fixed outbreak-level splits. Your next task is to verify the dataset generation, split integrity, and metadata used by the confirmation experiment.

## What to review

- Confirm 5,000 independent outbreaks per seed and beta sampled uniformly from 0.08 to 0.45 per day.
- Confirm each seed produces 3,500 training, 750 validation, and 750 test outbreaks with unique outbreak identifiers.
- Confirm counts represent reported new infections rather than prevalence or cumulative cases.
- Confirm CSV files and metadata preserve counts, beta labels, split labels, simulator settings, and seed values.
- Confirm tuning seeds 3346 to 3348 used only training and validation rows for setting selection.
- Confirm confirmation seeds 4346 to 4348 were fixed before their test metrics were inspected.

## Resources

| Resource | Location |
| --- | --- |
| Dataset implementation | `data/dataset.py` |
| Candidate configuration | `configs/alan_candidate.json` |
| Validation evidence | `artifacts/alan_validation_tuning/results.json` |
| Confirmation datasets | `artifacts/alan_candidate_final/seed_<seed>/dataset.csv` |
| Dataset metadata | `artifacts/alan_candidate_final/seed_<seed>/dataset.metadata.json` |
| Shared tests | `tests/test_pipeline.py` |
| Alan's work log | `neural_network/WORK_LOG.md` |

Please give the team a short statement confirming the data schema, split procedure, generation assumptions, and any limitations Nicolas should report.
