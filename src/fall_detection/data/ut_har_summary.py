"""Training-split descriptive summaries for the transformed UT-HAR arrays."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from fall_detection.data.ut_har import (
    UT_HAR_CLASS_NAMES_UNVERIFIED,
    load_ut_har,
)

DEFAULT_DATASET_ROOT = Path("data/raw/ut-har/UT_HAR")
"""Default location of the locally extracted UT-HAR dataset."""


@dataclass(frozen=True)
class ClassSummary:
    """Training-split descriptive statistics for one integer class ID."""

    class_id: int
    clip_count: int
    median_clip_variance: float
    median_peak_to_median_energy_ratio: float


def per_clip_statistics(
    clips: NDArray[np.float64],
    train_mean: NDArray[np.float64],
    train_std: NDArray[np.float64],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return variance and peak-to-median frame-energy ratio for each clip.

    Each feature is standardized using its training-set mean and standard
    deviation. For a clip, variance is calculated over time per feature and
    averaged over features. Frame energy is the mean squared standardized
    feature value at each time index; the ratio is its peak divided by its
    median. A zero-variance training feature uses scale 1.

    Args:
        clips: Array with shape ``(clips, time, features)``.
        train_mean: Per-feature mean estimated from the training split only.
        train_std: Per-feature standard deviation estimated from training only.

    Returns:
        Two one-dimensional arrays: per-clip variance and energy ratio.
    """
    safe_std = np.where(train_std > 0.0, train_std, 1.0)
    standardized = (clips - train_mean) / safe_std
    variances = np.var(standardized, axis=1).mean(axis=1)
    frame_energy = np.mean(np.square(standardized), axis=2)
    median_energy = np.median(frame_energy, axis=1)
    ratios = np.divide(
        np.max(frame_energy, axis=1),
        median_energy,
        out=np.zeros_like(median_energy),
        where=median_energy > 0.0,
    )
    peak_energy = np.max(frame_energy, axis=1)
    zero_median_with_peak = (median_energy == 0.0) & (peak_energy > 0.0)
    ratios[zero_median_with_peak] = np.inf
    return variances, ratios


def summarize_training_split(
    inputs: NDArray[np.float64], labels: NDArray[np.integer]
) -> list[ClassSummary]:
    """Summarize all UT-HAR classes using training data only.

    Args:
        inputs: UT-HAR training clips with shape ``(samples, 250, 90)``.
        labels: Integer labels for the training clips.

    Returns:
        One summary per integer ID, named using the UNVERIFIED order constant.
    """
    train_mean = np.mean(inputs, axis=(0, 1), dtype=np.float64)
    train_std = np.std(inputs, axis=(0, 1), dtype=np.float64)
    summaries: list[ClassSummary] = []

    for class_id in range(len(UT_HAR_CLASS_NAMES_UNVERIFIED)):
        class_clips = inputs[labels == class_id]
        if class_clips.shape[0] == 0:
            summaries.append(ClassSummary(class_id, 0, float("nan"), float("nan")))
            continue
        variances, ratios = per_clip_statistics(class_clips, train_mean, train_std)
        summaries.append(
            ClassSummary(
                class_id=class_id,
                clip_count=int(class_clips.shape[0]),
                median_clip_variance=float(np.median(variances)),
                median_peak_to_median_energy_ratio=float(np.median(ratios)),
            )
        )
    return summaries


def main() -> None:
    """Load the training split and print provisional class summaries."""
    dataset = load_ut_har(DEFAULT_DATASET_ROOT)
    summaries = summarize_training_split(dataset.x_train, dataset.y_train)

    print("UT-HAR training summaries (class-name mapping UNVERIFIED)")
    print("Normalization: training-set per-feature z-score; no split min-max scaling")
    print("id  provisional class  clips  median variance  peak/median energy")
    for summary in summaries:
        class_name = UT_HAR_CLASS_NAMES_UNVERIFIED[summary.class_id]
        print(
            f"{summary.class_id:>2}  {class_name:<17} {summary.clip_count:>5}  "
            f"{summary.median_clip_variance:>15.6f}  "
            f"{summary.median_peak_to_median_energy_ratio:>18.6f}"
        )
