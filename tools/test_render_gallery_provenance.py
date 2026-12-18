"""Only source-verified render files may be shown in the gallery."""
import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVED = Path(__file__).with_name("render-gallery-approved.json")


class ImageReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"img", "source", "image"}:
            for key in ("src", "href", "xlink:href"):
                if attrs.get(key):
                    self.refs.add(attrs[key])
            for candidate in (attrs.get("srcset") or "").split(","):
                if candidate.strip():
                    self.refs.add(candidate.strip().split()[0])
        if attrs.get("poster"):
            self.refs.add(attrs["poster"])
        if tag == "meta" and attrs.get("property", attrs.get("name", "")).lower().startswith(("og:image", "twitter:image")):
            if attrs.get("content"):
                self.refs.add(attrs["content"])
        if tag == "link" and attrs.get("as") == "image" and attrs.get("href"):
            self.refs.add(attrs["href"])


class RenderGalleryProvenanceTest(unittest.TestCase):
    def test_display_images_match_reviewed_render_files(self):
        html = (ROOT / "docs" / "skykeeper-renders.html").read_text()
        pins = json.loads(APPROVED.read_text())
        d = json.loads(re.search(r'<script id="data"[^>]*>(.*?)</script>', html, re.S)[1])
        self.assertNotIn("data:image", html.lower())
        parser = ImageReferences()
        parser.feed(html)
        refs = parser.refs | {d["hero"]}
        refs.update(re.findall(r"url\(\s*['\"]?([^\s)'\"]+\.(?:png|jpe?g|webp|gif|avif|svg))", html, re.I))
        records = d["cards"] + d["studio"] + [x for x in d["feature"] if isinstance(x, dict)]
        for row in records:
            refs.add(row["image"])
            if row.get("thumb"):
                refs.add(row["thumb"])
        self.assertEqual(refs, set(pins))
        self.assertEqual(len(d["originalModels"]), 42)
        self.assertEqual(len(d["studio"]), 13)
        self.assertEqual(len(d["cards"]), len(set(row["id"] for row in d["cards"])))
        for path, entry in pins.items():
            with self.subTest(path=path):
                self.assertRegex(path, r"^art/(?:first-light/models|landmark-stills)/[A-Za-z0-9-]+\.webp$")
                self.assertEqual(
                    hashlib.sha256((ROOT / "docs" / path).read_bytes()).hexdigest(),
                    entry["sha256"],
                )
