"""Only source-verified render files may be shown in the gallery."""
import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPROVED = Path(__file__).with_name("render-gallery-approved.json")
GENERATED = Path(__file__).with_name("render-gallery-generated.json")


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
        # Reviewed original furniture render, published in Broken Sky issue #3.
        pins["art/first-light/hearth-lounge.webp"] = {"sha256": "4a1ac3e96fdccdd8750aacf77bfe2fb27108ee43ed194b1b8375ab9072b405ba"}
        production = json.loads(GENERATED.read_text())
        allowed_generated = set()
        by_id = {}
        for sha, item in production.items():
            self.assertRegex(sha, r"^[a-f0-9]{40}$")
            self.assertRegex(item["sha256"], r"^[a-f0-9]{64}$")
            self.assertRegex(item["ref"], r"^work/SK-[0-9]+$")
            self.assertRegex(item["path"], r"^deliveries/SK-[0-9]+/renders/" + re.escape(item["id"]) + r"\.webp$")
            full = f"renders/{sha}.webp"
            thumb = f"renders/{sha}-sm.webp"
            allowed_generated.update((full, thumb))
            self.assertNotIn(item["id"], by_id)
            by_id[item["id"]] = (full, thumb)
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
            for extra in row.get("views", []):
                refs.add(extra["image"])
        self.assertEqual(refs, set(pins) | allowed_generated)
        gallery = {r["id"]: r for r in d["cards"]}
        for i, (full, thumb) in by_id.items():
            self.assertEqual((gallery[i]["image"], gallery[i]["thumb"]), (full, thumb))
        catalog = json.loads((ROOT / "docs" / "skykeeper-catalog.json").read_text())
        self.assertEqual({r["id"] for r in catalog["entries"] if r["verifiedRender"]}, set(gallery))
        self.assertEqual(len(catalog["entries"]), 1267)
        self.assertEqual(len(gallery), 1267)
        self.assertEqual(len(production), 528)
        self.assertEqual({r["browseCategory"] for r in d["cards"]}, {"landmarks", "buildings", "assets", "vegetation"})
        self.assertLess(html.index('id="studio-landmarks"'), html.index('id="asset-catalog"'))
        self.assertLess(html.index('id="asset-catalog"'), html.index('id="browse"'))
        self.assertNotIn("Verified renders.", html)
        self.assertNotIn("Complete asset catalog.", html)
        self.assertEqual(html.count("data-group="), 4)
        chips = re.findall(
            r'data-group="(landmarks|buildings|assets|vegetation)"[^>]*><span>([^<]+)</span>', html
        )
        self.assertEqual(chips, [("landmarks","Landmarks"),("buildings","Buildings"),("assets","Assets"),("vegetation","Vegetation")])
        self.assertIn('<template id="production-register-data">', html)
        grid = (ROOT / "docs" / "skykeeper-catalog.js").read_text()
        self.assertIn(".filter(r=>r.render)", grid)
        self.assertNotIn("No render yet", grid)
        self.assertNotIn("42 original First Light models.", html)
        self.assertEqual(len(d["originalModels"]), 42)
        self.assertEqual(len(d["studio"]), 13)
        self.assertEqual(len(d["cards"]), len(set(row["id"] for row in d["cards"])))
        for path, entry in pins.items():
            with self.subTest(path=path):
                if path != "art/first-light/hearth-lounge.webp":
                    self.assertRegex(path, r"^(?:art/(?:first-light/models|landmark-stills|verified-archive)|building-queue/evidence)/[A-Za-z0-9_.-]+\.webp$")
                self.assertEqual(
                    hashlib.sha256((ROOT / "docs" / path).read_bytes()).hexdigest(),
                    entry["sha256"],
                )
