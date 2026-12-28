import unittest

from batch_cost import split_cost


class BatchTests(unittest.TestCase):
    def test_readme_example(self):
        self.assertEqual(split_cost("1000", ["12", "8", "10"]), [40000, 26667, 33333])

    def test_shared_paisa(self):
        self.assertEqual(split_cost("0.01", ["1", "1"]), [1, 0])
        self.assertEqual(split_cost("0.01", ["0.001", "0.002"]), [0, 1])

    def test_total_preserved(self):
        for cost in range(200):
            result = split_cost(f"{cost // 100}.{cost % 100:02d}", ["1", "3.2", "9.001"])
            self.assertEqual(sum(result), cost)

    def test_invalid_input(self):
        for cost, weights in [("-1", ["1"]), ("1", []), ("1", ["0"]), ("0.001", ["2"]),
                              ("1", ["1.1111"]), ("NaN", ["2"])]:
            with self.assertRaises(ValueError):
                split_cost(cost, weights)
