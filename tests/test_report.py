import unittest

from src.report import format_table, percentage, summarize

SAMPLE = {
    "a.py": {"code": 3, "comment": 1, "blank": 2},
    "b.py": {"code": 5, "comment": 0, "blank": 1},
}


class SummarizeTest(unittest.TestCase):
    def test_totals(self):
        totals = summarize(SAMPLE)
        self.assertEqual(totals["code"], 8)
        self.assertEqual(totals["comment"], 1)
        self.assertEqual(totals["blank"], 3)
        self.assertEqual(totals["total"], 12)

    def test_empty_input(self):
        totals = summarize({})
        self.assertEqual(totals["total"], 0)


class FormatTableTest(unittest.TestCase):
    def test_header_and_total_present(self):
        table = format_table(SAMPLE, summarize(SAMPLE))
        self.assertIn("code", table)
        self.assertIn("total", table)

    def test_rows_sorted(self):
        table = format_table(SAMPLE, summarize(SAMPLE))
        self.assertLess(table.index("a.py"), table.index("b.py"))

    def test_quiet_hides_rows(self):
        table = format_table(SAMPLE, summarize(SAMPLE), quiet=True)
        self.assertNotIn("a.py", table)
        self.assertIn("total", table)

    def test_empty_tree(self):
        table = format_table({}, summarize({}))
        self.assertIn("total", table)


class PercentageTest(unittest.TestCase):
    def test_rounds_to_one_decimal(self):
        self.assertEqual(percentage(1, 3), 33.3)

    def test_zero_whole(self):
        self.assertEqual(percentage(1, 0), 0.0)
