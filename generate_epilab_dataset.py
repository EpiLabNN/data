"""Generate the proposal's starter dataset with reproducible simulation metadata."""

import argparse
from pathlib import Path
import sys

# Support the original direct-script command as well as ``python -m data...``.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.dataset import generate_dataset, save_dataset
from simulator.sir import SIRConfig


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/epilab_synthetic_5000.csv"))
    parser.add_argument("--seed", type=int, default=3346)
    parser.add_argument("--num-outbreaks", type=int, default=5000)
    parser.add_argument("--reporting-probability", type=float, default=0.7)
    args = parser.parse_args(argv)
    try:
        config = SIRConfig(reporting_probability=args.reporting_probability)
        dataset = generate_dataset(args.num_outbreaks, args.seed, config)
        path = save_dataset(dataset, args.output)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Saved {len(dataset.beta)} outbreaks to {path}")
    print(f"Split sizes: {dataset.metadata['split_sizes']}")
    print(f"Simulation metadata: {path.with_suffix('.metadata.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
