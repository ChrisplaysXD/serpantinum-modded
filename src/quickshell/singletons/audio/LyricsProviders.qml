import QtQuick
import "LyricsParse.js" as LyricsParse

QtObject {
    id: root

    property var session: null
    property var candidates: []
    property bool running: false
    signal finished()

    property int _runId: 0
    property int _pending: 0
    property bool _settled: true

    property Timer _deadline: Timer {
        interval: 7000
        repeat: false
        onTriggered: root._finish()
    }

    function start(session) {
        _runId++;
        _settled = false;
        _pending = 5;
        running = true;
        candidates = [];
        root.session = session || {};
        _deadline.restart();

        var runId = _runId;
        var s = root.session;
        var report = function(provider, lines) {
            if (runId !== root._runId || root._settled) return;
            var norm = [];
            try { norm = LyricsParse.normalizeLines(lines || []); } catch (e) { norm = lines || []; }
            if (norm && norm.length > 0) {
                var tier = LyricsParse.qualityTier(norm);
                var next = root.candidates.slice();
                next.push({ provider: provider, tier: tier, lines: norm });
                root.candidates = next;
            }
            root._providerDone();
        };

        _fetchLrclib(s, report);
        _fetchNetease(s, report);
        _fetchLrcRed(s, report);
        _fetchUnison(s, report);
        _fetchLyricsPlus(s, report);
    }

    function _providerDone() {
        if (_settled) return;
        _pending--;
        if (_pending <= 0) _finish();
    }

    function _finish() {
        if (_settled) return;
        _settled = true;
        _deadline.stop();
        running = false;
        finished();
    }

    function _get(url, headers, cb) {
        var xhr = new XMLHttpRequest();
        var called = false;
        function fire(status, text) {
            if (called) return;
            called = true;
            cb(status, text || "");
        }
        xhr.open("GET", url);
        if (headers) {
            for (var k in headers) xhr.setRequestHeader(k, headers[k]);
        }
        xhr.onreadystatechange = function() {
            if (xhr.readyState !== XMLHttpRequest.DONE) return;
            fire(xhr.status, xhr.responseText);
        };
        xhr.onerror = function() { fire(0, ""); };
        xhr.send();
    }

    function cleanString(str) {
        if (!str) return "";
        var s = String(str);
        s = s.replace(/\.(?:mp3|flac|wav|m4a|ogg|aac|wma|opus)$/i, "");
        s = s.replace(/[\u2018\u2019\u201A\u201B\u2032\u2035]/g, "'");
        s = s.replace(/\s*[\(\[\{](?:feat\.?|ft\.?|with|official|video|audio|lyrics?|remaster(?:ed)?|deluxe|version|live|radio\s*edit|explicit|clean|bonus|mono|stereo)[^)\]\}]*[)\]\}]/gi, "");
        s = s.replace(/\s*[-–—|/]\s*(?:official(?:\s+music)?\s+video|lyrics?\s+video|audio|visualizer|mv)\s*$/gi, "");
        s = s.replace(/\s*[-–—|/]\s*$/g, "");
        s = s.replace(/^(?:группа|виа|the\s+band)\s+/gi, "");
        s = s.replace(/\s{2,}/g, " ").trim();
        return s;
    }

    function normalizeForMatch(str) {
        return cleanString(str).toLowerCase().replace(/[\u2018\u2019\u201A\u201B\u2032\u2035“”"']/g, "").replace(/\s+/g, " ").trim();
    }

    function splitCompoundTrack(str) {
        if (!str) return null;
        var cleaned = cleanString(str);
        var parts = cleaned.split(/\s*[-–—]\s*/);
        if (parts.length >= 2 && parts[0].trim() !== "" && parts[1].trim() !== "") {
            return { part1: cleanString(parts[0]), part2: cleanString(parts.slice(1).join(" - ")) };
        }
        return null;
    }

    function scoreDirect(candidateTitle, candidateArtist, wantTitle, wantArtist) {
        var t = normalizeForMatch(candidateTitle || "");
        var a = normalizeForMatch(candidateArtist || "");
        var wantT = normalizeForMatch(wantTitle || "");
        var wantA = normalizeForMatch(wantArtist || "");

        var titleScore = 0;
        if (t && wantT && t === wantT) titleScore = 40;
        else if (t && wantT && (t.indexOf(wantT) !== -1 || wantT.indexOf(t) !== -1)) titleScore = 18;

        var artistScore = 0;
        if (a && wantA && a === wantA) artistScore = 35;
        else if (a && wantA && (a.indexOf(wantA) !== -1 || wantA.indexOf(a) !== -1)) artistScore = 18;

        if (wantA && artistScore < 18) return -100;
        if (wantT && titleScore < 18) return -100;
        return titleScore + artistScore;
    }

    function scoreTitleArtist(candidateTitle, candidateArtist, wantTitle, wantArtist) {
        var s1 = scoreDirect(candidateTitle, candidateArtist, wantTitle, wantArtist);
        var compound = splitCompoundTrack(wantTitle);
        if (compound) {
            var s2 = scoreDirect(candidateTitle, candidateArtist, compound.part2, compound.part1);
            var s3 = scoreDirect(candidateTitle, candidateArtist, compound.part1, compound.part2);
            return Math.max(s1, s2, s3);
        }
        return s1;
    }

    function scoreDuration(candidateSec, targetSec) {
        var dur = Number(candidateSec || 0);
        var target = Number(targetSec || 0);
        if (!(dur > 0 && target > 0)) return 0;
        var diff = Math.abs(dur - target);
        if (diff <= 1.5) return 28;
        if (diff <= 3) return 18;
        if (diff <= 6) return 8;
        if (diff > 15) return -40;
        return -Math.min(24, diff);
    }

    function pickBestNetEaseSong(songs, wantTitle, wantArtist, targetDurSec) {
        if (!songs || songs.length === 0) return null;
        var best = null;
        var bestScore = -999;
        for (var i = 0; i < songs.length; i++) {
            var s = songs[i];
            var artist = "";
            if (s.ar && s.ar.length > 0) artist = s.ar[0].name || "";
            else if (s.artists && s.artists.length > 0) artist = s.artists[0].name || "";
            var score = scoreTitleArtist(s.name || "", artist, wantTitle || "", wantArtist || "");
            if (score < 0) continue;
            var dur = ((s.dt || s.duration || 0) / 1000.0);
            score += scoreDuration(dur, targetDurSec || 0);
            if (score > bestScore) {
                bestScore = score;
                best = s;
            }
        }
        if (!best || bestScore < 55) return null;
        return best;
    }

    function pickLrclibSearch(list, s) {
        if (!Array.isArray(list)) return null;
        var best = null;
        var bestScore = -999;
        var target = Number(s.durationSec || 0);
        for (var i = 0; i < list.length; i++) {
            var item = list[i];
            if (!item || item.instrumental) continue;
            var sc = scoreTitleArtist(item.trackName || item.name || "", item.artistName || "", s.title, s.artist);
            if (sc < 0) continue;
            var dur = Number(item.duration || 0);
            if (dur > 0 && target > 0 && Math.abs(dur - target) > 2.5) continue;
            if (dur > 0 && target > 0) sc += Math.max(0, 10 - Math.abs(dur - target) * 4);
            if (item.hasWordSync) sc += 5;
            if (sc > bestScore) {
                bestScore = sc;
                best = item;
            }
        }
        return best;
    }

    function pickLrcRedHit(hits, s) {
        if (!Array.isArray(hits)) return null;
        var best = null;
        var bestScore = -999;
        var target = Number(s.durationSec || 0);
        for (var i = 0; i < hits.length; i++) {
            var h = hits[i];
            if (!h || !h.isrc) continue;
            var sc = scoreTitleArtist(h.title || "", h.artist || "", s.title, s.artist);
            if (sc < 0) continue;
            var dur = Number(h.duration || 0);
            if (dur > 0 && target > 0 && Math.abs(dur - target) > 5) continue;
            if (dur > 0 && target > 0) sc += Math.max(0, 10 - Math.abs(dur - target) * 2);
            if (sc > bestScore) {
                bestScore = sc;
                best = h;
            }
        }
        return best;
    }

    function _fetchLrclib(s, report) {
        var title = cleanString(s.title || s.rawTitle || "");
        var artist = cleanString(s.artist || s.rawArtist || "");
        var album = cleanString(s.album || "");
        var dur = Number(s.durationSec || 0);
        var headers = { "Lrclib-Client": "serpantinum-shell" };
        var done = false;
        function finish(lines) {
            if (done) return;
            done = true;
            report("lrclib", lines || []);
        }
        function applyRecord(rec) {
            if (!rec) return [];
            var lines = [];
            if (rec.lyricsfile) {
                try { lines = LyricsParse.parseLyricsFileYaml(rec.lyricsfile); } catch (e) { lines = []; }
                if (lines && lines.length > 0) return lines;
            }
            if (rec.syncedLyrics) {
                try { lines = LyricsParse.parseLrcText(rec.syncedLyrics); } catch (e) { lines = []; }
                if (lines && lines.length > 0) return lines;
            }
            if (rec.plainLyrics) {
                try { lines = LyricsParse.parsePlainText(rec.plainLyrics); } catch (e) { lines = []; }
                if (lines && lines.length > 0) return lines;
            }
            return [];
        }
        function search() {
            var q = (artist + " " + title).trim() || title;
            if (!q) { finish([]); return; }
            _get("https://lrclib.net/api/search?q=" + encodeURIComponent(q), headers, function(status, text) {
                if (status !== 200 || !text) { finish([]); return; }
                var list = null;
                try { list = JSON.parse(text); } catch (e) { list = null; }
                var best = pickLrclibSearch(list, { title: title, artist: artist, durationSec: dur });
                if (!best || !best.id) { finish([]); return; }
                _get("https://lrclib.net/api/get/" + encodeURIComponent(String(best.id)), headers, function(st2, t2) {
                    var rec = null;
                    if (st2 === 200 && t2) { try { rec = JSON.parse(t2); } catch (e) { rec = null; } }
                    var lines = applyRecord(rec);
                    if (lines.length === 0) lines = applyRecord(best);
                    finish(lines);
                });
            });
        }
        if (!title || !artist) { search(); return; }
        var params = "track_name=" + encodeURIComponent(title) + "&artist_name=" + encodeURIComponent(artist);
        if (album) params += "&album_name=" + encodeURIComponent(album);
        if (dur > 1) params += "&duration=" + encodeURIComponent(String(Math.round(dur)));
        _get("https://lrclib.net/api/get?" + params, headers, function(status, text) {
            if (status === 200 && text) {
                var rec = null;
                try { rec = JSON.parse(text); } catch (e) { rec = null; }
                var lines = applyRecord(rec);
                if (lines.length > 0) { finish(lines); return; }
            }
            search();
        });
    }

    function _fetchNetease(s, report) {
        var title = cleanString(s.title || s.rawTitle || "");
        var artist = cleanString(s.artist || s.rawArtist || "");
        var dur = Number(s.durationSec || 0);
        var headers = { "Referer": "https://music.163.com", "User-Agent": "Mozilla/5.0" };
        var done = false;
        function finish(lines) {
            if (done) return;
            done = true;
            report("netease", lines || []);
        }
        var q = (artist + " " + title).trim() || title;
        if (!q) { finish([]); return; }
        var url = "https://music.163.com/api/cloudsearch/pc?s=" + encodeURIComponent(q) + "&type=1&limit=8&offset=0";
        _get(url, headers, function(status, text) {
            if (status !== 200 || !text) { finish([]); return; }
            var resp = null;
            try { resp = JSON.parse(text); } catch (e) { resp = null; }
            var songs = resp && resp.result && resp.result.songs ? resp.result.songs : [];
            var best = pickBestNetEaseSong(songs, title, artist, dur);
            if (!best || !best.id) { finish([]); return; }
            var lurl = "https://music.163.com/api/song/lyric?id=" + encodeURIComponent(String(best.id)) + "&lv=1&kv=1&tv=-1&yv=1";
            _get(lurl, headers, function(st2, t2) {
                if (st2 !== 200 || !t2) { finish([]); return; }
                var lr = null;
                try { lr = JSON.parse(t2); } catch (e) { lr = null; }
                var lines = [];
                if (lr && lr.yrc && lr.yrc.lyric) {
                    try { lines = LyricsParse.parseYrc(lr.yrc.lyric); } catch (e) { lines = []; }
                }
                if ((!lines || lines.length === 0) && lr && lr.klyric && lr.klyric.lyric) {
                    try { lines = LyricsParse.parseYrc(lr.klyric.lyric); } catch (e) { lines = []; }
                }
                if ((!lines || lines.length === 0) && lr && lr.lrc && lr.lrc.lyric) {
                    try { lines = LyricsParse.parseLrcText(lr.lrc.lyric); } catch (e) { lines = []; }
                }
                finish(lines);
            });
        });
    }

    function _fetchLrcRed(s, report) {
        var title = cleanString(s.title || s.rawTitle || "");
        var artist = cleanString(s.artist || s.rawArtist || "");
        var dur = Number(s.durationSec || 0);
        var ua = "Serpantinum-Shell (https://github.com/ChrisplaysXD/serpantinum-modded)";
        var headers = { "User-Agent": ua, "X-Client-ID": ua };
        var done = false;
        function finish(lines) {
            if (done) return;
            done = true;
            report("lrc.red", lines || []);
        }
        var q = (artist + " " + title).trim() || title;
        if (!q) { finish([]); return; }
        _get("https://lrc.red/search.json?q=" + encodeURIComponent(q), headers, function(status, text) {
            if (status !== 200 || !text) { finish([]); return; }
            var resp = null;
            try { resp = JSON.parse(text); } catch (e) { resp = null; }
            var hits = resp && Array.isArray(resp.hits) ? resp.hits : [];
            var best = pickLrcRedHit(hits, { title: title, artist: artist, durationSec: dur });
            if (!best || !best.isrc) { finish([]); return; }
            _get("https://lrc.red/s/" + encodeURIComponent(best.isrc) + ".ttml", headers, function(st2, t2) {
                if (st2 !== 200 || !t2) { finish([]); return; }
                var lines = [];
                try { lines = LyricsParse.parseTtml(t2); } catch (e) { lines = []; }
                finish(lines);
            });
        });
    }

    function _fetchUnison(s, report) {
        var title = cleanString(s.title || s.rawTitle || "");
        var artist = cleanString(s.artist || s.rawArtist || "");
        var album = cleanString(s.album || "");
        var dur = Number(s.durationSec || 0);
        var headers = { "User-Agent": "Serpantinum-Shell (https://github.com/ChrisplaysXD/serpantinum-modded)" };
        var done = false;
        function finish(lines) {
            if (done) return;
            done = true;
            report("unison", lines || []);
        }
        if (!title || !artist) { finish([]); return; }
        var params = "song=" + encodeURIComponent(title) + "&artist=" + encodeURIComponent(artist);
        if (album) params += "&album=" + encodeURIComponent(album);
        if (dur > 1) params += "&duration=" + encodeURIComponent(String(Math.round(dur)));
        _get("https://unison.betterlyrics.org/lyrics?" + params, headers, function(status, text) {
            if (status !== 200 || !text) { finish([]); return; }
            var resp = null;
            try { resp = JSON.parse(text); } catch (e) { resp = null; }
            var ttml = resp && resp.success && resp.data ? resp.data.lyrics : "";
            if (!ttml) { finish([]); return; }
            var lines = [];
            try { lines = LyricsParse.parseTtml(ttml); } catch (e) { lines = []; }
            finish(lines);
        });
    }

    function _fetchLyricsPlus(s, report) {
        var title = cleanString(s.title || s.rawTitle || "");
        var artist = cleanString(s.artist || s.rawArtist || "");
        var album = cleanString(s.album || "");
        var dur = Number(s.durationSec || 0);
        var headers = { "User-Agent": "Serpantinum-Shell (https://github.com/ChrisplaysXD/serpantinum-modded)" };
        var mirrors = [
            "https://lyricsplus.binimum.org",
            "https://lyricsplus.atomix.one",
            "https://lyrics-plus-backend.vercel.app",
            "https://lyricsplus.prjktla.my.id",
            "https://lyricsplus-seven.vercel.app"
        ];
        var done = false;
        function finish(lines) {
            if (done) return;
            done = true;
            report("lyricsplus", lines || []);
        }
        if (!title || !artist) { finish([]); return; }
        var params = "title=" + encodeURIComponent(title) + "&artist=" + encodeURIComponent(artist);
        if (album) params += "&album=" + encodeURIComponent(album);
        if (dur > 1) params += "&duration=" + encodeURIComponent(String(Math.round(dur)));
        function tryMirror(idx) {
            if (idx >= mirrors.length) { finish([]); return; }
            _get(mirrors[idx] + "/v2/lyrics/get?" + params, headers, function(status, text) {
                if (status !== 200 || !text) { tryMirror(idx + 1); return; }
                var payload = null;
                try { payload = JSON.parse(text); } catch (e) { payload = null; }
                if (!payload || !Array.isArray(payload.lyrics) || payload.lyrics.length === 0) {
                    tryMirror(idx + 1);
                    return;
                }
                var lines = [];
                try { lines = LyricsParse.parseLyricsPlusJson(payload); } catch (e) { lines = []; }
                if (!lines || lines.length === 0) { tryMirror(idx + 1); return; }
                var first = String(lines[0].text || "").toLowerCase();
                var t = title.toLowerCase();
                var a = artist.toLowerCase();
                if (first && ((t && first.indexOf(t) !== -1) || (a && first.indexOf(a) !== -1))) {
                    lines = lines.slice(1);
                }
                finish(lines);
            });
        }
        tryMirror(0);
    }
}
