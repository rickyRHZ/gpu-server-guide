"""Smoke tests for a standalone, multilingual site."""
import base64
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree
import build


class TestGuides(unittest.TestCase):
    def test_mig_template_and_limits(self):
        guides = build.read_guides(build.ROOT / "docs")["182"]
        for lang, guide in guides.items():
            with self.subTest(lang=lang):
                body = guide["sections"][2]["body"]
                section = ElementTree.fromstring(f"<section>{body}</section>")
                limits = [(row[1].text, row[2].text) for row in section.findall("table/tbody/tr")]
                self.assertEqual(limits, [("8", "16"), ("24 GiB", "28 GiB")])
                requests = re.findall(r"--gres=([^<\s]+)", body)
                self.assertEqual(set(requests), {"gpu:mig:1"})
                self.assertIn("#SBATCH --cpus-per-task=8\n#SBATCH --mem=24G", body)

    def test_links_and_downloads(self):
        docs = build.ROOT / "docs"
        page = build.build()
        data = json.loads(page.split('type="application/json">', 1)[1].split("</script>", 1)[0])
        for sid in data["guides"]:
            for name in build.LANG.values():
                text = (docs / sid / name).read_text(encoding="utf-8")
                for link in re.findall(r"\]\(([^)]+)\)", text):
                    self.assertTrue((docs / sid / link).is_file())
                self.assertIn("YOUR_USERNAME@SERVER_HOST", text)
        for name, encoded in data["examples"].items():
            self.assertEqual(base64.b64decode(encoded), (docs / "examples" / name).read_bytes())

    def test_add_a_second_guide(self):
        with TemporaryDirectory() as tmp:
            docs = Path(tmp)
            for sid in ("one", "two"):
                (docs / sid).mkdir()
                for lang, filename in build.LANG.items():
                    text = f"# {sid}\n\nLinks\n\nIntro {lang}\n\n## 1. First step\n\n{sid}"
                    (docs / sid / filename).write_text(text, encoding="utf-8")
            entries = build.read_guides(docs)
            self.assertEqual(set(entries), {"one", "two"})
            self.assertIn("two", entries["two"]["zh"]["sections"][0]["body"])
            self.assertNotIn("two", entries["one"]["en"]["sections"][0]["body"])
