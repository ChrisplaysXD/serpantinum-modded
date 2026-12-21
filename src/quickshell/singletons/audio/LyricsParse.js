var TIER_CHARACTER = 0;
var TIER_WORD = 1;
var TIER_LINE = 2;
var TIER_PLAIN = 3;

function codePointToString(cp) {
    if (!isFinite(cp) || cp < 0) return "";
    if (cp <= 0xFFFF) return String.fromCharCode(cp);
    cp -= 0x10000;
    return String.fromCharCode(0xD800 + (cp >> 10), 0xDC00 + (cp & 0x3FF));
}

function decodeEntities(text) {
    if (text === null || text === undefined) return "";
    var s = String(text);
    s = s.replace(/&#x([0-9a-fA-F]+);/g, function(match, hex) {
        return codePointToString(parseInt(hex, 16));
    });
    s = s.replace(/&#(\d+);/g, function(match, dec) {
        return codePointToString(parseInt(dec, 10));
    });
    var map = { amp: "&", lt: "<", gt: ">", quot: "\"", apos: "'", nbsp: " " };
    s = s.replace(/&([a-zA-Z][a-zA-Z0-9]*);/g, function(match, name) {
        if (Object.prototype.hasOwnProperty.call(map, name)) return map[name];
        return match;
    });
    return s;
}

function parseTimestamp(value) {
    if (value === null || value === undefined) return NaN;
    var s = String(value).trim();
    if (s === "") return NaN;
    s = s.replace(/(?:ms|f|s)$/i, "");
    if (s === "") return NaN;
    var parts = s.split(":");
    if (parts.length > 3) return NaN;
    var total = 0;
    for (var i = 0; i < parts.length; i++) {
        var p = parts[i].trim();
        if (p === "") return NaN;
        if (!/^\d+(?:\.\d+)?$/.test(p)) return NaN;
        total = total * 60 + parseFloat(p);
    }
    return total;
}

function cleanXmlText(text) {
    if (text === null || text === undefined) return "";
    var s = String(text);
    s = s.replace(/<[^>]*>/g, "");
    s = decodeEntities(s);
    s = s.replace(/\s+/g, " ").trim();
    return s;
}

function getAttr(attrs, name) {
    if (!attrs) return null;
    var re = new RegExp("\\b" + name + "\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)')", "i");
    var m = attrs.match(re);
    if (!m) return null;
    return m[1] !== undefined ? m[1] : m[2];
}

