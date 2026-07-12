import math
import unittest

from dcf_toolkit import (
    CapitalStructure,
    DCFInputs,
    cost_of_equity_capm,
    enterprise_value,
    present_value,
    project_fcf,
    run_dcf,
    sensitivity_table,
    terminal_value_exit_multiple,
    terminal_value_gordon,
    wacc,
    Scenario,
    run_scenarios,
)


class TestWACC(unittest.TestCase):
    def test_capm(self):
        # 4.5% + 1.2 * 5% = 10.5%
        self.assertAlmostEqual(cost_of_equity_capm(0.045, 1.2, 0.05), 0.105)

    def test_wacc_hand_computed(self):
        # E=600, D=400, Re=10%, Rd=6%, t=25%
        # 0.6*0.10 + 0.4*0.06*0.75 = 0.06 + 0.018 = 0.078
        s = CapitalStructure(600, 400, 0.10, 0.06, 0.25)
        self.assertAlmostEqual(wacc(s), 0.078)

    def test_all_equity_firm(self):
        s = CapitalStructure(1000, 0, 0.09, 0.05, 0.21)
        self.assertAlmostEqual(wacc(s), 0.09)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            CapitalStructure(0, 0, 0.1, 0.05, 0.25)
        with self.assertRaises(ValueError):
            CapitalStructure(100, 100, 0.1, 0.05, 1.0)


class TestProjection(unittest.TestCase):
    def test_projection(self):
        flows = project_fcf(100, [0.10, 0.05])
        self.assertAlmostEqual(flows[0], 110.0)
        self.assertAlmostEqual(flows[1], 115.5)

    def test_requires_years(self):
        with self.assertRaises(ValueError):
            project_fcf(100, [])


class TestPresentValue(unittest.TestCase):
    def test_single_flow(self):
        # 110 in one year at 10% = 100
        self.assertAlmostEqual(present_value([110], 0.10), 100.0)

    def test_two_flows_hand_computed(self):
        # 100/(1.08) + 100/(1.08^2) = 92.5926 + 85.7339 = 178.3265
        self.assertAlmostEqual(present_value([100, 100], 0.08), 178.32647, places=4)

    def test_mid_year_higher_than_end_year(self):
        end = present_value([100, 100], 0.10)
        mid = present_value([100, 100], 0.10, mid_year=True)
        self.assertGreater(mid, end)
        # Mid-year factor for year 1 at 10%: 1.1^-0.5
        self.assertAlmostEqual(
            present_value([100], 0.10, mid_year=True), 100 * 1.1 ** -0.5
        )


class TestTerminalValue(unittest.TestCase):
    def test_gordon_hand_computed(self):
        # 100 * 1.02 / (0.10 - 0.02) = 1275
        self.assertAlmostEqual(terminal_value_gordon(100, 0.10, 0.02), 1275.0)

    def test_gordon_requires_r_greater_than_g(self):
        with self.assertRaises(ValueError):
            terminal_value_gordon(100, 0.05, 0.05)
        with self.assertRaises(ValueError):
            terminal_value_gordon(100, 0.04, 0.05)

    def test_exit_multiple(self):
        self.assertAlmostEqual(terminal_value_exit_multiple(200, 8.0), 1600.0)


class TestEnterpriseValue(unittest.TestCase):
    def test_tv_discounted_at_final_year(self):
        ev, pv_explicit, pv_terminal = enterprise_value([100], 1000, 0.10)
        self.assertAlmostEqual(pv_explicit, 100 / 1.1)
        self.assertAlmostEqual(pv_terminal, 1000 / 1.1)
        self.assertAlmostEqual(ev, pv_explicit + pv_terminal)


class TestRunDCF(unittest.TestCase):
    def make_inputs(self, **overrides):
        defaults = dict(
            base_fcf=100.0,
            growth_rates=[0.08, 0.06, 0.05, 0.04, 0.03],
            discount_rate=0.09,
            terminal_growth=0.02,
            net_debt=150.0,
            shares_outstanding=50.0,
        )
        defaults.update(overrides)
        return DCFInputs(**defaults)

    def test_full_valuation_consistency(self):
        result = run_dcf(self.make_inputs())
        self.assertEqual(len(result.projected_fcf), 5)
        self.assertAlmostEqual(
            result.enterprise_value, result.pv_explicit + result.pv_terminal
        )
        self.assertAlmostEqual(
            result.equity_value, result.enterprise_value - 150.0
        )
        self.assertAlmostEqual(
            result.value_per_share, result.equity_value / 50.0
        )
        self.assertTrue(0 < result.terminal_share_of_ev < 1)

    def test_no_shares_means_no_per_share(self):
        result = run_dcf(self.make_inputs(shares_outstanding=None))
        self.assertIsNone(result.value_per_share)


class TestSensitivity(unittest.TestCase):
    def test_shape_and_monotonicity(self):
        inputs = DCFInputs(
            base_fcf=100, growth_rates=[0.05] * 5, discount_rate=0.09,
            terminal_growth=0.02, shares_outstanding=10,
        )
        rates = [0.08, 0.09, 0.10]
        growths = [0.015, 0.02, 0.025]
        table = sensitivity_table(inputs, rates, growths)
        self.assertEqual(len(table), 3)
        self.assertEqual(len(table[0]), 3)
        # Value falls as WACC rises (same growth column)
        self.assertGreater(table[0][0], table[2][0])
        # Value rises with terminal growth (same WACC row)
        self.assertLess(table[0][0], table[0][2])

    def test_invalid_combos_are_nan(self):
        inputs = DCFInputs(base_fcf=100, growth_rates=[0.05], terminal_growth=0.02)
        table = sensitivity_table(inputs, [0.02], [0.03])
        self.assertTrue(math.isnan(table[0][0]))


class TestScenarios(unittest.TestCase):
    def test_weighted_value(self):
        base = DCFInputs(base_fcf=100, growth_rates=[0.05] * 3)
        bull = DCFInputs(base_fcf=100, growth_rates=[0.10] * 3)
        scenarios = [
            Scenario("base", base, 0.6),
            Scenario("bull", bull, 0.4),
        ]
        results, weighted = run_scenarios(scenarios)
        expected = results["base"].equity_value * 0.6 + results["bull"].equity_value * 0.4
        self.assertAlmostEqual(weighted, expected)

    def test_probabilities_must_sum_to_one(self):
        base = DCFInputs(base_fcf=100, growth_rates=[0.05])
        with self.assertRaises(ValueError):
            run_scenarios([Scenario("only", base, 0.5)])


if __name__ == "__main__":
    unittest.main()
