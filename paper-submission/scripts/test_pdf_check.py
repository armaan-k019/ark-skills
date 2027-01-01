"""uv run --with pypdf==6.17.0 test_pdf_check.py   (makes its own small PDFs)"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter
from pypdf.annotations import Link, Text
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

TOOL = Path(__file__).with_name("pdf_check.py")


def make(path, lines=("A study of walls",), pages=1, author=None, link=None, comment=None, attach=None):
    w = PdfWriter()
    w.metadata = {"/Author": author} if author else {}
    for _ in range(pages):
        page = w.add_blank_page(612, 792)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        body = DecodedStreamObject()
        body.set_data(("BT /F1 12 Tf 72 700 Td 14 TL " + " ".join(f"({x}) Tj T*" for x in lines) + " ET").encode())
        page[NameObject("/Contents")] = w._add_object(body)
    if link:
        w.add_annotation(0, Link(rect=(0, 0, 9, 9), url=link))
    if comment:
        w.add_annotation(0, Text(rect=(0, 0, 9, 9), text=comment))
    if attach:
        w.add_attachment(attach, b"x")
    w.write(path)


class PdfCheckTest(unittest.TestCase):
    def check(self, *flags, terms=None, **pdf):
        with tempfile.TemporaryDirectory() as d:
            make(f"{d}/p.pdf", **pdf)
            if terms is not None:
                Path(f"{d}/t.txt").write_text(terms)
                flags += ("--terms", f"{d}/t.txt")
            r = subprocess.run([sys.executable, TOOL, f"{d}/p.pdf", *flags], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_finds_a_name_everywhere_it_can_hide(self):
        for pdf in (dict(lines=["Thanks to Ada Example"]), dict(lines=["Thanks to Ada", "Example"]), dict(lines=["by Ada Exam-", "ple"]),
                    dict(author="Ada Example"), dict(link="https://x.test/ada example"), dict(comment="Ada Example: fix this")):
            code, out = self.check(terms="Ada Example\n", **pdf)
            self.assertEqual(code, 1, pdf)
            self.assertIn("'Ada Example' in", out, pdf)

    def test_a_name_inside_a_longer_word_is_not_a_match(self):
        self.assertNotIn("'Ada' in", self.check(terms="Ada\n", lines=["Adaptive walls"])[1])

    def test_pages_fonts_comments_and_attachments(self):
        out = self.check("--max-pages", "1", pages=2, comment="todo", attach="data.csv")[1]
        for want in ("2 pages, and the limit is 1", "font not included in the file: Helvetica", "comment: 'todo'", "data.csv"):
            self.assertIn(want, out)

    def test_a_page_with_no_text_is_not_a_pass(self):
        self.assertIn("no readable text on page 1", self.check(lines=())[1])

    def test_cannot_check_is_exit_2(self):
        self.assertEqual(self.check(terms="")[0], 2)
        self.assertEqual(subprocess.run([sys.executable, TOOL, "/nonexistent.pdf"], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
