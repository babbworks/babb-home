"""Stream videos metadata/block contract.

Videos live on YouTube; the repo carries metadata only. These tests pin
the playlist, the four videos, privacy-enhanced embeds, and the tab wiring
so a spec update cannot silently drop or stale the Videos surface.
"""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXPECTED = [
    ("BXnidxQubw0", "Stream kernel close-up", "3:38"),
    ("00fbD_hQXT4", "The logic that creates the Stream kernel", "3:38"),
    ("b0nDht2CPqQ", "The Token Case", "1:25"),
    ("VVqIzknCh-c", "Stream from nothing", "2:23"),
]


class StreamVideosTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "_data/stream_videos.json").read_text())

    def test_playlist_and_videos(self):
        self.assertEqual(self.data["playlist"]["id"], "PLDSKtkoosqTo")
        self.assertEqual(
            [(v["id"], v["title"], v["duration"]) for v in self.data["videos"]],
            EXPECTED,
        )

    def test_privacy_enhanced_embeds_only(self):
        urls = [self.data["playlist"]["embed_url"]] + [
            v["embed_url"] for v in self.data["videos"]
        ]
        for url in urls:
            self.assertTrue(url.startswith("https://www.youtube-nocookie.com/embed/"), url)
        block = (ROOT / "_includes/stream-videos-block.html").read_text()
        self.assertNotIn("youtube.com/embed", block.replace("youtube-nocookie.com/embed", ""))
        self.assertIn('loading="lazy"', block)
        self.assertNotIn("autoplay;", block)
        self.assertNotIn("autoplay=", block)

    def test_embed_params_no_overlay(self):
        # Control-bar fading is player-internal; autohide/modestbranding are
        # deprecated no-ops and must not creep back in as cargo cult.
        urls = [self.data["playlist"]["embed_url"]] + [
            v["embed_url"] for v in self.data["videos"]
        ]
        for url in urls:
            for param in ("rel=0", "playsinline=1", "iv_load_policy=3"):
                self.assertIn(param, url)
            self.assertNotIn("autohide", url)
            self.assertNotIn("modestbranding", url)
            self.assertNotIn("controls=0", url)
        # Per-video cards are standalone players, not playlist mode.
        for v in self.data["videos"]:
            self.assertNotIn("list=", v["embed_url"])
        self.assertIn("list=PLDSKtkoosqTo", self.data["playlist"]["embed_url"])
        # Nothing may sit over the iframe and keep the player in hover state.
        css = (ROOT / "assets/css/stream-videos.css").read_text()
        self.assertIn("aspect-ratio:16/9", css)
        self.assertNotIn("pointer-events", css)
        self.assertNotIn("::after", css)
        self.assertNotIn("::before", css)
        self.assertIn("box-shadow:none", css)
        self.assertNotIn("gradient", css)

    def test_no_video_files_in_repo(self):
        for v in self.data["videos"]:
            self.assertIsNone(v["poster"])  # placeholder until hash-reviewed local poster
            self.assertIsNone(v["transcript"])
            self.assertIn("TODO", v["transcript_placeholder"])

    def test_tab_and_start_wiring(self):
        plugin = (ROOT / "_plugins/generate_catalog_sections.rb").read_text()
        self.assertIn('{ "id" => "videos", "label" => "Videos", "when" => "path" }', plugin)
        catalog = (ROOT / "_data/catalog.yml").read_text()
        self.assertIn("videos_path: /standards/stream/videos/", catalog)
        start = (ROOT / "standards/stream/index.html").read_text()
        self.assertIn('stream-videos-block.html variant="start"', start)
        page = (ROOT / "standards/stream/videos/index.html").read_text()
        self.assertIn("catalog_section: videos", page)
        spec_update = (ROOT / "scripts/publishing/spec_update.py").read_text()
        self.assertIn('"Videos"', spec_update)


if __name__ == "__main__":
    unittest.main()
