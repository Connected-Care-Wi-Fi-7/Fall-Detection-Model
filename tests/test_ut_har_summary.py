"""Small synthetic checks for UT-HAR descriptive feature calculations."""

import numpy as np

from fall_detection.data.ut_har_summary import per_clip_statistics


def test_per_clip_statistics_known_constant_and_spike_sequences() -> None:
    """Known inputs produce zero variance or a raised peak/median energy ratio."""
    constant = np.ones((1, 4, 2), dtype=np.float64)
    spike = np.array([[[1.0, 1.0], [1.0, 1.0], [5.0, 1.0], [1.0, 1.0]]])
    train_mean = np.zeros(2, dtype=np.float64)
    train_std = np.ones(2, dtype=np.float64)

    constant_variance, constant_ratio = per_clip_statistics(
        constant, train_mean, train_std
    )
    spike_variance, spike_ratio = per_clip_statistics(spike, train_mean, train_std)

    np.testing.assert_allclose(constant_variance, [0.0])
    np.testing.assert_allclose(constant_ratio, [1.0])
    np.testing.assert_allclose(spike_variance, [1.5])
    np.testing.assert_allclose(spike_ratio, [13.0])