function parseLyricsFileYaml(text) {
    if (typeof text !== "string" || text.trim() === "") return [];
    var rawLines = text.split(/\r?\n/);
    var start = -1;
    var baseIndent = 0;
    for (var i = 0; i < rawLines.length; i++) {
        var m = rawLines[i].match(/^(\s*)lines:\s*$/);
        if (m) {
            start = i;
            baseIndent = m[1].length;
            break;
        }
    }
    if (start < 0) return [];

    var lineItemIndent = -1;
    var wordItemIndent = -1;
    var currentLine = null;
    var currentWord = null;
    var result = [];

    function indentOf(s) {
        var m = s.match(/^\s*/);
        return m ? m[0].length : 0;
    }

    function parseScalar(raw) {
        var s = raw;
        s = s.replace(/\s+$/, "");
        if (s.length >= 2 && s.charAt(0) === "'" && s.charAt(s.length - 1) === "'") {
            return s.substring(1, s.length - 1).replace(/''/g, "'");
        }
        if (s.length >= 2 && s.charAt(0) === '"' && s.charAt(s.length - 1) === '"') {
            return s.substring(1, s.length - 1)
                .replace(/\\"/g, '"')
                .replace(/\\\\/g, "\\")
                .replace(/\\n/g, "\n")
                .replace(/\\t/g, "\t");
        }
        return s;
    }

    function parseNumber(raw) {
        var s = parseScalar(raw);
        if (s === "") return null;
        var n = Number(s);
        return isFinite(n) ? n : null;
    }

    function applyKeyValue(s, lineObj, wordObj) {
        var m = s.match(/^([A-Za-z_][A-Za-z0-9_]*):\s?(.*)$/);
        if (!m) return;
        var key = m[1];
        var val = m[2];
        var target = wordObj || lineObj;
        if (!target) return;
        if (key === "text") target.text = parseScalar(val);
        else if (key === "start_ms") target.start_ms = parseNumber(val);
        else if (key === "end_ms") target.end_ms = parseNumber(val);
    }

    function flushLine() {
        if (!currentLine) return;
        var textVal = currentLine.text;
        if (textVal === null || textVal === undefined) textVal = "";
        textVal = String(textVal);
        if (textVal.trim() === "") {
            currentLine = null;
            currentWord = null;
            return;
        }
        var startMs = currentLine.start_ms;
        var time = (startMs === null || startMs === undefined || isNaN(startMs)) ? -1 : startMs / 1000;
        var endMs = currentLine.end_ms;
        var lineEnd = (endMs === null || endMs === undefined || isNaN(endMs)) ? null : endMs / 1000;

        var rawWords = currentLine.words || [];
        var words = [];
        var prevTime = time;
        for (var k = 0; k < rawWords.length; k++) {
            var w = rawWords[k];
            var wtext = w.text;
            if (wtext === null || wtext === undefined) wtext = "";
            wtext = String(wtext);
            if (wtext === "") continue;
            var wstart = w.start_ms;
            var wt;
            if (wstart === null || wstart === undefined || isNaN(wstart)) {
                wt = prevTime;
            } else {
                wt = wstart / 1000;
            }
            prevTime = wt;
            var wend = w.end_ms;
            var we = (wend === null || wend === undefined || isNaN(wend)) ? null : wend / 1000;
            words.push({ time: wt, endTime: we, text: wtext });
        }

        words.sort(function(a, b) { return a.time - b.time; });

        for (var k = 0; k < words.length; k++) {
            var w = words[k];
            if (w.endTime === null) {
                if (k + 1 < words.length) w.endTime = words[k + 1].time;
                else if (lineEnd !== null) w.endTime = lineEnd;
                else w.endTime = w.time;
            }
        }

        result.push({ time: time, text: textVal, words: words });
        currentLine = null;
        currentWord = null;
    }

    for (var i = start + 1; i < rawLines.length; i++) {
        var raw = rawLines[i];
        if (raw.trim() === "") continue;
        var indent = indentOf(raw);
        var trimmed = raw.trim();

        if (indent <= baseIndent && !/^- /.test(trimmed)) break;

        if (/^- /.test(trimmed)) {
            if (lineItemIndent < 0) lineItemIndent = indent;
            if (indent === lineItemIndent) {
                flushLine();
                currentLine = { text: "", start_ms: null, end_ms: null, words: [] };
                currentWord = null;
                applyKeyValue(trimmed.substring(2), currentLine, null);
            } else {
                if (!currentLine) continue;
                if (wordItemIndent < 0) wordItemIndent = indent;
                currentWord = { text: "", start_ms: null, end_ms: null };
                currentLine.words.push(currentWord);
                applyKeyValue(trimmed.substring(2), null, currentWord);
            }
        } else {
            if (currentWord && indent > wordItemIndent) {
                applyKeyValue(trimmed, null, currentWord);
            } else if (currentLine) {
                if (/^words:\s*$/.test(trimmed)) {
                    currentWord = null;
                } else {
                    applyKeyValue(trimmed, currentLine, null);
                }
            }
        }
    }
    flushLine();

    result.sort(function(a, b) { return a.time - b.time; });
    return result;
}

function parseTtml(text) {
    if (typeof text !== "string" || text.trim() === "") return [];
    var result = [];
    var pRegex = /<p\b([^>]*?)(?:\/>|>([\s\S]*?)<\/p>)/gi;
    var pm;
    while ((pm = pRegex.exec(text)) !== null) {
        var attrs = pm[1] || "";
        var content = pm[2];
        if (content === undefined) content = "";
        var paraBegin = getAttr(attrs, "begin");
        var paraEnd = getAttr(attrs, "end");
        var paraBeginSec = parseTimestamp(paraBegin);
        var paraEndSec = parseTimestamp(paraEnd);

        var spanRegex = /<span\b([^>]*?)>([\s\S]*?)<\/span>/gi;
        var spans = [];
        var lastIndex = 0;
        var sm;
        while ((sm = spanRegex.exec(content)) !== null) {
            var gap = content.substring(lastIndex, sm.index);
            spans.push({ attrs: sm[1] || "", raw: sm[2], gap: gap });
            lastIndex = spanRegex.lastIndex;
        }

        if (spans.length === 0) {
            var plain = cleanXmlText(content);
            if (plain === "") continue;
            var lineTime = isFinite(paraBeginSec) ? paraBeginSec : -1;
            result.push({ time: lineTime, text: plain, words: [] });
            continue;
        }

        var words = [];
        var paraText = "";
        for (var i = 0; i < spans.length; i++) {
            var sp = spans[i];
            var stext = cleanXmlText(sp.raw);
            if (stext === "") continue;
            if (paraText !== "" && /\s/.test(sp.gap)) paraText += " ";
            paraText += stext;

            var sb = getAttr(sp.attrs, "begin");
            var se = getAttr(sp.attrs, "end");
            var wtime = sb !== null ? parseTimestamp(sb) : paraBeginSec;
            if (!isFinite(wtime)) wtime = isFinite(paraBeginSec) ? paraBeginSec : 0;
            var wend = se !== null ? parseTimestamp(se) : NaN;
            words.push({ time: wtime, endTime: isFinite(wend) ? wend : null, text: stext });
        }

        if (words.length === 0) continue;

        for (var i = 0; i < words.length; i++) {
            if (words[i].endTime === null) {
                if (i + 1 < words.length) words[i].endTime = words[i + 1].time;
                else if (isFinite(paraEndSec)) words[i].endTime = paraEndSec;
                else words[i].endTime = words[i].time;
            }
        }

        words.sort(function(a, b) { return a.time - b.time; });

        var lineTime = isFinite(paraBeginSec) ? paraBeginSec : words[0].time;
        result.push({ time: lineTime, text: paraText, words: words });
    }
    result.sort(function(a, b) { return a.time - b.time; });
    return result;
}

function parseLyricsPlusJson(payload) {
    var data = payload;
    if (typeof payload === "string") {
        try {
            data = JSON.parse(payload);
        } catch (e) {
            return [];
        }
    }
    if (!data || typeof data !== "object") return [];
    var arr = Array.isArray(data) ? data : data.lyrics;
    if (!Array.isArray(arr)) return [];
    var result = [];
    for (var i = 0; i < arr.length; i++) {
        var entry = arr[i];
        if (!entry || typeof entry !== "object") continue;
        var text = entry.text === null || entry.text === undefined ? "" : String(entry.text);
        if (text.trim() === "") continue;
        var time;
        if (entry.time === null || entry.time === undefined || entry.time === "") {
            time = -1;
        } else {
            var n = Number(entry.time);
            time = isFinite(n) ? n / 1000 : -1;
        }
        var tokens = entry.syllabus || entry.syllables || entry.words;
        var words = [];
        if (Array.isArray(tokens)) {
            for (var j = 0; j < tokens.length; j++) {
                var t = tokens[j];
                if (!t || typeof t !== "object") continue;
                var ttext = t.text === null || t.text === undefined ? "" : String(t.text);
                if (ttext === "") continue;
                var tt;
                if (t.time === null || t.time === undefined || t.time === "") {
                    tt = 0;
                } else {
                    var tn = Number(t.time);
                    tt = isFinite(tn) ? tn : 0;
                }
                var dur;
                if (t.duration === null || t.duration === undefined || t.duration === "") {
                    dur = 0;
                } else {
                    var dn = Number(t.duration);
                    dur = isFinite(dn) ? dn : 0;
                }
                words.push({ time: tt / 1000, endTime: (tt + dur) / 1000, text: ttext });
            }
        }
        result.push({ time: time, text: text, words: words });
    }
    result.sort(function(a, b) { return a.time - b.time; });
    return result;
}

function parseOpenLyricsXml(text) {
    if (typeof text !== "string" || text.trim() === "") return [];
    var cleaned = text
        .replace(/<chords\b[^>]*>[\s\S]*?<\/chords>/gi, "")
        .replace(/<translation\b[^>]*>[\s\S]*?<\/translation>/gi, "");
    var result = [];
    var lineRegex = /<line\b[^>]*>([\s\S]*?)<\/line>/gi;
    var m;
    while ((m = lineRegex.exec(cleaned)) !== null) {
        var inner = m[1];
        var textMatch = inner.match(/<text\b[^>]*>([\s\S]*?)<\/text>/i);
        var content = textMatch ? textMatch[1] : inner;
        content = cleanXmlText(content);
        if (content === "") continue;
        result.push({ time: -1, text: content, words: [] });
    }
    return result;
}

function parseYrc(text) {
    if (typeof text !== "string" || text.trim() === "") return [];
    var rawLines = text.split(/\r?\n/);
    var result = [];
    for (var i = 0; i < rawLines.length; i++) {
        var line = rawLines[i].trim();
        if (line === "") continue;
        var header = line.match(/^\[(\d+),(\d+)\](.*)$/);
        if (!header) continue;
        var lineTime = parseFloat(header[1]) / 1000.0;
        var content = header[3];
        var words = [];
        var wordRegex = /\((\d+),(\d+)(?:,\d+)?\)([^\(\[\n\r]*)/g;
        var match;
        while ((match = wordRegex.exec(content)) !== null) {
            var wStart = parseFloat(match[1]) / 1000.0;
            var dur = parseFloat(match[2]) / 1000.0;
            var wText = match[3];
            if (wText !== "") {
                words.push({ time: wStart, endTime: wStart + dur, text: wText });
            }
        }
        if (words.length === 0) {
            var altRegex = /<(\d+),(\d+)>([^<]*)/g;
            while ((match = altRegex.exec(content)) !== null) {
                var aStart = parseFloat(match[1]) / 1000.0;
                var aDur = parseFloat(match[2]) / 1000.0;
                var aText = match[3];
                if (aText !== "") {
                    words.push({ time: aStart, endTime: aStart + aDur, text: aText });
                }
            }
        }
        words.sort(function(a, b) { return a.time - b.time; });
        var cleanLine = content.replace(/\(\d+,\d+(?:,\d+)?\)/g, "").replace(/<\d+,\d+>/g, "").trim();
        var lineText = words.length > 0
            ? words.map(function(w) { return w.text; }).join("")
            : cleanLine;
        if (lineText.trim() === "") continue;
        result.push({ time: lineTime, text: lineText, words: words });
    }
    result.sort(function(a, b) { return a.time - b.time; });
    return result;
}

function parseLrcText(text) {
    if (typeof text !== "string" || text.trim() === "") return [];
    var rawLines = text.split(/\r?\n/);
    var result = [];
    for (var i = 0; i < rawLines.length; i++) {
        var line = rawLines[i].trim();
        if (line === "") continue;
        var tagMatch = line.match(/^((?:\[\d{1,3}:\d{1,2}(?:\.\d{1,3})?\])+)\s*(.*)$/);
        if (!tagMatch) continue;
        var content = tagMatch[2].trim();
        if (content === "") continue;
        var first = tagMatch[1].match(/^\[(\d{1,3}):(\d{1,2}(?:\.\d{1,3})?)\]/);
        if (!first) continue;
        var time = parseFloat(first[1]) * 60 + parseFloat(first[2]);
        result.push({ time: time, text: content, words: [] });
    }
    result.sort(function(a, b) { return a.time - b.time; });
    return result;
}

function parsePlainText(text) {
    if (typeof text !== "string" || text.trim() === "") return [];
    var rawLines = text.split(/\r?\n/);
    var result = [];
    for (var i = 0; i < rawLines.length; i++) {
        var line = rawLines[i].trim();
        if (line === "") continue;
        result.push({ time: -1, text: line, words: [] });
    }
    return result;
}

function hasAlphanumeric(text) {
    return /[0-9A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u02AF\u0370-\u1FFF\u2C00-\u2FFF\u3040-\uD7FF\uF900-\uFDCF\uFDF0-\uFEFF\uFF10-\uFF19\uFF21-\uFF3A\uFF41-\uFF5A]/.test(text);
}

function qualityTier(lines) {
    if (!Array.isArray(lines) || lines.length === 0) return TIER_PLAIN;
    var hasTokens = false;
    var hasCharLine = false;
    var hasTimed = false;
    var totalEligible = 0;
    var totalWords = 0;
    var totalLen = 0;
    for (var i = 0; i < lines.length; i++) {
        var l = lines[i];
        if (!l || typeof l !== "object") continue;
        var t = Number(l.time);
        if (isFinite(t) && t >= 0) hasTimed = true;
        var words = Array.isArray(l.words) ? l.words : [];
        if (words.length > 0) {
            hasTokens = true;
            var text = l.text === null || l.text === undefined ? "" : String(l.text);
            var trimmed = text.trim();
            var wordCount = trimmed === "" ? 0 : trimmed.split(/\s+/).length;
            var eligible = [];
            var lineLen = 0;
            for (var j = 0; j < words.length; j++) {
                var w = words[j];
                if (!w || typeof w !== "object") continue;
                var wtext = w.text === null || w.text === undefined ? "" : String(w.text);
                var wtrim = wtext.trim();
                if (wtrim === "") continue;
                if (/^['"‘’“”]/.test(wtrim)) continue;
                if (!hasAlphanumeric(wtrim)) continue;
                eligible.push(wtrim);
                lineLen += wtrim.length;
            }
            var lineMeanLen = eligible.length > 0 ? lineLen / eligible.length : 0;
            if (eligible.length > wordCount && lineMeanLen <= 6) hasCharLine = true;
            totalEligible += eligible.length;
            totalWords += wordCount;
            totalLen += lineLen;
        }
    }
    var hasChar;
    if (totalWords >= 4) {
        var meanLen = totalEligible > 0 ? totalLen / totalEligible : 0;
        hasChar = totalEligible / totalWords >= 1.5 && meanLen <= 6;
    } else {
        hasChar = hasCharLine;
    }
    if (hasChar) return TIER_CHARACTER;
    if (hasTokens) return TIER_WORD;
    if (hasTimed) return TIER_LINE;
    return TIER_PLAIN;
}

function normalizeLines(lines) {
    if (!Array.isArray(lines)) return [];
    var out = [];
    for (var i = 0; i < lines.length; i++) {
        var l = lines[i];
        if (!l || typeof l !== "object") continue;
        var text = l.text === null || l.text === undefined ? "" : String(l.text);
        if (text.trim() === "") continue;
        var time;
        if (l.time === null || l.time === undefined || l.time === "") {
            time = -1;
        } else {
            var n = Number(l.time);
            time = isFinite(n) ? n : -1;
        }
        var words = [];
        if (Array.isArray(l.words)) {
            for (var j = 0; j < l.words.length; j++) {
                var w = l.words[j];
                if (!w || typeof w !== "object") continue;
                var wtext = w.text === null || w.text === undefined ? "" : String(w.text);
                if (wtext === "") continue;
                var wt;
                if (w.time === null || w.time === undefined || w.time === "") {
                    wt = time;
                } else {
                    var wn = Number(w.time);
                    wt = isFinite(wn) ? wn : time;
                }
                var we;
                if (w.endTime === null || w.endTime === undefined || w.endTime === "") {
                    we = wt;
                } else {
                    var en = Number(w.endTime);
                    we = isFinite(en) ? en : wt;
                }
                words.push({ time: wt, endTime: we, text: wtext });
            }
        }
        out.push({ time: time, text: text, words: words });
    }
    out.sort(function(a, b) {
        var an = a.time < 0;
        var bn = b.time < 0;
        if (an && bn) return 0;
        if (an) return 1;
        if (bn) return -1;
        return a.time - b.time;
    });
    return out;
}

if (typeof module !== "undefined" && typeof module.exports !== "undefined") {
    module.exports = {
        TIER_CHARACTER: TIER_CHARACTER,
        TIER_WORD: TIER_WORD,
        TIER_LINE: TIER_LINE,
        TIER_PLAIN: TIER_PLAIN,
        parseLyricsFileYaml: parseLyricsFileYaml,
        parseTtml: parseTtml,
        parseLyricsPlusJson: parseLyricsPlusJson,
        parseOpenLyricsXml: parseOpenLyricsXml,
        parseYrc: parseYrc,
        parseLrcText: parseLrcText,
        parsePlainText: parsePlainText,
        qualityTier: qualityTier,
        normalizeLines: normalizeLines,
        parseTimestamp: parseTimestamp,
        decodeEntities: decodeEntities
    };
}
