import unittest
from pathlib import Path


class DocumentationHomepageTest(unittest.TestCase):
    def test_homepages_are_language_separated(self) -> None:
        english = Path("docs/index.md").read_text(encoding="utf-8")
        chinese = Path("docs/zh/index.md").read_text(encoding="utf-8")

        self.assertNotRegex(english, r"[\u4e00-\u9fff]")
        self.assertNotIn("Learning modes", chinese)
        self.assertIn("Learning modes", english)
        self.assertIn("学习模式", chinese)

    def test_benchmark_entry_and_resume_evidence_are_bilingual(self) -> None:
        english = Path("bench/README.md").read_text(encoding="utf-8")
        chinese = Path("bench/README.zh-CN.md").read_text(encoding="utf-8")
        chinese_readme = Path("README.zh-CN.md").read_text(encoding="utf-8")

        self.assertNotRegex(english, r"[\u4e00-\u9fff]")
        self.assertIn("可复现基准", chinese)
        self.assertIn("1.14/0.89/1.07/1.09 倍", chinese_readme)

    def test_journey_python_modules_do_not_have_inert_shebangs(self) -> None:
        modules = sorted(Path("journey/tools").rglob("*.py"))
        offenders = [
            str(path)
            for path in modules
            if path.read_text(encoding="utf-8").startswith("#!")
        ]
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
