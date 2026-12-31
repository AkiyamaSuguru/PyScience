import unittest

from grades import average, level


class TestGrades(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average([80, 90]), 85)

    def test_bad_score(self):
        with self.assertRaises(ValueError):
            level(120)
