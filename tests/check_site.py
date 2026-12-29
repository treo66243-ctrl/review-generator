#!/usr/bin/env python3
"""Visitor-protection checks for this static site.

Run before publishing:  python3 tests/check_site.py
Fails if a page loses its <title>, gains an accidental noindex
(404.html excepted), links to a missing internal file, or if
sitemap.xml points at a file that does not exist.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    errors = []
    html_files = []
    for root, _dirs, files in os.walk(ROOT):
        if ".git" in root:
            continue
        for name in files:
            if name.endswith(".html"):
                html_files.append(os.path.join(root, name))
    if not html_files:
        errors.append("no html files found")
    for path in html_files:
        rel = os.path.relpath(path, ROOT)
        text = open(path, encoding="utf-8", errors="replace").read()
        if "<title>" not in text:
            errors.append(f"{rel}: missing <title>")
        if "noindex" in text and os.path.basename(path) != "404.html":
            errors.append(f"{rel}: contains noindex")
        for attr in re.findall(r'(?:href|src)="([^"]+)"', text):
            if attr.startswith(("http://", "https://", "#", "mailto:", "data:", "javascript:")):
                continue
            target = unquote(attr.split("#")[0].split("?")[0])
            if not target:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if os.path.isdir(resolved):
                resolved = os.path.join(resolved, "index.html")
            if not os.path.exists(resolved):
                errors.append(f"{rel}: broken internal link {attr}")
    sitemap = os.path.join(ROOT, "sitemap.xml")
    if os.path.exists(sitemap):
        tree = ET.parse(sitemap)
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        for loc in tree.getroot().findall(".//sm:loc", ns):
            parts = [x for x in urlparse(loc.text.strip()).path.split("/") if x]
            rel = "/".join(parts[1:]) if len(parts) > 1 else ""
            if rel == "" or rel.endswith("/"):
                rel = os.path.join(rel, "index.html")
            if not os.path.exists(os.path.join(ROOT, rel)):
                errors.append(f"sitemap: {loc.text} -> missing file {rel}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: {len(html_files)} html files, internal links and sitemap consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
