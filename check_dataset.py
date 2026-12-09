import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from data.dataset import generate_dataset, load_dataset, save_dataset
from simulator.sir import SIRConfig

TUNING_SEEDS = (3346, 3347, 3348)
CONFIRMATION_SEEDS = (4346, 4347, 4348)
N_OUTBREAKS = 5000
BETA_RANGE = (0.08, 0.45)
EXPECTED_SPLITS = {"train": 3500, "validation": 750, "test": 750}
LOW_CASE_THRESHOLD = 20
SPLITS = ("train", "validation", "test")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_seed(seed: int, output_dir: Path, n_outbreaks: int) -> dict:
    config = SIRConfig()
    path = output_dir / f"seed_{seed}" / "dataset.csv"
    generated = generate_dataset(n_outbreaks, seed, config, BETA_RANGE)
    reused = path.exists()
    if not reused:
        save_dataset(generated, path)
    loaded = load_dataset(path)

    for name in ("counts", "beta", "split", "outbreak_id"):
        np.testing.assert_array_equal(getattr(loaded, name), getattr(generated, name),
                                      err_msg=f"seed {seed}: saved {name} differ from regeneration")
    assert loaded.metadata == generated.metadata, f"seed {seed}: metadata differ from regeneration"

    counts, beta, split = loaded.counts, loaded.beta, loaded.split
    meta = loaded.metadata
    assert counts.shape == (n_outbreaks, config.days), f"seed {seed}: shape {counts.shape}"
    assert counts.dtype.kind == "i" and np.all(counts >= 0), f"seed {seed}: counts not nonnegative ints"
    assert np.all(np.isfinite(beta)), f"seed {seed}: nonfinite beta"
    assert np.all((beta >= BETA_RANGE[0]) & (beta < BETA_RANGE[1])), f"seed {seed}: beta out of range"
    assert len(np.unique(loaded.outbreak_id)) == n_outbreaks, f"seed {seed}: duplicate IDs"
    sizes = {name: int(np.sum(split == name)) for name in SPLITS}
    if n_outbreaks == N_OUTBREAKS:
        assert sizes == EXPECTED_SPLITS, f"seed {seed}: split sizes {sizes}"
    assert meta["sir_config"] == SIRConfig().__dict__, f"seed {seed}: unexpected SIR config"
    assert meta["observation"] == "reported_new_infections", f"seed {seed}: wrong observation"
    assert meta["seed"] == seed and meta["beta_range"] == list(BETA_RANGE)

    totals = counts.sum(axis=1)
    low = totals <= LOW_CASE_THRESHOLD
    edges = np.linspace(*BETA_RANGE, 6)
    bin_index = np.clip(np.digitize(beta, edges) - 1, 0, len(edges) - 2)
    bins = [f"{edges[i]:.3f}-{edges[i + 1]:.3f}" for i in range(len(edges) - 1)]
    return {
        "seed": seed,
        "role": "confirmation" if seed in CONFIRMATION_SEEDS else
                "tuning/baseline" if seed in TUNING_SEEDS else "other",
        "file": path.as_posix(),
        "reused_existing_file": reused,
        "csv_sha256": sha256(path),
        "split_sizes": sizes,
        "beta": {"min": float(beta.min()), "max": float(beta.max()),
                 "mean": float(beta.mean()),
                 "mean_by_split": {s: float(beta[split == s].mean()) for s in SPLITS}},
        "beta_coverage": {label: {s: int(np.sum((bin_index == i) & (split == s))) for s in SPLITS}
                          for i, label in enumerate(bins)},
        "total_reports": {"min": int(totals.min()), "median": float(np.median(totals)),
                          "mean": float(totals.mean()), "max": int(totals.max())},
        "low_case": {"threshold": LOW_CASE_THRESHOLD, "count": int(low.sum()),
                     "by_split": {s: int(np.sum(low & (split == s))) for s in SPLITS},
                     "by_beta_bin": {label: int(np.sum(low & (bin_index == i)))
                                     for i, label in enumerate(bins)},
                     "median_beta": float(np.median(beta[low])) if low.any() else None},
        "all_zero": {"count": int(np.sum(totals == 0)),
                     "by_split": {s: int(np.sum((totals == 0) & (split == s))) for s in SPLITS}},
        "subcritical_beta_below_gamma": int(np.sum(beta < SIRConfig().gamma)),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate and check the EpiLab project datasets.")
    parser.add_argument("--seeds", type=int, nargs="+", default=[*TUNING_SEEDS, *CONFIRMATION_SEEDS])
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/data_final"))
    parser.add_argument("--num-outbreaks", type=int, default=N_OUTBREAKS)
    args = parser.parse_args(argv)

    results = [check_seed(seed, args.output_dir, args.num_outbreaks) for seed in args.seeds]
    summary = {
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "platform": platform.platform()},
        "settings": {"n_outbreaks": args.num_outbreaks, "beta_range": list(BETA_RANGE),
                     "sir_config": SIRConfig().__dict__,
                     "low_case_threshold": LOW_CASE_THRESHOLD},
        "seeds": results,
    }
    out = args.output_dir / "data_quality_summary.json"
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"Python {platform.python_version()}, NumPy {np.__version__}")
    print(f"{'seed':>5} {'role':<16} {'train/val/test':<15} {'beta range':<16} "
          f"{'median tot':>10} {'low<=20':>8} {'low(test)':>9} {'zero':>5}  sha256[:12]")
    for r in results:
        s = r["split_sizes"]
        print(f"{r['seed']:>5} {r['role']:<16} {s['train']}/{s['validation']}/{s['test']:<6} "
              f"{r['beta']['min']:.4f}-{r['beta']['max']:.4f}  {r['total_reports']['median']:>10.0f} "
              f"{r['low_case']['count']:>8} {r['low_case']['by_split']['test']:>9} "
              f"{r['all_zero']['count']:>5}  {r['csv_sha256'][:12]}")
    print(f"All checks passed for {len(results)} seeds. Summary: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
