#!/usr/bin/env python3
"""Check a paper PDF before it is submitted. Reads the file here and sends nothing.

  uv run --with pypdf==6.17.0 pdf_check.py paper.pdf [--max-pages 10] [--terms names.txt]

--terms  for blind review: one name, place, grant number, or site per line that
         must not appear. Keep that file out of the repo.

Looks in the text, the document details, links, comments, bookmarks, and attached
files. It cannot read words inside pictures. Exit 0: nothing found. 1: something
to fix. 2: it could not check.
"""
import argparse
import re
import sys
import unicodedata

try:
    from pypdf import PdfReader
except ImportError:
    print("needs pypdf: uv run --with pypdf==6.17.0 pdf_check.py ...", file=sys.stderr)
    sys.exit(2)


def plain(s):
    """Lower case, no accents, and words split over two lines joined."""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c)).replace("\u00ad", "")
    return re.sub(r"\s+", " ", re.sub(r"-\s*\n\s*", "", s)).casefold().strip()


def titles(outline):
    for item in outline:
        if isinstance(item, list):
            yield from titles(item)
        else:
            yield str(item.title)


def places(pdf):
    """Every (where, words) in the file that a reader or a search can reach."""
    for i, page in enumerate(pdf.pages, 1):
        yield f"page {i} text", page.extract_text() or ""
        for ref in page.get("/Annots") or []:
            note = ref.get_object()
            link = note.get("/A")
            if link and "/URI" in link.get_object():
                yield f"page {i} link", link.get_object()["/URI"]
            for key in ("/T", "/Contents"):
                if note.get(key):
                    yield f"page {i} comment", note[key]
    for key, value in (pdf.metadata or {}).items():
        yield f"document details {key}", value
    xmp = pdf.trailer["/Root"].get("/Metadata")
    if xmp:
        yield "document details (XMP)", re.sub(r"<[^>]*>", " ", xmp.get_object().get_data().decode("utf-8", "replace"))
    for title in titles(pdf.outline):
        yield "bookmark", title
    for name in pdf.attachments:
        yield "attached file", name


def loose_fonts(pdf):
    """Fonts named but not included, which a printer or another computer will swap."""
    bad = set()
    for page in pdf.pages:
        for font in ((page.get("/Resources") or {}).get("/Font") or {}).values():
            font = font.get_object()
            if font.get("/Subtype") == "/Type3":
                continue
            inner = font["/DescendantFonts"][0].get_object() if "/DescendantFonts" in font else font
            details = inner.get("/FontDescriptor")
            if not details or not any(k in details.get_object() for k in ("/FontFile", "/FontFile2", "/FontFile3")):
                bad.add(str(font.get("/BaseFont", "unnamed")).lstrip("/"))
    return sorted(bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--max-pages", type=int)
    ap.add_argument("--terms")
    o = ap.parse_args()
    pdf = PdfReader(o.pdf)
    if pdf.is_encrypted:
        raise ValueError("the PDF is locked with a password")
    terms = []
    if o.terms:
        terms = [t.strip() for t in open(o.terms, encoding="utf-8") if t.strip()]
        if not terms:
            raise ValueError(f"{o.terms} is empty, so nothing would be searched for")
    found = list(places(pdf))
    fix = []

    pages = len(pdf.pages)
    box = pdf.pages[0].mediabox
    w, h = float(box.width), float(box.height)
    paper = next((n for n, (x, y) in {"A4": (595, 842), "US Letter": (612, 792)}.items() if abs(w - x) < 3 and abs(h - y) < 3), "another size")
    print(f"{pages} pages, {paper} ({w / 72:.2f} x {h / 72:.2f} in)")
    if o.max_pages and pages > o.max_pages:
        fix.append(f"{pages} pages, and the limit is {o.max_pages}")
    empty = [i for i, page in enumerate(pdf.pages, 1) if not (page.extract_text() or "").strip()]
    if empty:
        fix.append(f"no readable text on page {', '.join(map(str, empty))}: names there cannot be searched for")
    for font in loose_fonts(pdf):
        fix.append(f"font not included in the file: {font}")
    for where, words in found:
        if "comment" in where or where == "attached file":
            fix.append(f"left in the file, {where}: {str(words)[:60]!r}")
        if terms and where.endswith("/Author") and str(words).strip():
            fix.append(f"author named in the document details: {str(words)[:60]!r}")
        for term in terms:
            if re.search(rf"(?<!\w){re.escape(plain(term))}(?!\w)", plain(words)):
                fix.append(f"{term!r} in {where}")
    for line in dict.fromkeys(fix):
        print(f"FIX  {line}")
    if not fix:
        print("nothing found")
    if terms:
        print("Not searched: words inside pictures. Look at every figure for names, logos, and faces.")
    else:
        print("Names were not searched for (no --terms).")
    return 1 if fix else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"could not check: {e}", file=sys.stderr)
        sys.exit(2)
