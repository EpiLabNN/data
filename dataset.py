"""Generate and persist outbreak-level train, validation, and test data."""

import csv
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path

import numpy as np

from simulator.sir import SIRConfig, simulate_sir


@dataclass
class OutbreakDataset:
    counts: np.ndarray
    beta: np.ndarray
    split: np.ndarray
    outbreak_id: np.ndarray
    metadata: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        counts = np.asarray(self.counts)
        self.beta = np.asarray(self.beta, dtype=float)
        self.split = np.asarray(self.split, dtype=str)
        self.outbreak_id = np.asarray(self.outbreak_id, dtype=str)
        if counts.ndim != 2 or not all(counts.shape):
            raise ValueError("counts must have shape (outbreaks, days), with neither axis empty")
        if counts.dtype.kind not in "iuf" or not np.all(np.isfinite(counts)):
            raise ValueError("counts must be finite numeric values")
        if np.any(counts < 0) or np.any(counts != np.floor(counts)):
            raise ValueError("counts must be nonnegative integers")
        if np.any(counts >= 2.0**63):
            raise ValueError("counts exceed the supported integer range")
        self.counts = counts.astype(np.int64)
        n = len(counts)
        if any(array.shape != (n,) for array in (self.beta, self.split, self.outbreak_id)):
            raise ValueError("beta, split, and outbreak_id must have one entry per outbreak")
        if not np.all(np.isfinite(self.beta)) or np.any(self.beta < 0):
            raise ValueError("beta labels must be finite and nonnegative")
        if not np.all(np.isin(self.split, ["train", "validation", "test"])):
            raise ValueError("split must contain only train, validation, or test")
        if np.any(np.char.str_len(self.outbreak_id) == 0) or len(np.unique(self.outbreak_id)) != n:
            raise ValueError("outbreak_id values must be nonempty and unique")
        if not isinstance(self.metadata, dict):
            raise ValueError("metadata must be a dictionary")
        config_data = self.metadata.get("sir_config")
        if config_data is not None:
            config = SIRConfig(**config_data)
            if config.days != counts.shape[1]:
                raise ValueError("metadata days do not match the count columns")


def generate_dataset(
    n_outbreaks: int = 5000,
    seed: int = 3346,
    config: SIRConfig = SIRConfig(),
    beta_range: tuple[float, float] = (0.08, 0.45),
    train_fraction: float = 0.7,
    validation_fraction: float = 0.15,
) -> OutbreakDataset:
    """Generate independent outbreaks and assign seeded, outbreak-level splits.

    Split sizes are floored, with the remainder assigned to test. Small datasets
    retain at least one outbreak in each split.
    """
    if isinstance(n_outbreaks, bool) or not isinstance(n_outbreaks, (int, np.integer)) or n_outbreaks < 3:
        raise ValueError("n_outbreaks must be an integer of at least 3")
    if len(beta_range) != 2 or not np.all(np.isfinite(beta_range)) or not 0 <= beta_range[0] < beta_range[1]:
        raise ValueError("beta_range must contain finite bounds with 0 <= lower < upper")
    if not np.all(np.isfinite([train_fraction, validation_fraction])) or not (
        train_fraction > 0 and validation_fraction > 0 and train_fraction + validation_fraction < 1
    ):
        raise ValueError("train and validation fractions must be positive and sum to less than 1")
    rng = np.random.default_rng(seed)
    beta = rng.uniform(*beta_range, size=n_outbreaks)
    counts = np.stack([simulate_sir(value, config, rng).reported_cases for value in beta])
    n_train = min(max(1, int(n_outbreaks * train_fraction)), n_outbreaks - 2)
    n_validation = min(max(1, int(n_outbreaks * validation_fraction)), n_outbreaks - n_train - 1)
    order = rng.permutation(n_outbreaks)
    split = np.full(n_outbreaks, "test", dtype="U10")
    split[order[:n_train]] = "train"
    split[order[n_train:n_train + n_validation]] = "validation"
    metadata = {
        "format_version": 1,
        "seed": int(seed),
        "n_outbreaks": int(n_outbreaks),
        "sir_config": asdict(config),
        "beta_range": list(beta_range),
        "train_fraction": train_fraction,
        "validation_fraction": validation_fraction,
        "split_sizes": {name: int(np.sum(split == name)) for name in ("train", "validation", "test")},
        "observation": "reported_new_infections",
    }
    return OutbreakDataset(counts, beta, split, np.arange(n_outbreaks), metadata)


def save_dataset(dataset: OutbreakDataset, path: str | Path) -> Path:
    """Write CSV and a sibling ``.metadata.json`` describing simulation assumptions."""
    dataset.__post_init__()
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    days = dataset.counts.shape[1]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["outbreak_id", "split", *[f"day_{day:02d}" for day in range(1, days + 1)], "beta"])
        for identifier, split, counts, beta in zip(dataset.outbreak_id, dataset.split, dataset.counts, dataset.beta):
            writer.writerow([identifier, split, *counts.tolist(), repr(float(beta))])
    path.with_suffix(".metadata.json").write_text(json.dumps(dataset.metadata, indent=2) + "\n", encoding="utf-8")
    return path


def load_dataset(path: str | Path) -> OutbreakDataset:
    """Read the strict CSV schema, validating labels, splits, and integer counts.

    Legacy CSVs without a sidecar load with empty metadata; callers must supply
    their simulation assumptions explicitly before comparing fitted models.
    """
    path = Path(path)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        days = len(fields) - 3
        expected = ["outbreak_id", "split", *[f"day_{day:02d}" for day in range(1, days + 1)], "beta"]
        if days < 1 or fields != expected:
            raise ValueError("CSV columns must be outbreak_id, split, sequential day_01...day_NN, beta")
        rows = list(reader)
    if not rows:
        raise ValueError("dataset CSV contains no outbreaks")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError("dataset CSV has a row with the wrong number of columns")
    try:
        counts = np.asarray([[int(row[field]) for field in fields[2:-1]] for row in rows], dtype=np.int64)
        beta = np.asarray([float(row["beta"]) for row in rows])
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("CSV contains invalid infection counts or beta labels") from exc
    metadata_path = path.with_suffix(".metadata.json")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
    dataset = OutbreakDataset(counts, beta, [row["split"] for row in rows], [row["outbreak_id"] for row in rows], metadata)
    if "n_outbreaks" in metadata and metadata["n_outbreaks"] != len(rows):
        raise ValueError("metadata outbreak count does not match the CSV")
    if "split_sizes" in metadata:
        actual = {name: int(np.sum(dataset.split == name)) for name in ("train", "validation", "test")}
        if metadata["split_sizes"] != actual:
            raise ValueError("metadata split sizes do not match the CSV")
    return dataset
