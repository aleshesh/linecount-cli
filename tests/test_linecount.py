import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.linecount import classify_line, count_file, iter_files, parse_extensions


class ClassifyLineTest(unittest.TestCase):
    def test_blank_line(self):
        self.assertEqual(classify_line("   \n", "py"), "blank")

    def test_python_comment(self):
        self.assertEqual(classify_line("# note\n", "py"), "comment")

    def test_c_style_comment(self):
        self.assertEqual(classify_line("  // note\n", "js"), "comment")

    def test_block_comment_continuation(self):
        self.assertEqual(classify_line(" * still inside\n", "go"), "comment")

    def test_code_line(self):
        self.assertEqual(classify_line("x = 1\n", "py"), "code")

    def test_hash_is_not_a_comment_for_go(self):
        self.assertEqual(classify_line("# not a comment\n", "go"), "code")


class ParseExtensionsTest(unittest.TestCase):
    def test_empty_string(self):
        self.assertEqual(parse_extensions(""), set())

    def test_strips_dots_and_case(self):
        self.assertEqual(parse_extensions(".PY, sh ,"), {"py", "sh"})


class CountFileTest(unittest.TestCase):
    def test_mixed_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.py"
            path.write_text("# head\n\nvalue = 1\n", encoding="utf-8")
            counts = count_file(path)
        self.assertEqual(counts, {"code": 1, "comment": 1, "blank": 1})

    def test_missing_file_counts_as_zero(self):
        counts = count_file(Path("does-not-exist.py"))
        self.assertEqual(counts, {"code": 0, "comment": 0, "blank": 0})


class IterFilesTest(unittest.TestCase):
    def test_filters_extensions(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.py").write_text("x = 1\n", encoding="utf-8")
            (root / "b.txt").write_text("hello\n", encoding="utf-8")
            names = [path.name for path in iter_files(root, {"py"})]
        self.assertEqual(names, ["a.py"])
