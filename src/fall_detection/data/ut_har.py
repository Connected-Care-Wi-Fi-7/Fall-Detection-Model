"""Read-only loader for the SenseFi UT-HAR NumPy arrays.

The upstream SenseFi loader reads the saved arrays with ``numpy.load``, reshapes
each input to ``(samples, 1, 250, 90)``, and applies split-wide min-max scaling
in memory. This loader deliberately returns the saved transformed arrays
unchanged so that later feature normalization can be performed per clip and
without using validation or test-set extrema.

Sources checked for the dataset conventions:
* SenseFi loader: https://github.com/xyanchen/WiFi-CSI-Sensing-Benchmark/blob/main/dataset.py
* Upstream activity target ordering: https://github.com/ermongroup/Wifi_Activity_Recognition/blob/master/cross_vali_data_convert_merge.py
* SenseFi class list: https://pmc.ncbi.nlm.nih.gov/articles/PMC10028433/
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

UT_HAR_CLASS_NAMES_UNVERIFIED: tuple[str, ...] = (
    "lie down",
    "fall",
    "walk",
    "pick up",
    "run",
    "sit down",
    "stand up",
)
"""Provisional ID order from the SenseFi paper; the ID mapping is UNVERIFIED."""

EXPECTED_CLIP_SHAPE = (250, 90)
"""Stored clip shape: time indices by flattened antenna/subcarrier features."""


@dataclass(frozen=True)
class UtHarSplits:
    """Read-only UT-HAR arrays for the provided train, validation and test splits."""

    x_train: NDArray[np.float64]
    y_train: NDArray[np.integer]
    x_val: NDArray[np.float64]
    y_val: NDArray[np.integer]
    x_test: NDArray[np.float64]
    y_test: NDArray[np.integer]


def load_ut_har(dataset_root: Path) -> UtHarSplits:
    """Load UT-HAR arrays from a directory containing ``data/`` and ``label/``.

    The supplied files use a ``.csv`` suffix but contain NumPy binary data.
    Loading uses memory mapping and disallows pickle; returned input arrays are
    read-only and are not normalized or copied.

    Args:
        dataset_root: Directory such as ``data/raw/ut-har/UT_HAR``.

    Returns:
        The six input and label arrays, preserving the official split boundaries.

    Raises:
        FileNotFoundError: A required split file is absent.
        ValueError: An array has an invalid shape, dtype or class ID.
    """
    arrays: dict[str, NDArray[np.generic]] = {}
    for split in ("train", "val", "test"):
        x_path = dataset_root / "data" / f"X_{split}.csv"
        y_path = dataset_root / "label" / f"y_{split}.csv"
        arrays[f"x_{split}"] = np.load(x_path, allow_pickle=False, mmap_mode="r")
        arrays[f"y_{split}"] = np.load(y_path, allow_pickle=False, mmap_mode="r")
        _validate_split(arrays[f"x_{split}"], arrays[f"y_{split}"], split)

    return UtHarSplits(
        x_train=arrays["x_train"],
        y_train=arrays["y_train"],
        x_val=arrays["x_val"],
        y_val=arrays["y_val"],
        x_test=arrays["x_test"],
        y_test=arrays["y_test"],
    )


def _validate_split(
    inputs: NDArray[np.generic], labels: NDArray[np.generic], split: str
) -> None:
    """Check one split's expected shape, numeric type and zero-based labels."""
    if inputs.ndim != 3 or inputs.shape[1:] != EXPECTED_CLIP_SHAPE:
        raise ValueError(
            f"X_{split} must have shape (samples, 250, 90); got {inputs.shape}."
        )
    if not np.issubdtype(inputs.dtype, np.number):
        raise ValueError(f"X_{split} must have a numeric dtype; got {inputs.dtype}.")
    if labels.ndim != 1 or labels.shape[0] != inputs.shape[0]:
        raise ValueError(
            f"y_{split} must have shape ({inputs.shape[0]},); got {labels.shape}."
        )
    if not np.issubdtype(labels.dtype, np.integer):
        raise ValueError(
            f"y_{split} must contain integer class IDs; got {labels.dtype}."
        )
    if labels.size and (
        int(labels.min()) < 0 or int(labels.max()) >= len(UT_HAR_CLASS_NAMES_UNVERIFIED)
    ):
        raise ValueError(f"y_{split} contains a class ID outside 0-6.")
