import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.linecount import iter_files


class SkipDirsTest(unittest.TestCase):
    def test_ignores_vendored_directories(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "keep.py").write_text("x = 1\n", encoding="utf-8")
            nested = root / "node_modules" / "pkg"
            nested.mkdir(parents=True)
            (nested / "index.js").write_text("var x = 1;\n", encoding="utf-8")
            names = [path.name for path in iter_files(root, set())]
        self.assertEqual(names, ["keep.py"])

    def test_single_file_argument_is_yielded(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "one.py"
            path.write_text("x = 1\n", encoding="utf-8")
            names = [item.name for item in iter_files(path, set())]
        self.assertEqual(names, ["one.py"])
