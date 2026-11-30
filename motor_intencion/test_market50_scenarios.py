import unittest

from market50_scenarios import civ_adjusted, civ_base, eci, nox


class ScenarioMetricTests(unittest.TestCase):
    def test_nox_is_sum_of_five_ordinal_factors_over_ten(self):
        self.assertEqual(nox([2, 1, 0, 1, 2]), 0.6)

    def test_civ_uses_canonical_six_factor_weights(self):
        self.assertAlmostEqual(civ_base([0.8, 0.6, 0.4, 0.2, 1.0, 0.5]), 0.61)

    def test_civ_adjusted_measures_distance_to_channel_target(self):
        self.assertAlmostEqual(civ_adjusted(0.625, 0.65), 96.15384615384615)

    def test_eci_uses_geometric_readiness_and_penalties(self):
        value = eci(
            readiness=[0.8, 0.7, 0.9],
            weights=[0.4, 0.3, 0.3],
            alignment=0.9,
            dependencies=0.85,
            persistence=0.8,
            efficiency=0.9,
            nox_value=0.2,
            bottleneck=0.15,
            lambda_nox=0.5,
        )
        self.assertAlmostEqual(value, 33.550077, places=6)

    def test_rejects_invalid_nox_factor(self):
        with self.assertRaises(ValueError):
            nox([0, 0, 0, 0, 3])


if __name__ == "__main__":
    unittest.main()
