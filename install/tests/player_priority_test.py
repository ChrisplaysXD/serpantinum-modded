#!/usr/bin/env python3
import json
import shutil
import subprocess
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MODULE = REPO / "src" / "quickshell" / "media" / "playerPriority.js"
REAL_NODE = shutil.which("node")


def run_js(body):
    script = "const P = require(" + json.dumps(str(MODULE)) + ");\n" + body
    res = subprocess.run([REAL_NODE, "-e", script], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def classify(desktop_entry, identity, dbus_name):
    return run_js(
        "process.stdout.write(JSON.stringify(P.classify("
        + json.dumps(desktop_entry) + ","
        + json.dumps(identity) + ","
        + json.dumps(dbus_name) + ")));"
    )


def usable_art(width_js, is_browser):
    return run_js(
        "process.stdout.write(JSON.stringify(P.isUsableArt("
        + width_js + ", " + ("true" if is_browser else "false") + ")));"
    )


def select(candidates):
    body = (
        "var c = " + json.dumps(candidates) + ";\n"
        "var w = P.selectThemeSource(c);\n"
        "var index = w ? c.indexOf(w) : -1;\n"
        "process.stdout.write(JSON.stringify({"
        "index: index,"
        "same: w === (index >= 0 ? c[index] : null),"
        "player: w && w.player !== undefined ? w.player : null,"
        "tier: w ? w.tier : null,"
        "isMusic: w ? w.isMusic : null,"
        "isBrowser: w ? w.isBrowser : null"
        "}));"
    )
    return run_js(body)


class PlayerPriorityTests(unittest.TestCase):
    def setUp(self):
        if not REAL_NODE:
            self.skipTest("node is not available")

    def test_classify_spotify(self):
        result = classify("spotify", "Spotify", "org.mpris.MediaPlayer2.spotify")
        self.assertEqual(result["tier"], 0)
        self.assertTrue(result["isMusic"])
        self.assertFalse(result["isBrowser"])

    def test_classify_browser_wins_over_music_token(self):
        result = classify("chromium-browser", "Brave", "org.mpris.MediaPlayer2.brave.instance44959")
        self.assertEqual(result["tier"], 2)
        self.assertTrue(result["isBrowser"])
        self.assertFalse(result["isMusic"])

    def test_classify_identity_vlc(self):
        result = classify("", "VLC media player", "org.mpris.MediaPlayer2.vlc")
        self.assertEqual(result["tier"], 0)

    def test_classify_unknown(self):
        result = classify("", "Some Unknown Player", "org.mpris.MediaPlayer2.foo")
        self.assertEqual(result["tier"], 1)

    def test_classify_firefox(self):
        result = classify("firefox", "Mozilla Firefox", "org.mpris.MediaPlayer2.firefox")
        self.assertEqual(result["tier"], 2)

    def test_classify_dbus_youtube_music(self):
        result = classify("", "", "org.mpris.MediaPlayer2.youtube-music.instance1")
        self.assertEqual(result["tier"], 0)

    def test_is_usable_art(self):
        self.assertTrue(usable_art("200", True))
        self.assertFalse(usable_art("199", True))
        self.assertFalse(usable_art("0", True))
        self.assertFalse(usable_art("undefined", True))
        self.assertTrue(usable_art("150", False))

    def test_select_music_playing_beats_browser(self):
        result = select([
            {"desktopEntry": "spotify", "identity": "Spotify", "dbusName": "org.mpris.MediaPlayer2.spotify",
             "isPlaying": True, "hasTrack": True, "hasArt": True},
            {"desktopEntry": "firefox", "identity": "Mozilla Firefox", "dbusName": "org.mpris.MediaPlayer2.firefox",
             "isPlaying": True, "hasTrack": True, "hasArt": True},
        ])
        self.assertEqual(result["index"], 0)
        self.assertEqual(result["tier"], 0)

    def test_select_paused_music_with_track_beats_browser(self):
        result = select([
            {"desktopEntry": "spotify", "identity": "Spotify", "dbusName": "org.mpris.MediaPlayer2.spotify",
             "isPlaying": False, "hasTrack": True, "hasArt": False},
            {"desktopEntry": "firefox", "identity": "Mozilla Firefox", "dbusName": "org.mpris.MediaPlayer2.firefox",
             "isPlaying": True, "hasTrack": True, "hasArt": True},
        ])
        self.assertEqual(result["index"], 0)
        self.assertEqual(result["tier"], 0)

    def test_select_idle_music_lets_browser_win(self):
        result = select([
            {"desktopEntry": "spotify", "identity": "Spotify", "dbusName": "org.mpris.MediaPlayer2.spotify",
             "isPlaying": False, "hasTrack": False, "hasArt": False},
            {"desktopEntry": "firefox", "identity": "Mozilla Firefox", "dbusName": "org.mpris.MediaPlayer2.firefox",
             "isPlaying": True, "hasTrack": True, "hasArt": True},
        ])
        self.assertEqual(result["index"], 1)
        self.assertEqual(result["tier"], 2)

    def test_select_playing_browser_beats_stopped_browser(self):
        result = select([
            {"desktopEntry": "firefox", "identity": "Mozilla Firefox", "dbusName": "org.mpris.MediaPlayer2.firefox",
             "isPlaying": False, "hasTrack": True, "hasArt": True},
            {"desktopEntry": "brave-browser", "identity": "Brave", "dbusName": "org.mpris.MediaPlayer2.brave.instance1",
             "isPlaying": True, "hasTrack": True, "hasArt": True},
        ])
        self.assertEqual(result["index"], 1)

    def test_select_stopped_browser_only_is_null(self):
        result = select([
            {"desktopEntry": "firefox", "identity": "Mozilla Firefox", "dbusName": "org.mpris.MediaPlayer2.firefox",
             "isPlaying": False, "hasTrack": True, "hasArt": True},
        ])
        self.assertEqual(result["index"], -1)
        self.assertIsNone(result["tier"])

    def test_select_empty_is_null(self):
        result = select([])
        self.assertEqual(result["index"], -1)
        self.assertIsNone(result["tier"])

    def test_select_returns_same_object_and_player(self):
        result = select([
            {"desktopEntry": "spotify", "identity": "Spotify", "dbusName": "org.mpris.MediaPlayer2.spotify",
             "isPlaying": True, "hasTrack": True, "hasArt": True, "player": {"name": "music"}},
        ])
        self.assertEqual(result["index"], 0)
        self.assertTrue(result["same"])
        self.assertEqual(result["player"], {"name": "music"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
