import unittest

from analyzer import analyze


class TestLuauAnalyzer(unittest.TestCase):

    def test_detects_wait(self):
        findings = analyze("wait(1)")
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["id"], "LUA001")

    def test_detects_spawn(self):
        findings = analyze("spawn(function() end)")
        self.assertEqual(findings[0]["id"], "LUA002")

    def test_detects_delay(self):
        findings = analyze("delay(1, function() end)")
        self.assertEqual(findings[0]["id"], "LUA003")

    def test_detects_busy_loop(self):
        findings = analyze("while true do\n    print('test')\nend")
        self.assertTrue(any(f["id"] == "LUA005" for f in findings))

    def test_clean_code(self):
        findings = analyze("print('Hello Roblox!')")
        self.assertEqual(len(findings), 0)


if __name__ == "__main__":
    unittest.main()
