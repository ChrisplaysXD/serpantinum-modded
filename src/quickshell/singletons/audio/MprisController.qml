pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Mpris
import "../../"
import "../../media/playerPriority.js" as PlayerPriority

Singleton {
    id: root

    function isIgnoredPlayer(p) {
        if (!p) return true;
        let bus = p.dbusName || "";
        return bus === "org.mpris.MediaPlayer2.playerctld" || bus.startsWith("org.mpris.MediaPlayer2.playerctld.");
    }

    readonly property var _playerWatch: {
        let players = Mpris.players.values;
        let states = [];
        for (let i = 0; i < players.length; i++) {
            if (isIgnoredPlayer(players[i])) continue;
            states.push(players[i].isPlaying);
            states.push(players[i].canControl);
            states.push(players[i].dbusName);
        }
        return states;
    }

    readonly property var _themeSourceWatch: {
        let players = Mpris.players.values;
        let states = [];
        for (let i = 0; i < players.length; i++) {
            states.push(players[i].trackTitle);
            states.push(players[i].trackArtUrl);
            states.push(players[i].identity);
            states.push(players[i].desktopEntry);
            states.push(players[i].playbackState);
        }
        return states;
    }

    property string lastPlayingBus: ""

    readonly property MprisPlayer activePlayer: {
        let _ = _playerWatch;
        try {
            let players = Mpris.players.values.filter(p => !isIgnoredPlayer(p)).sort((a, b) => (a.dbusName || "").localeCompare(b.dbusName || ""));
            let playing = players.find(p => p.isPlaying);
            if (playing) return playing;
            let last = root.lastPlayingBus !== "" ? players.find(p => p.dbusName === root.lastPlayingBus) : null;
            if (last) return last;
            let loaded = players.find(p => p.playbackState !== MprisPlaybackState.Stopped && p.trackTitle !== "");
            if (loaded) return loaded;
            let controllable = players.find(p => p.canControl);
            if (controllable) return controllable;
            return players.length > 0 ? players[0] : null;
        } catch (e) {
            return null;
        }
    }

    readonly property var themeSourcePlayer: {
        let _ = _playerWatch;
        let __ = _themeSourceWatch;
        try {
            let players = Mpris.players.values.filter(p => p);
            let candidates = [];
            for (let i = 0; i < players.length; i++) {
                let p = players[i];
                candidates.push({
                    desktopEntry: p.desktopEntry || "",
                    identity: p.identity || "",
                    dbusName: p.dbusName || "",
                    isPlaying: !!p.isPlaying,
                    hasTrack: (p.trackTitle || "") !== "",
                    hasArt: (p.trackArtUrl || "") !== "",
                    player: p
                });
            }
            let winner = PlayerPriority.selectThemeSource(candidates);
            return winner ? winner.player : null;
        } catch (e) {
            console.warn("[Mpris] theme source selection failed:", e);
            return null;
        }
    }

    readonly property var players: {
        let _ = _playerWatch;
        if (!Mpris.players || !Mpris.players.values) return [];
        let list = [];
        let vals = Mpris.players.values;
        for (let i = 0; i < vals.length; i++) {
            if (!isIgnoredPlayer(vals[i])) list.push(vals[i]);
        }
        return list;
    }

    property var manualPlayer: null

    readonly property var targetPlayer: {
        let list = root.players;
        if (root.manualPlayer) {
            for (let i = 0; i < list.length; i++) {
                if (list[i] === root.manualPlayer) return root.manualPlayer;
            }
        }
        return root.activePlayer || (list.length > 0 ? list[0] : null);
    }

    readonly property var playerOptions: {
        let list = root.players;
        let names = [];
        let counts = {};
        for (let i = 0; i < list.length; i++) {
            let base = list[i].identity || list[i].desktopEntry || ("Player " + (i + 1));
            counts[base] = (counts[base] || 0) + 1;
        }
        for (let i = 0; i < list.length; i++) {
            let p = list[i];
            let base = p.identity || p.desktopEntry || ("Player " + (i + 1));
            if (counts[base] > 1 && p.trackTitle) {
                names.push(base + " (" + p.trackTitle + ")");
            } else {
                names.push(base);
            }
        }
        return names;
    }

    readonly property int currentPlayerIndex: {
        if (!root.targetPlayer) return 0;
        let list = root.players;
        for (let i = 0; i < list.length; i++) {
            if (list[i] === root.targetPlayer) return i;
        }
        return 0;
    }

    function selectPlayerByIndex(idx) {
        let list = root.players;
        if (idx >= 0 && idx < list.length) {
            root.manualPlayer = list[idx];
        }
    }

    function formatTime(seconds) {
        let sec = Math.max(0, Math.floor(Number(seconds) || 0));
        let m = Math.floor(sec / 60);
        let s = sec % 60;
        return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
    }

    readonly property string activePlayerId: activePlayer ? (activePlayer.dbusName || activePlayer.identity || "") : ""
    readonly property bool hasActivePlayer: activePlayer !== null
    readonly property bool isPlaying: {
        try {
            return activePlayer ? activePlayer.isPlaying === true : false;
        } catch (e) {
            return false;
        }
    }
    readonly property string trackTitle: {
        try {
            return activePlayer ? String(activePlayer.trackTitle || "") : "";
        } catch (e) {
            return "";
        }
    }
    readonly property string trackArtist: {
        try {
            return activePlayer ? String(activePlayer.trackArtist || "") : "";
        } catch (e) {
            return "";
        }
    }
    readonly property string currentArtUrl: {
        if (!activePlayer) return "";
        if (activePlayer.trackArtUrl && activePlayer.trackArtUrl !== "") return activePlayer.trackArtUrl;
        if (activePlayer.metadata) {
            let m = activePlayer.metadata;
            if (m["mpris:artUrl"]) return m["mpris:artUrl"];
            if (m["artUrl"]) return m["artUrl"];
            if (m["xesam:url"] && typeof m["xesam:url"] === "string" && (m["xesam:url"].startsWith("http") || m["xesam:url"].startsWith("file://"))) {
                if (m["xesam:url"].match(/\.(jpg|jpeg|png|webp)$/i)) return m["xesam:url"];
            }
        }
        return "";
    }

    readonly property bool isMusicService: {
        if (!activePlayer) return false;

        let bus = (activePlayer.dbusName || "").toLowerCase();
        let ident = (activePlayer.identity || "").toLowerCase();
        let art = (root.currentArtUrl || "").toLowerCase();
        let trackUrl = "";
        if (activePlayer.metadata && activePlayer.metadata["xesam:url"]) {
            trackUrl = String(activePlayer.metadata["xesam:url"]).toLowerCase();
        }

        let isYouTubeVideo = (trackUrl.indexOf("youtube.com/watch") !== -1 || trackUrl.indexOf("youtu.be/") !== -1 || art.indexOf("ytimg.com") !== -1)
            && trackUrl.indexOf("music.youtube.com") === -1;
        let isTwitch = trackUrl.indexOf("twitch.tv") !== -1 || art.indexOf("jtvnw.net") !== -1 || art.indexOf("ttvnw.net") !== -1;
        let isKick = trackUrl.indexOf("kick.com") !== -1;

        if (isYouTubeVideo || isTwitch || isKick) {
            return false;
        }

        let musicAppTokens = [
            "spotify", "amberol", "rhythmbox", "clementine", "strawberry",
            "audacious", "deadbeef", "elisa", "lollypop", "cider",
            "apple-music", "applemusic", "tidal", "deezer", "youtube-music",
            "youtube music", "cmus", "mpd", "feishin", "supersonic",
            "quodlibet", "gmusicbrowser", "tauon", "cantata", "pragha",
            "sayonara", "musique", "mopidy", "plexamp", "substreamer"
        ];
        for (let i = 0; i < musicAppTokens.length; i++) {
            if (bus.indexOf(musicAppTokens[i]) !== -1 || ident.indexOf(musicAppTokens[i]) !== -1) {
                return true;
            }
        }

        let musicDomains = [
            "open.spotify.com", "music.youtube.com", "soundcloud.com",
            "listen.tidal.com", "deezer.com", "bandcamp.com", "music.apple.com",
            "music.amazon.com", "pandora.com", "qobuz.com"
        ];
        for (let j = 0; j < musicDomains.length; j++) {
            if (trackUrl.indexOf(musicDomains[j]) !== -1 || art.indexOf(musicDomains[j]) !== -1) {
                return true;
            }
        }
        if (art.indexOf("scdn.co") !== -1 || art.indexOf("sndcdn.com") !== -1 || art.indexOf("mzstatic.com") !== -1) {
            return true;
        }

        if (trackUrl.startsWith("file://") || (trackUrl === "" && art.startsWith("file://"))) {
            let audioExts = [".mp3", ".flac", ".ogg", ".opus", ".m4a", ".wav", ".aac", ".alac", ".wma", ".aiff"];
            for (let k = 0; k < audioExts.length; k++) {
                if (trackUrl.endsWith(audioExts[k])) return true;
            }
            let videoExts = [".mp4", ".mkv", ".webm", ".avi", ".mov", ".flv"];
            for (let v = 0; v < videoExts.length; v++) {
                if (trackUrl.endsWith(videoExts[v])) return false;
            }
        }

        if (bus.indexOf("firefox") !== -1 || bus.indexOf("chrome") !== -1 || bus.indexOf("chromium") !== -1 || bus.indexOf("brave") !== -1 || bus.indexOf("edge") !== -1 || bus.indexOf("opera") !== -1 || bus.indexOf("vivaldi") !== -1) {
            return false;
        }

        return Boolean(root.trackTitle && root.trackArtist);
    }

    property real livePosition: activePlayer ? activePlayer.position : 0

    property string artUrl: ""
    property int artWidth: 0
    property string artTrack: ""
    property string artRawUrl: ""
    property string grad: ""
    property string textColor: "#cdd6f4"
    property string _fetchedDeviceIcon: "󰓃"
    property string _fetchedDeviceName: "Speaker"
    readonly property string deviceIcon: {
        let sink = Audio.effectiveSink;
        if (!sink) return root._fetchedDeviceIcon;
        let name = String(sink.name || "");
        if (name.indexOf("bluez") !== -1) return "󰂯";
        return "󰓃";
    }
    readonly property string deviceName: {
        let sink = Audio.effectiveSink;
        if (!sink) return root._fetchedDeviceName;
        let name = String(sink.name || "");
        let desc = String(sink.description || sink.nickname || "");
        if (name.indexOf("bluez") !== -1) return desc || "Bluetooth Audio";
        if (name.indexOf("usb") !== -1) return "USB Audio";
        if (name.indexOf("pci") !== -1) return "Speaker";
        return desc || "Speaker";
    }
    property bool fetchPending: false
    property string fetchArtUrl: ""
    property double lastCompletedFetchAt: 0

    property string themeArtUrl: ""
    property int themeArtWidth: 0
    property bool themeSourceIsBrowser: false
    readonly property bool isThemeSourceUsable: themeArtUrl !== "" && PlayerPriority.isUsableArt(themeArtWidth, themeSourceIsBrowser)
    property string themeSourceName: ""
    property int themeSourceTier: -1
    property bool themeFetchPending: false
    property string themeFetchArtUrl: ""
    property string _themeLogState: ""

    readonly property string themeSourcePlayerId: themeSourcePlayer ? (themeSourcePlayer.dbusName || themeSourcePlayer.identity || "") : ""
    readonly property string themeSourceTitle: themeSourcePlayer ? String(themeSourcePlayer.trackTitle || "") : ""
    readonly property string themeSourceArtist: themeSourcePlayer ? String(themeSourcePlayer.trackArtist || "") : ""
    readonly property string themeSourceArtUrl: {
        let p = themeSourcePlayer;
        if (!p) return "";
        if (p.trackArtUrl && p.trackArtUrl !== "") return p.trackArtUrl;
        if (p.metadata) {
            let m = p.metadata;
            if (m["mpris:artUrl"]) return m["mpris:artUrl"];
            if (m["artUrl"]) return m["artUrl"];
            if (m["xesam:url"] && typeof m["xesam:url"] === "string" && (m["xesam:url"].startsWith("http") || m["xesam:url"].startsWith("file://"))) {
                if (m["xesam:url"].match(/\.(jpg|jpeg|png|webp)$/i)) return m["xesam:url"];
            }
        }
        return "";
    }

    onThemeSourcePlayerChanged: {
        root.updateThemeSourceMeta();
        root.queueThemeFetch();
    }

    onActivePlayerChanged: {
        if (root.activePlayer && root.activePlayer.isPlaying) {
            root.lastPlayingBus = root.activePlayer.dbusName || "";
        }
        if (root.activePlayer) {
            root.livePosition = root.activePlayer.position;
        }
        root.queueFetch();
    }

    Timer {
        interval: 1000
        repeat: true
        running: root.hasActivePlayer && root.isPlaying
        onTriggered: {
            if (root.activePlayer) {
                root.activePlayer.positionChanged();
                root.livePosition = root.activePlayer.position;
            }
        }
    }

    Timer {
        id: fetchDebounceTimer
        interval: 60
        repeat: false
        onTriggered: root.fetchArt()
    }

    function queueFetch() {
        fetchDebounceTimer.restart();
    }

    Connections {
        target: root.activePlayer
        function onPositionChanged() {
            if (root.activePlayer) root.livePosition = root.activePlayer.position;
        }
        function onPostTrackChanged() {
            if (root.activePlayer) root.livePosition = root.activePlayer.position;
            root.queueFetch();
        }
        function onTrackArtUrlChanged() {
            root.queueFetch();
        }
        function onTrackTitleChanged() {
            root.queueFetch();
        }
        function onMetadataChanged() {
            root.queueFetch();
        }
        function onPlaybackStateChanged() {
            let curTrack = root.activePlayerId + "\n" + root.trackTitle + "\n" + root.trackArtist;
            if (curTrack !== root.artTrack || root.currentArtUrl !== root.artRawUrl || root.artUrl === "") {
                root.queueFetch();
            }
        }
    }

    Process {
        id: artFetchProc
        command: [
            "bash",
            Caching.qsDir + "/media/art_fetch.sh",
            root.activePlayerId,
            root.fetchArtUrl.startsWith("data:") ? "data:stdin" : root.fetchArtUrl,
            root.trackTitle,
            root.trackArtist
        ]
        onStarted: {
            if (stdinEnabled && root.fetchArtUrl.startsWith("data:")) write(root.fetchArtUrl + "\n");
        }
        onExited: {
            if (root.fetchPending) {
                root.fetchPending = false;
                root.startArtFetch();
            }
        }
        stdout: StdioCollector {
            onStreamFinished: {
                let txt = this.text.trim();
                if (txt !== "") {
                    try {
                        let d = JSON.parse(txt);
                        root.lastCompletedFetchAt = Date.now();
                        root._fetchedDeviceIcon = d.deviceIcon || "󰓃";
                        root._fetchedDeviceName = d.deviceName || "Speaker";

                        if (d.playerId !== root.activePlayerId || d.title !== root.trackTitle || d.artist !== root.trackArtist) {
                            return;
                        }

                        let track = d.playerId + "\n" + d.title + "\n" + d.artist;
                        let sameTrack = !!(d.title || d.artist) && track === root.artTrack;

                        if (d.isPlaceholder === false && d.artUrl) {
                            if (sameTrack && d.artUrl !== root.artUrl && d.artWidth < root.artWidth) return;
                            let carriedOver = track !== root.artTrack && d.rawUrl === root.artRawUrl;
                            root.artTrack = track;
                            root.artRawUrl = d.rawUrl;
                            root.artWidth = carriedOver ? 0 : d.artWidth;
                            root.artUrl = d.artUrl;
                            root.grad = d.grad || "";
                            root.textColor = d.textColor || "#cdd6f4";
                        } else {
                            if (sameTrack && root.artUrl && root.artWidth > 0) return;
                            root.artTrack = "";
                            root.artRawUrl = "";
                            root.artWidth = 0;
                            root.artUrl = "";
                            root.grad = d.grad || "";
                            root.textColor = d.textColor || "#cdd6f4";
                        }
                    } catch (e) { console.warn("MprisController: parsing art data failed", e); }
                }
            }
        }
    }

    function fetchArt() {
        if (!root.hasActivePlayer) {
            root.artTrack = "";
            root.artRawUrl = "";
            root.artWidth = 0;
            root.artUrl = "";
            root.grad = "";
            root.textColor = "#cdd6f4";
            root.lastCompletedFetchAt = 0;
            return;
        }
        let curTrack = root.activePlayerId + "\n" + root.trackTitle + "\n" + root.trackArtist;
        let curRaw = root.currentArtUrl;
        if (curTrack === root.artTrack && curRaw === root.artRawUrl && root.artUrl !== "" && root.artWidth >= 400 && (Date.now() - root.lastCompletedFetchAt) < 5000) {
            return;
        }
        if (artFetchProc.running) {
            root.fetchPending = true;
            return;
        }
        root.fetchPending = false;
        root.startArtFetch();
    }

    function startArtFetch() {
        root.fetchArtUrl = root.currentArtUrl;
        artFetchProc.stdinEnabled = root.fetchArtUrl.startsWith("data:");
        artFetchProc.running = true;
    }

    function forceArtRefresh() {
        root.lastCompletedFetchAt = 0;
        root.fetchArt();
    }

    Timer {
        id: themeFetchDebounceTimer
        interval: 60
        repeat: false
        onTriggered: root.fetchThemeArt()
    }

    Connections {
        target: root.themeSourcePlayer
        function onPostTrackChanged() {
            root.queueThemeFetch();
        }
        function onTrackArtUrlChanged() {
            root.queueThemeFetch();
        }
        function onTrackTitleChanged() {
            root.queueThemeFetch();
        }
        function onMetadataChanged() {
            root.queueThemeFetch();
        }
        function onPlaybackStateChanged() {
            root.queueThemeFetch();
        }
    }

    Process {
        id: themeArtFetchProc
        command: [
            "bash",
            Caching.qsDir + "/media/art_fetch.sh",
            root.themeSourcePlayerId,
            root.themeFetchArtUrl.startsWith("data:") ? "data:stdin" : root.themeFetchArtUrl,
            root.themeSourceTitle,
            root.themeSourceArtist
        ]
        onStarted: {
            if (stdinEnabled && root.themeFetchArtUrl.startsWith("data:")) write(root.themeFetchArtUrl + "\n");
        }
        onExited: {
            if (root.themeFetchPending) {
                root.themeFetchPending = false;
                root.startThemeArtFetch();
            }
        }
        stdout: StdioCollector {
            onStreamFinished: {
                let txt = this.text.trim();
                if (txt === "") return;
                try {
                    let d = JSON.parse(txt);
                    if (d.playerId !== root.themeSourcePlayerId || d.title !== root.themeSourceTitle || d.artist !== root.themeSourceArtist) {
                        return;
                    }
                    root.updateThemeSourceMeta();
                    if (d.isPlaceholder === false && d.artUrl) {
                        root.themeArtUrl = d.artUrl;
                        root.themeArtWidth = d.artWidth || 0;
                    } else {
                        root.themeArtUrl = "";
                        root.themeArtWidth = 0;
                    }
                    root.logThemeSource();
                } catch(e) {}
            }
        }
    }

    function queueThemeFetch() {
        themeFetchDebounceTimer.restart();
    }

    function fetchThemeArt() {
        if (!root.themeSourcePlayer) {
            root.themeArtUrl = "";
            root.themeArtWidth = 0;
            root.themeSourceIsBrowser = false;
            root.themeSourceName = "";
            root.themeSourceTier = -1;
            root.logThemeSource();
            return;
        }
        if (themeArtFetchProc.running) {
            root.themeFetchPending = true;
            return;
        }
        root.themeFetchPending = false;
        root.startThemeArtFetch();
    }

    function startThemeArtFetch() {
        root.themeFetchArtUrl = root.themeSourceArtUrl;
        themeArtFetchProc.stdinEnabled = root.themeFetchArtUrl.startsWith("data:");
        themeArtFetchProc.running = true;
    }

    function updateThemeSourceMeta() {
        let p = root.themeSourcePlayer;
        if (!p) {
            root.themeSourceName = "";
            root.themeSourceTier = -1;
            root.themeSourceIsBrowser = false;
            return;
        }
        let info = PlayerPriority.classify(p.desktopEntry || "", p.identity || "", p.dbusName || "");
        root.themeSourceName = p.identity || p.desktopEntry || "";
        root.themeSourceTier = info.tier;
        root.themeSourceIsBrowser = info.isBrowser;
    }

    function logThemeSource() {
        let tierName = root.themeSourceTier === PlayerPriority.TIER_MUSIC ? "music"
            : root.themeSourceTier === PlayerPriority.TIER_BROWSER ? "browser"
            : root.themeSourceTier === PlayerPriority.TIER_OTHER ? "other" : "none";
        let state = root.themeSourceName + "|" + root.themeSourceTier + "|" + root.themeArtWidth + "|" + root.isThemeSourceUsable;
        if (state === root._themeLogState) return;
        root._themeLogState = state;
        console.log("[Mpris] theme source: " + (root.themeSourceName || "none") + " (" + tierName + ") art " + root.themeArtWidth + "px usable=" + root.isThemeSourceUsable);
    }
}
