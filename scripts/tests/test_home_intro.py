"""Home intro video: desktop-only, session-once, sound-on invariants."""
import hashlib
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def read(rel):
    return (ROOT / rel).read_text()


class HomeIntroTest(unittest.TestCase):
    def test_opt_in_home_only(self):
        self.assertIn("home_intro: true", read("index.html"))
        layout = read("_layouts/babb-narrative.html")
        self.assertIn("{% if page.home_intro %}{% include home-intro-video.html %}", layout)
        # Overlay is below the global nav in DOM order.
        self.assertLess(layout.index("sysbar.html"), layout.index("home-intro-video"))
        self.assertIn("page.home_intro", read("_includes/head.html"))

    def test_sound_on_never_silently_muted(self):
        js = read("assets/js/home-intro.js")
        self.assertIn("video.muted = false", js)
        self.assertNotIn("muted = true", js)
        self.assertNotIn("muted", read("_includes/home-intro-video.html"))
        # Blocked unmuted autoplay surfaces the explicit affordance.
        self.assertIn("attempt.catch", js)
        self.assertIn("playBtn.hidden = false", js)
        self.assertIn("Play with sound", read("_includes/home-intro-video.html"))

    def test_desktop_reduced_motion_session_gates(self):
        js = read("assets/js/home-intro.js")
        self.assertIn("(min-width: 1024px) and (hover: hover) and (pointer: fine)", js)
        self.assertIn("prefers-reduced-motion: reduce", js)
        self.assertIn("sessionStorage", js)
        self.assertIn("saveData", js)
        css = read("assets/css/home-intro.css")
        self.assertIn("@media (max-width: 1023px)", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)

    def test_no_download_before_eligibility(self):
        html = read("_includes/home-intro-video.html")
        self.assertIn('preload="none"', html)
        self.assertIn("data-src=", html)
        video_tag = html[html.index("<video"):html.index("</video>")]
        self.assertNotIn(" src=", video_tag.replace("data-src=", ""))
        self.assertNotIn(" poster=", video_tag.replace("data-poster=", ""))

    def test_skip_blink_and_nav(self):
        html = read("_includes/home-intro-video.html")
        self.assertIn('id="home-intro-skip"', html)
        self.assertIn('aria-label="Skip intro video"', html)
        js = read("assets/js/home-intro.js")
        self.assertIn('"ended", dismiss', js)
        self.assertIn('"Escape"', js)
        css = read("assets/css/home-intro.css")
        self.assertIn("top: 18px; right: 22px", css)  # skip, top right
        self.assertIn("object-fit: cover", css)        # fills the window
        self.assertIn("home-intro-blink", css)         # blink out
        self.assertIn("html.home-intro-active .sysbar", css)  # nav kept

    def test_media_assets_present_and_sized(self):
        video = ROOT / "assets/video/babb-intro.mp4"
        poster = ROOT / "assets/images/babb/babb-intro-poster.jpg"
        self.assertTrue(video.is_file())
        self.assertTrue(poster.is_file())
        # Compressed from the 24.4 MB upload; keep the intro lean.
        self.assertLess(video.stat().st_size, 8_000_000)
        self.assertLess(poster.stat().st_size, 200_000)
        digest = hashlib.sha256(video.read_bytes()).hexdigest()
        self.assertEqual(
            digest,
            "55708621ee5ba291d4e6d00115af20c0b89f47a6e9f2d3c1346896f0ac5506fc",
        )


if __name__ == "__main__":
    unittest.main()
