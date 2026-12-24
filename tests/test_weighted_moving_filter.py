import unittest

import numpy as np

from teleop.utils.weighted_moving_filter import WeightedMovingFilter


class TestWeightedMovingFilter(unittest.TestCase):
    def test_reused_input_buffer(self):
        filt = WeightedMovingFilter([0.5, 0.3, 0.2], data_size=2)
        sample = np.zeros(2)
        for value in (1, 2, 2, 3):
            sample[:] = [value, -value]
            filt.add_data(sample)
        np.testing.assert_allclose(filt.filtered_data, [2.3, -2.3])

    def test_warmup_output_cannot_change_history(self):
        filt = WeightedMovingFilter([0.75, 0.25], data_size=1)
        first = np.array([1.0])
        filt.add_data(first)
        filt.filtered_data[0] = 9.0
        filt.add_data(np.array([3.0]))
        np.testing.assert_allclose(filt.filtered_data, [2.5])
        np.testing.assert_array_equal(first, [1.0])
