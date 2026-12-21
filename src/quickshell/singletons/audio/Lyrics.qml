pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Mpris
import "../../"

Item {
    id: root

    property int subscribers: 0
    property var customPlayer: null
    readonly property var player: customPlayer || MprisController.activePlayer

    readonly property bool isMediaActive: {
        try {
            return !!player && player.playbackState !== MprisPlaybackState.Stopped && (player.trackTitle || "") !== "";
        } catch (e) {
            return false;
        }
    }
    readonly property string trackTitle: {
        try {
            return player ? String(player.trackTitle || "") : "";
        } catch (e) {
            return "";
        }
    }
    readonly property string trackArtist: {
        try {
            return player ? String(player.trackArtist || "") : "";
        } catch (e) {
            return "";
        }
    }
    readonly property string currentTrackKey: isMediaActive ? (trackArtist.trim() + " - " + trackTitle.trim()) : ""

    // Setting: lyrics.providerPriority (array of provider ids); default order below.
    readonly property var providerPriority: {
        let cfg = Config.getSetting("lyrics", {});
        let list = cfg && Array.isArray(cfg.providerPriority) ? cfg.providerPriority : [];
        return list.length > 0 ? list : ["lrc.red", "unison", "lyricsplus", "lrclib", "netease"];
    }

    property string _providerName: ""
    property int _providerTier: -1
    property bool _hasSync: true
    property string _lastLoggedWinner: ""
    property string _providerOverride: ""
    property var _providerStatus: []
    readonly property string providerName: _providerName
    readonly property int providerTier: _providerTier
    readonly property bool hasSync: _hasSync
    readonly property string providerOverride: _providerOverride
    readonly property var providerStatus: _providerStatus

    property var localCache: ({})

    function getMemCache() {
        if (typeof globalThis !== "undefined" && globalThis) {
            if (!globalThis._serpantinumLyrics) globalThis._serpantinumLyrics = {};
            return globalThis._serpantinumLyrics;
        }
        if (!root.localCache) root.localCache = {};
        return root.localCache;
    }

    property var lyrics: []
    property bool hasLyrics: false
    property bool loading: false
    property string activeFetchKey: ""
    property string lastFetchedKey: ""
    property real currentPosition: 0

    function findLineIndex(ly, pos) {
        if (!ly || ly.length === 0) return -1;
        let lo = 0;
        let hi = ly.length - 1;
        let idx = -1;
        while (lo <= hi) {
            let mid = (lo + hi) >> 1;
            if (pos >= ly[mid].time) {
                idx = mid;
                lo = mid + 1;
            } else {
                hi = mid - 1;
            }
        }
        return idx;
    }

    function stopFileRead() {
        fileProcess.startedKey = "";
        fileProcess.running = false;
    }

    function putMemCache(key, list) {
        let mem = getMemCache();
        if (!mem) return;
        if (mem[key] !== undefined) delete mem[key];
        mem[key] = list;
        let keys = Object.keys(mem);
        while (keys.length > 50) {
            delete mem[keys.shift()];
        }
    }

    readonly property int currentIndex: {
        if (!hasLyrics || !hasSync || lyrics.length === 0) return -1;
        return findLineIndex(lyrics, currentPosition);
    }

    function subscribe() {
        subscribers++;
        if (root.hasLyrics || root.isMediaActive) {
            syncPositionNow();
        }
        triggerSearch();
    }

    function unsubscribe() {
        subscribers = Math.max(0, subscribers - 1);
        if (subscribers === 0) {
            searchTimeoutTimer.stop();
            cacheReadProcess.targetKey = "";
            stopFileRead();
            if (loading) {
                loading = false;
                lastFetchedKey = "";
                activeFetchKey = "";
            }
        }
    }

    function getLineOpacity(idx, curIdx) {
        if (curIdx < 0) return 0.50;
        if (idx === curIdx) return 1.0;
        let d = Math.abs(idx - curIdx);
        if (d === 1) return 0.60;
        if (d === 2) return 0.38;
        return Math.max(0.20, 0.38 - ((d - 2) * 0.08));
    }

    property var _preparedWords: ({})

    function _getPreparedWords(modelData) {
        let words = modelData.words;
        if (!words || words.length === 0) return null;
        let key = modelData.time + "|" + modelData.text;
        let cached = root._preparedWords[key];
        if (cached) return cached;
        let n = words.length;
        let out = new Array(n);
        for (let i = 0; i < n; i++) {
            let w = words[i];
            let end = (w.endTime !== undefined && w.endTime > w.time) ? w.endTime : (i < n - 1 ? words[i + 1].time : (w.time + 0.8));
            let sp = "";
            if (i < n - 1) {
                let nextW = words[i + 1];
                if (!w.text.endsWith(" ") && !nextW.text.startsWith(" ")) {
                    // Japanese, Chinese and Korean syllables are timed one by one with no space between
                    let cjk = /[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\uff00-\uffef]$/.test(w.text)
                        || /^[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\uff00-\uffef]/.test(nextW.text);
                    if (!cjk && /\S/.test(w.text) && !/^[,.\!?:;)\]]/.test(nextW.text)) {
                        sp = " ";
                    }
                }
            }
            let esc = w.text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
            out[i] = { time: w.time, end: end, sp: sp, esc: esc };
        }
        root._preparedWords[key] = out;
        return out;
    }

    function renderActiveLineText(modelData, pos, highlightColor, textColor) {
        let prepared = root._getPreparedWords(modelData);
        if (!prepared) {
            return modelData.text !== "" ? modelData.text : "♪";
        }
        let n = prepared.length;
        let activeIdx = -1;
        for (let i = 0; i < n; i++) {
            let w = prepared[i];
            if (pos >= w.time && pos < w.end) {
                activeIdx = i;
                break;
            }
        }
        let highlight = highlightColor ? highlightColor.toString() : "#cba6f7";
        let baseText = textColor ? textColor.toString() : "#cdd6f4";
        let parsedTextCol = (textColor && textColor.r !== undefined) ? textColor : Qt.color(baseText);
        let upcoming = Qt.rgba(parsedTextCol.r, parsedTextCol.g, parsedTextCol.b, 0.40).toString();
        let html = "";
        for (let i = 0; i < n; i++) {
            let w = prepared[i];
            let col = i === activeIdx ? highlight : ((pos >= w.end || (activeIdx !== -1 && i < activeIdx)) ? baseText : upcoming);
            html += "<font color='" + col + "'>" + w.esc + "</font>" + w.sp;
        }
        return html.trim();
    }

    property real polledPosition: 0
    property real nextBoundaryTime: Infinity

    function computeNextBoundary() {
        let ly = root.lyrics;
        if (!root.hasLyrics || !root.hasSync || !ly || ly.length === 0) return Infinity;
        let p = root.currentPosition;
        let idx = findLineIndex(ly, p);
        let best = Infinity;
        if (idx + 1 < ly.length) best = ly[idx + 1].time;
        if (idx >= 0) {
            let words = ly[idx].words;
            if (words) {
                for (let i = 0; i < words.length; i++) {
                    let w = words[i];
                    let end = w._end !== undefined ? w._end : ((w.endTime !== undefined && w.endTime > w.time) ? w.endTime : (i < words.length - 1 ? words[i + 1].time : (w.time + 0.8)));
                    if (w.time > p && w.time < best) best = w.time;
                    if (end > p && end < best) best = end;
                }
            }
        }
        return best;
    }

    property real pendingJumpPosition: -1
    property real seekGuardTarget: 0
    property double seekGuardUntil: 0

    function noteSeek(t) {
        root.seekGuardTarget = t;
        root.seekGuardUntil = Date.now() + 1500;
        root.pendingJumpPosition = -1;
        root.polledPosition = t;
        root.currentPosition = t;
    }

    function applyPosition(pos) {
        if (typeof pos !== "number" || !isFinite(pos) || pos < 0) return;

        if (root.seekGuardUntil > 0) {
            if (Date.now() < root.seekGuardUntil && Math.abs(pos - root.seekGuardTarget) > 1.5) return;
            root.seekGuardUntil = 0;
        }

        root.polledPosition = pos;

        if (pos < root.currentPosition - 0.3) {
            let pending = root.pendingJumpPosition;
            if (pending >= 0 && Math.abs(pos - pending) < 1.5) {
                root.pendingJumpPosition = -1;
                root.currentPosition = pos;
            } else {
                root.pendingJumpPosition = pos;
            }
            return;
        }

        root.pendingJumpPosition = -1;
        if (pos >= root.nextBoundaryTime) {
            root.currentPosition = pos;
        }
    }

    onCurrentPositionChanged: root.nextBoundaryTime = root.computeNextBoundary()

    function syncPositionNow() {
        let pos = -1;
        if (root.player) {
            if (typeof root.player.positionChanged === "function") {
                root.player.positionChanged();
            }
            pos = root.player.position;
        } else {
            pos = MprisController.livePosition;
        }
        if (typeof pos === "number" && isFinite(pos) && pos >= 0) {
            root.polledPosition = pos;
            root.currentPosition = pos;
        }
    }

    function refreshForLyrics() {
        if (root.hasLyrics && root.subscribers > 0) {
            root.syncPositionNow();
        }
        root.nextBoundaryTime = root.computeNextBoundary();
    }

    onLyricsChanged: {
        root._preparedWords = ({});
        root.refreshForLyrics();
    }
    onHasLyricsChanged: root.refreshForLyrics()

    Timer {
        id: positionTimer
        interval: 100
        repeat: true
        running: root.subscribers > 0 && root.hasLyrics && root.hasSync && root.isMediaActive && (root.player ? root.player.isPlaying : false)
        onRunningChanged: {
            if (running) positionTimer.interval = 25;
        }
        onTriggered: {
            if (root.player) {
                if (typeof root.player.positionChanged === "function") {
                    root.player.positionChanged();
                }
                root.applyPosition(root.player.position);
            } else {
                root.applyPosition(MprisController.livePosition);
            }
            positionTimer.interval = (root.nextBoundaryTime - root.polledPosition < 0.3) ? 25 : 100;
        }
    }

    Timer {
        id: searchTimeoutTimer
        interval: 10000
        repeat: false
        onTriggered: {
            if (root.loading) {
                root.loading = false;
            }
        }
    }

    Connections {
        target: MprisController
        enabled: root.subscribers > 0
        function onLivePositionChanged() {
            if (!root.player || !root.player.isPlaying) {
                root.currentPosition = MprisController.livePosition;
            }
        }
        function onActivePlayerChanged() {
            if (!root.customPlayer) {
                root.triggerSearch();
            }
        }
    }

    Connections {
        target: root.player
        enabled: root.subscribers > 0
        function onPositionChanged() {
            if (!root.player) return;
            if (root.player.isPlaying) {
                if (!positionTimer.running) root.applyPosition(root.player.position);
            } else {
                root.pendingJumpPosition = -1;
                root.currentPosition = root.player.position;
            }
        }
        function onTrackTitleChanged() {
            root.triggerSearch();
        }
        function onTrackArtistChanged() {
            root.triggerSearch();
        }
        function onPlaybackStateChanged() {
            root.triggerSearch();
        }
    }

    onCurrentTrackKeyChanged: triggerSearch()
    onPlayerChanged: triggerSearch()

    property double lastAttemptAt: 0

    function resetPositionGuards() {
        root.pendingJumpPosition = -1;
        root.seekGuardUntil = 0;
    }

    function triggerSearch() {
        if (root.subscribers <= 0) return;

        if (!isMediaActive || currentTrackKey === "") {
            lastFetchedKey = "";
            activeFetchKey = "";
            lyrics = [];
            hasLyrics = false;
            loading = false;
            clearProviderInfo();
            root._providerOverride = "";
            root._providerStatus = [];
            lyricsProviders.candidates = [];
            searchTimeoutTimer.stop();
            return;
        }

        let isNewKey = currentTrackKey !== activeFetchKey;
        if (!isNewKey) {
            if (lyrics && lyrics.length > 0) return;
            if (loading) return;
            if (Date.now() - lastAttemptAt < 30000) return;
        }

        lastFetchedKey = currentTrackKey;
        activeFetchKey = currentTrackKey;
        searchTimeoutTimer.stop();
        cacheReadProcess.targetKey = "";
        if (isNewKey) {
            resetPositionGuards();
            root._providerOverride = "";
            lyricsProviders.candidates = [];
        }
        lyrics = [];
        hasLyrics = false;
        clearProviderInfo();
        root._providerStatus = [];
        loading = true;
        lastAttemptAt = Date.now();
        checkCacheAndFetch(currentTrackKey);
    }

    function checkCacheAndFetch(key) {
        let mem = getMemCache();
        if (mem && mem[key]) {
            let rec = normalizeCacheRecord(mem[key]);
            if (rec && rec.lines.length > 0) {
                applyLyrics(rec.lines, key, false, rec.provider, rec.tier);
                return;
            }
        }

        root.loading = true;
        cacheReadProcess.targetKey = key;
        let cacheFile = root.cacheFilePath(key);
        if (cacheReadProcess.path === cacheFile) cacheReadProcess.reload();
        else cacheReadProcess.path = cacheFile;
    }

    function cacheFilePath(key) {
        return Caching.getCacheDir("lyrics") + "/" + Qt.md5(key) + ".json";
    }

    function saveLyricsToDisk(key, record) {
        if (!key || !record || !record.lines || record.lines.length === 0) return;
        try {
            saveLyricsProcess.path = root.cacheFilePath(key);
            saveLyricsProcess.save(record);
        } catch (e) { console.warn("Lyrics: saving lyrics failed", e); }
    }

    function normalizeCacheRecord(parsed) {
        if (Array.isArray(parsed)) {
            return parsed.length > 0 ? { provider: "", tier: -1, lines: parsed } : null;
        }
        if (parsed && typeof parsed === "object" && Array.isArray(parsed.lines)) {
            let tier = Number(parsed.tier);
            return {
                provider: parsed.provider !== undefined && parsed.provider !== null ? String(parsed.provider) : "",
                tier: isFinite(tier) ? tier : -1,
                lines: parsed.lines
            };
        }
        return null;
    }

    function linesHaveTiming(list) {
        if (!list || list.length === 0) return true;
        for (let i = 0; i < list.length; i++) {
            let t = Number(list[i] && list[i].time);
            if (isFinite(t) && t >= 0) return true;
        }
        return false;
    }

    function clearProviderInfo() {
        root._providerName = "";
        root._providerTier = -1;
        root._hasSync = true;
        root._lastLoggedWinner = "";
    }

    function applyLyrics(parsedList, key, shouldSaveToDisk, provider, tier) {
        if (key !== root.activeFetchKey) return;
        searchTimeoutTimer.stop();
        root.lyrics = parsedList;
        root.hasLyrics = parsedList && parsedList.length > 0;
        root.loading = false;
        let prov = provider !== undefined && provider !== null ? String(provider) : "";
        let tr = (tier !== undefined && tier !== null && isFinite(Number(tier))) ? Number(tier) : -1;
        root._providerName = root.hasLyrics ? prov : "";
        root._providerTier = root.hasLyrics ? tr : -1;
        root._hasSync = root.hasLyrics ? linesHaveTiming(parsedList) : true;
        if (root.hasLyrics) {
            let manual = root._providerOverride !== "";
            let record = { provider: root._providerName, tier: root._providerTier, lines: parsedList };
            if (!manual) putMemCache(key, record);
            if (!manual && shouldSaveToDisk !== false) {
                saveLyricsToDisk(key, record);
            }
            let source = manual ? "manual" : "auto";
            let sig = key + "|" + record.provider + "|" + record.tier + "|" + source;
            if (sig !== root._lastLoggedWinner) {
                root._lastLoggedWinner = sig;
                let suffix = manual ? " source=manual" : "";
                console.log("[Lyrics] provider=" + record.provider + " tier=" + record.tier + " lines=" + parsedList.length + suffix);
            }
        }
    }

    function parsedLines(text) {
        try {
            let list = JSON.parse(text);
            return Array.isArray(list) ? list : [];
        } catch (e) {
            return [];
        }
    }

    function pickProviderCandidate(candidates) {
        if (!candidates || candidates.length === 0) return null;
        let priority = root.providerPriority;
        let best = null;
        let bestTier = 999;
        let bestRank = 999;
        for (let i = 0; i < candidates.length; i++) {
            let c = candidates[i];
            if (!c || !c.lines || c.lines.length === 0) continue;
            let tier = Number(c.tier);
            if (!isFinite(tier)) tier = 3;
            let rank = priority.indexOf(c.provider);
            if (rank < 0) rank = priority.length + i;
            if (best === null || tier < bestTier || (tier === bestTier && rank < bestRank)) {
                best = c;
                bestTier = tier;
                bestRank = rank;
            }
        }
        return best;
    }

    function findProviderCandidate(candidates, providerId) {
        let list = candidates || [];
        for (let i = 0; i < list.length; i++) {
            let c = list[i];
            if (c && String(c.provider || "") === providerId) return c;
        }
        return null;
    }

    function buildProviderStatus(candidates) {
        let list = candidates || [];
        let priority = root.providerPriority;
        let out = [];
        for (let i = 0; i < list.length; i++) {
            let c = list[i];
            if (!c) continue;
            out.push({
                provider: String(c.provider || ""),
                tier: Number(c.tier),
                status: String(c.status || "")
            });
        }
        out.sort(function(a, b) {
            let ra = priority.indexOf(a.provider);
            let rb = priority.indexOf(b.provider);
            if (ra < 0) ra = priority.length + 1000;
            if (rb < 0) rb = priority.length + 1000;
            return ra - rb;
        });
        return out;
    }

    function handleProvidersFinished() {
        let key = root.activeFetchKey;
        if (key === "" || key !== root.currentTrackKey) return;
        root._providerStatus = buildProviderStatus(lyricsProviders.candidates);
        let winner = null;
        if (root._providerOverride !== "") {
            let picked = findProviderCandidate(lyricsProviders.candidates, root._providerOverride);
            if (picked && picked.status === "ok" && picked.lines && picked.lines.length > 0) {
                winner = picked;
            } else {
                root._providerOverride = "";
            }
        }
        if (!winner) winner = pickProviderCandidate(lyricsProviders.candidates);
        if (winner) {
            applyLyrics(winner.lines, key, true, winner.provider, winner.tier);
            return;
        }
        searchTimeoutTimer.stop();
        root.loading = false;
        root.hasLyrics = false;
        root.lyrics = [];
        clearProviderInfo();
    }

    function useProvider(providerId) {
        let id = String(providerId || "");
        if (id === "") return;
        if (root.activeFetchKey === "" || root.activeFetchKey !== root.currentTrackKey) return;
        let cand = findProviderCandidate(lyricsProviders.candidates, id);
        if (!cand || cand.status !== "ok" || !cand.lines || cand.lines.length === 0) return;
        root._providerOverride = id;
        applyLyrics(cand.lines, root.activeFetchKey, false, cand.provider, cand.tier);
    }

    function useAutoProvider() {
        root._providerOverride = "";
        let key = root.activeFetchKey;
        if (key === "" || key !== root.currentTrackKey) return;
        let winner = pickProviderCandidate(lyricsProviders.candidates);
        if (winner) {
            applyLyrics(winner.lines, key, true, winner.provider, winner.tier);
            return;
        }
        let mem = getMemCache();
        let rec = mem && mem[key] ? normalizeCacheRecord(mem[key]) : null;
        if (rec && rec.lines.length > 0) {
            applyLyrics(rec.lines, key, false, rec.provider, rec.tier);
            return;
        }
        searchTimeoutTimer.stop();
        root.loading = false;
        root.hasLyrics = false;
        root.lyrics = [];
        clearProviderInfo();
    }

    function fetchLyrics(artist, title, requestKey) {
        if (requestKey !== root.currentTrackKey || requestKey !== root.activeFetchKey) return;
        loading = true;
        hasLyrics = false;
        lyrics = [];
        clearProviderInfo();
        root._providerStatus = [];

        let album = "";
        let length = 0;
        if (root.player && root.player.trackAlbum)
            album = String(root.player.trackAlbum || "");
        else if (root.player && root.player.metadata && root.player.metadata["xesam:album"])
            album = String(root.player.metadata["xesam:album"] || "");
        if (root.player && root.player.length)
            length = Number(root.player.length) || 0;

        lyricsProviders.start({
            title: title || "",
            artist: artist || "",
            album: album,
            durationSec: length,
            rawTitle: root.trackTitle,
            rawArtist: root.trackArtist
        });
        searchTimeoutTimer.restart();
    }

    function loadLocalLyricsFile(filePath) {
        if (!filePath || filePath.trim() === "" || !root.isMediaActive) return;
        let cleanPath = filePath.toString();
        if (cleanPath.startsWith("file://")) {
            cleanPath = cleanPath.substring(7);
        }
        try {
            cleanPath = decodeURIComponent(cleanPath);
        } catch (e) { console.warn("Lyrics: decoding the lyrics path failed", e); }

        stopFileRead();
        fileProcess.pendingKey = root.currentTrackKey;
        fileProcess.command = ["serpantinum-core", "lyrics", "file", cleanPath];
        fileProcess.running = true;
    }

    function loadLocalLyrics(key, text) {
        if (key === "" || key !== root.currentTrackKey) return;
        let parsed = parsedLines(text);
        if (parsed.length > 0) {
            root.activeFetchKey = key;
            root.lastFetchedKey = key;
            applyLyrics(parsed, key, true);
        }
    }

    JsonStateFile {
        id: cacheReadProcess
        printErrors: false
        property string targetKey: ""
        onLoaded: function(json) { handleRead(JSON.parse(json)); }
        onLoadFailed: handleRead(null)

        function handleRead(parsed) {
            let key = cacheReadProcess.targetKey;
            if (key === "" || key !== root.currentTrackKey || key !== root.activeFetchKey) return;

            let rec = root.normalizeCacheRecord(parsed);
            if (rec && rec.lines.length > 0) {
                root.putMemCache(key, rec);
                root.applyLyrics(rec.lines, key, false, rec.provider, rec.tier);
                return;
            }

            root.fetchLyrics(root.trackArtist, root.trackTitle, key);
        }
    }

    JsonStateFile {
        id: saveLyricsProcess
        printErrors: false
        preload: false
    }

    LyricsProviders {
        id: lyricsProviders
        onFinished: root.handleProvidersFinished()
    }

    Process {
        id: fileProcess
        property string pendingKey: ""
        property string startedKey: ""
        onStarted: startedKey = pendingKey
        stdout: StdioCollector {
            onStreamFinished: root.loadLocalLyrics(fileProcess.startedKey, text)
        }
    }
}
