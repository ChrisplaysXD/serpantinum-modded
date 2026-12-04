var TIER_MUSIC = 0;
var TIER_OTHER = 1;
var TIER_BROWSER = 2;
var MIN_BROWSER_ART_WIDTH = 200;

var MUSIC_APP_IDS = [
    "spotify", "mpv", "vlc", "rhythmbox", "audacious", "clementine", "strawberry",
    "elisa", "lollypop", "cmus", "mpd", "quodlibet", "tidal", "deezer",
    "youtube-music", "ncmpcpp", "deadbeef", "harmony", "jellyfin", "navidrome",
    "mopidy", "songbird", "exaile", "banshee", "youtube music", "foobar2000",
    "music bee", "musik"
];

var BROWSER_APP_IDS = [
    "chromium-browser", "google-chrome", "chrome", "brave-browser", "brave",
    "firefox", "firefox-esr", "mozilla-firefox", "microsoft-edge", "edge",
    "opera", "opera-gx", "vivaldi", "vivaldi-stable", "zen", "zen-browser",
    "librewolf", "waterfox", "chromium", "falkon", "qutebrowser", "epiphany",
    "surf", "dillo"
];

function normalizeId(value) {
    return String(value || "").toLowerCase().trim();
}

function idCandidates(desktopEntry, identity, dbusName) {
    var out = [];
    var de = normalizeId(desktopEntry);
    var ident = normalizeId(identity);
    var dbus = normalizeId(dbusName);
    if (de) out.push(de);
    if (ident) out.push(ident);
    if (dbus) {
        var parts = dbus.split(".");
        var last = parts[parts.length - 1];
        if (last) out.push(last);
        var marker = "mediaplayer2.";
        var at = dbus.indexOf(marker);
        if (at >= 0) {
            var rest = dbus.substring(at + marker.length);
            var first = rest.split(".")[0];
            if (first) out.push(first);
        }
    }
    return out;
}

function matchList(candidates, list) {
    for (var i = 0; i < candidates.length; i++) {
        var candidate = candidates[i];
        if (!candidate) continue;
        for (var j = 0; j < list.length; j++) {
            var entry = list[j];
            if (candidate === entry) return entry;
            var segments = candidate.split(/[.\s-]+/);
            for (var k = 0; k < segments.length; k++) {
                if (segments[k] === entry) return entry;
            }
        }
    }
    return null;
}

function classify(desktopEntry, identity, dbusName) {
    var candidates = idCandidates(desktopEntry, identity, dbusName);
    var browser = matchList(candidates, BROWSER_APP_IDS);
    if (browser) {
        return { tier: TIER_BROWSER, isMusic: false, isBrowser: true, id: browser };
    }
    var music = matchList(candidates, MUSIC_APP_IDS);
    if (music) {
        return { tier: TIER_MUSIC, isMusic: true, isBrowser: false, id: music };
    }
    return { tier: TIER_OTHER, isMusic: false, isBrowser: false, id: normalizeId(desktopEntry) };
}

function isUsableArt(artWidth, isBrowser) {
    if (!isBrowser) return true;
    var width = Number(artWidth);
    return isFinite(width) && width >= MIN_BROWSER_ART_WIDTH;
}

function selectThemeSource(candidates) {
    if (!candidates || !candidates.length) return null;
    var eligible = [];
    for (var i = 0; i < candidates.length; i++) {
        var candidate = candidates[i];
        if (!candidate) continue;
        var info = classify(candidate.desktopEntry, candidate.identity, candidate.dbusName);
        candidate.tier = info.tier;
        candidate.isMusic = info.isMusic;
        candidate.isBrowser = info.isBrowser;
        candidate.id = info.id;
        var ok = false;
        if (info.tier === TIER_MUSIC) {
            ok = !!(candidate.hasArt || candidate.hasTrack);
        } else if (info.tier === TIER_OTHER) {
            ok = !!(candidate.isPlaying || candidate.hasTrack);
        } else {
            ok = !!candidate.isPlaying;
        }
        if (ok) eligible.push(candidate);
    }
    if (!eligible.length) return null;
    eligible.sort(function (a, b) {
        if (a.tier !== b.tier) return a.tier - b.tier;
        if (!!a.isPlaying !== !!b.isPlaying) return a.isPlaying ? -1 : 1;
        if (!!a.hasTrack !== !!b.hasTrack) return a.hasTrack ? -1 : 1;
        if (!!a.hasArt !== !!b.hasArt) return a.hasArt ? -1 : 1;
        var an = normalizeId(a.dbusName);
        var bn = normalizeId(b.dbusName);
        if (an < bn) return -1;
        if (an > bn) return 1;
        return 0;
    });
    return eligible[0];
}

if (typeof module !== "undefined" && typeof module.exports !== "undefined") {
    module.exports = {
        TIER_MUSIC: TIER_MUSIC,
        TIER_OTHER: TIER_OTHER,
        TIER_BROWSER: TIER_BROWSER,
        MIN_BROWSER_ART_WIDTH: MIN_BROWSER_ART_WIDTH,
        MUSIC_APP_IDS: MUSIC_APP_IDS,
        BROWSER_APP_IDS: BROWSER_APP_IDS,
        normalizeId: normalizeId,
        classify: classify,
        isUsableArt: isUsableArt,
        selectThemeSource: selectThemeSource
    };
}
