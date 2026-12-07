"""Tests for loading UT-HAR arrays without transforming or mutating them."""

from pathlib import Path

import numpy as np
import pytest

from fall_detection.data.ut_har import (
    EXPECTED_CLIP_SHAPE,
    UT_HAR_CLASS_NAMES_UNVERIFIED,
    load_ut_har,
)


def _write_split(
    root: Path, split: str, inputs: np.ndarray, labels: np.ndarray
) -> None:
    """Write small NumPy arrays using the dataset's misleading .csv suffix."""
    data_dir = root / "data"
    label_dir = root / "label"
    data_dir.mkdir(exist_ok=True)
    label_dir.mkdir(exist_ok=True)
    with (data_dir / f"X_{split}.csv").open("wb") as output:
        np.save(output, inputs, allow_pickle=False)
    with (label_dir / f"y_{split}.csv").open("wb") as output:
        np.save(output, labels, allow_pickle=False)


def _write_dataset(root: Path) -> np.ndarray:
    """Create a tiny valid dataset and return the known sample values."""
    sample = np.arange(np.prod(EXPECTED_CLIP_SHAPE), dtype=np.float64).reshape(
        (1, *EXPECTED_CLIP_SHAPE)
    )
    provisional_fall_id = UT_HAR_CLASS_NAMES_UNVERIFIED.index("fall")
    for split in ("train", "val", "test"):
        _write_split(
            root, split, sample, np.array([provisional_fall_id], dtype=np.int64)
        )
    return sample


def test_loader_keeps_values_and_numeric_labels_read_only(tmp_path: Path) -> None:
    """Load values unchanged; the provisional class-name mapping is UNVERIFIED."""
    expected = _write_dataset(tmp_path)

    dataset = load_ut_har(tmp_path)

    np.testing.assert_array_equal(dataset.x_train, expected)
    assert dataset.y_train.tolist() == [1]
    assert dataset.x_train.flags.writeable is False
    # The proposed paper-order ID mapping is provisional and remains UNVERIFIED.
    assert UT_HAR_CLASS_NAMES_UNVERIFIED[1] == "fall"


def test_loader_checks_clip_shape(tmp_path: Path) -> None:
    """Reject arrays whose time-feature shape does not match UT-HAR."""
    wrong_shape = np.zeros((1, 10, 12), dtype=np.float64)
    for split in ("train", "val", "test"):
        _write_split(tmp_path, split, wrong_shape, np.array([1], dtype=np.int64))

    with pytest.raises(ValueError, match="shape"):
        load_ut_har(tmp_path)


def test_loader_rejects_label_outside_provisional_class_range(tmp_path: Path) -> None:
    """Reject IDs outside the provisional seven-class range (UNVERIFIED names)."""
    sample = np.zeros((1, *EXPECTED_CLIP_SHAPE), dtype=np.float64)
    for split in ("train", "val", "test"):
        _write_split(tmp_path, split, sample, np.array([7], dtype=np.int64))

    with pytest.raises(ValueError, match="outside 0-6"):
        load_ut_har(tmp_path)
