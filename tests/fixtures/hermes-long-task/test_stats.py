import unittest

from stats import mean


class MeanTests(unittest.TestCase):
    def test_nonempty(self):
        self.assertEqual(mean([2, 4, 6]), 4.0)

    def test_empty(self):
        self.assertEqual(mean([]), 0.0)


if __name__ == "__main__":
    unittest.main()
