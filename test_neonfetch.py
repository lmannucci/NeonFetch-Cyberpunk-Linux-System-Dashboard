import json
import subprocess
import sys
import unittest
import neonfetch as n


class Tests(unittest.TestCase):
    def test_memory(self):
        self.assertEqual(n.memory("MemTotal: 100 kB\nMemAvailable: 40 kB"), (61440, 102400))
        self.assertIsNone(n.memory(""))

    def test_busy(self):
        self.assertEqual(n.usage((100, 30), (200, 90)), (40, 100))
        self.assertIsNone(n.usage((1, 1), (1, 1)))

    def test_layout(self):
        data, _ = n.collect(n.ticks())
        data["CPU"] = "abc\033[31m" * 20
        for width in range(1, 120):
            result = n.render(data, width, "matrix", False, False)
            self.assertNotIn("\033", result)
            self.assertLessEqual(max(map(len, result.splitlines())), width)

    def test_color(self):
        data, _ = n.collect(n.ticks())
        for theme in n.THEMES:
            result = n.render(data, 100, theme, True, True)
            self.assertIn("\033[38;5;", result)
            self.assertNotIn("✦", result)

    def test_json(self):
        output = subprocess.check_output([sys.executable, "neonfetch.py", "--json"])
        self.assertIn("Kernel", json.loads(output))
