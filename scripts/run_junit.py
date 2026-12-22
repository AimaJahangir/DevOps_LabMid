"""Run the tests and write a JUnit XML report (standard library only).
Usage: python scripts/run_junit.py /tmp/results.xml
"""
import os, sys, unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class Result(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.cases = []

    def _add(self, test, kind=None, err=None):
        self.cases.append((test, kind, self._exc_info_to_string(err, test) if err else ""))

    def addSuccess(self, t): super().addSuccess(t); self._add(t)
    def addFailure(self, t, e): super().addFailure(t, e); self._add(t, "failure", e)
    def addError(self, t, e): super().addError(t, e); self._add(t, "error", e)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "results.xml"
    suite = unittest.defaultTestLoader.discover("tests")
    res = unittest.TextTestRunner(verbosity=2, resultclass=Result).run(suite)
    root = ET.Element("testsuite", name="PortalTests", tests=str(len(res.cases)),
                      failures=str(len(res.failures)), errors=str(len(res.errors)))
    for test, kind, text in res.cases:
        cls, _, name = test.id().rpartition(".")
        case = ET.SubElement(root, "testcase", classname=cls, name=name)
        if kind:
            ET.SubElement(case, kind, message=text.strip().splitlines()[-1]).text = text
    ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=True)
    sys.exit(0 if res.wasSuccessful() and res.cases else 1)


if __name__ == "__main__":
    main()
