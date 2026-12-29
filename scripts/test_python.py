"""Report one line per test class while unittest runs each case independently."""
import sys
import unittest
from pathlib import Path


class GroupReport(unittest.TextTestResult):
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.groups = {}

    def startTest(self, test):
        super().startTest(test)
        group = type(test)
        self.groups[group] = self.groups.get(group, 0) + 1

    def printErrors(self):
        for group, count in self.groups.items():
            self.stream.writeln(f"{group.__module__}.{group.__name__} ({count})")
        self.stream.writeln(f"{len(self.groups)} groups")
        super().printErrors()


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    result = unittest.TextTestRunner(resultclass=GroupReport, verbosity=0).run(suite)
    sys.exit(not result.wasSuccessful())
