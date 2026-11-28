# Copyright (c) 2026 Achu Prasad. All rights reserved. See LICENSE.
"""Malayalam story scripts with inline expression tags -> a list of performance steps.

Input is plain text like:

    കേരളത്തിലെ ... ഗ്രാമമായ പുഞ്ചക്കരയിൽ, ...           (narration)
    [excited] ഒരു കൂറ്റൻ ഡ്രാഗൺ ആയിരുന്നു!               (narration with an emotion)
    [angrily] രാമേട്ടൻ: "എന്താടാ ഇത്? ..."               (a named character speaking)
    [dragon voice] "ഗ്ര്ര്ര്ര്... എനിക്ക് ഭക്ഷണം വേണം!"  (a voice effect)
    [dramatic pause]                                      (an event on its own line)
    [ giggles ]                                           (a non-verbal sound)

Each step is one of:
    {"kind": "speech", "text", "speaker", "emotion", "effect", "pause_after"}
    {"kind": "pause", "seconds"}
    {"kind": "laugh", "style"}

Tags are never spoken. Unknown tags are reported in `warnings` and ignored. Emojis are removed. This module
is model-independent: a TTS adapter turns `emotion` into whatever its model understands (a description for
Indic Parler-TTS, an inline tag for Maya), and `effect` is applied afterwards with the existing audio engine.
"""
import re
import unicodedata

# tag (lowercase, spaces collapsed) -> (category, value)
EMOTIONS = {
    "neutral": "neutral", "calm": "calm", "happy": "happy", "happily": "happy", "excited": "excited",
    "excitedly": "excited", "angry": "angry", "angrily": "angry", "sad": "sad", "sadly": "sad", "crying": "crying",
    "fearful": "fearful", "scared": "fearful", "afraid": "fearful", "surprised": "surprised", "shocked": "surprised",
    "confused": "confused", "proudly": "proud", "proud": "proud", "confident": "confident", "deadpan": "deadpan",
    "sarcastic": "sarcastic", "sarcastically": "sarcastic", "romantic": "romantic", "dramatically": "dramatic",
    "dramatic": "dramatic", "whispers": "whisper", "whispering": "whisper", "whisper": "whisper",
    "serious": "serious", "seriously": "serious", "gravely": "serious", "sternly": "serious",
    "nervous": "nervous", "nervously": "nervous", "anxious": "nervous", "anxiously": "nervous", "worried": "nervous",
    "softly": "calm", "gently": "calm", "quietly": "calm", "soft": "calm", "gentle": "calm",
    "cheerfully": "happy", "joyfully": "happy", "excitement": "excited", "shouting": "angry", "shouts": "angry",
    "yelling": "angry", "furiously": "angry", "sobbing": "crying", "sobs": "crying", "cries": "crying",
    "tearfully": "crying", "terrified": "fearful", "fearfully": "fearful", "amazed": "surprised",
    "astonished": "surprised", "curiously": "confused", "puzzled": "confused", "lovingly": "romantic",
    "tenderly": "romantic", "mockingly": "sarcastic", "firmly": "confident", "confidently": "confident",
    "calmly": "calm",
}
EFFECTS = {"dragon voice": "monster", "monster voice": "monster", "robot voice": "robot", "echo": "echo",
           "radio voice": "radio", "phone voice": "radio"}
PAUSES = {"dramatic pause": 1.2, "pause": 0.7, "long pause": 1.5, "short pause": 0.35, "beat": 0.5}
LAUGHS = {"giggles": "giggle", "giggle": "giggle", "laughs": "laugh", "laughing": "laugh", "laugh": "laugh",
          "bursts into laughter": "big", "chuckles": "giggle"}
# Non-verbal sounds the voice model performs itself (OmniVoice tags). They stay inside the line's text, in order.
SOUNDS = {"sigh": "[sigh]", "sighs": "[sigh]", "laughter": "[laughter]", "gasp": "[surprise-ah]", "gasps": "[surprise-ah]",
          "surprise": "[surprise-oh]", "wow": "[surprise-wa]", "hmm": "[dissatisfaction-hnn]", "huh": "[question-ah]"}
SOUND_WORDS = {"[sigh]": "ഹാ…", "[laughter]": "ഹ ഹ ഹ!", "[surprise-ah]": "ആ!", "[surprise-oh]": "ഓ!", "[surprise-wa]": "വാ!",
               "[dissatisfaction-hnn]": "ഹ്മ്മ്…", "[question-ah]": "ആ?"}

TAG_RE = re.compile(r"\[\s*([^\[\]]{1,40}?)\s*\]")
# a speaker label at the start of a line: up to 3 words, then ':' or ':-', not containing quotes or sentence marks
SPEAKER_RE = re.compile(r"^\s*([^\s\"“”:?!.,][^\"“”:?!.]{0,40}?)\s*:\s*-?\s*(?=[\"“]|\S)")
QUOTE_RE = re.compile(r"^[\"“](.*)[\"”]$", re.S)
MAX_LINE_CHARS = 600


def strip_emoji(s):
    """Remove emoji and other pictographic symbols; keep Malayalam (incl. ZWJ/ZWNJ) and punctuation."""
    out = []
    for ch in s:
        if ch in ("‌", "‍"):            # zero-width (non-)joiner are part of Malayalam spelling
            out.append(ch)
            continue
        cat = unicodedata.category(ch)
        if cat == "So" or ch in ("️", "︎") or 0x1F000 <= ord(ch) <= 0x1FAFF:
            continue
        out.append(ch)
    return "".join(out)


def _norm_tag(t):
    return " ".join(t.lower().replace("_", " ").split())


def parse(script, narrator="narrator"):
    """Returns (steps, warnings). Speech steps carry the speaker label as written (e.g. 'രാമേട്ടൻ') or
    `narrator`; quoted lines without a label get speaker 'voice' (an unnamed character)."""
    if not isinstance(script, str):
        raise ValueError("script must be text")
    steps, warnings = [], []
    text = unicodedata.normalize("NFC", script.replace("\r\n", "\n"))
    for lineno, raw in enumerate(text.split("\n"), 1):
        line = strip_emoji(raw).strip()
        if not line:
            continue
        emotion, effect, events, sounds = None, None, [], []
        for m in TAG_RE.finditer(line):
            tag = _norm_tag(m.group(1))
            if tag in EMOTIONS:
                emotion = EMOTIONS[tag]
            elif tag in EFFECTS:
                effect = EFFECTS[tag]
            elif tag in PAUSES:
                events.append({"kind": "pause", "seconds": PAUSES[tag]})
            elif tag in LAUGHS:
                events.append({"kind": "laugh", "style": LAUGHS[tag]})
            elif tag in SOUNDS:
                sounds.append(SOUNDS[tag])
            else:
                warnings.append(f"line {lineno}: unknown tag [{m.group(1).strip()}] ignored")
        body = " ".join(TAG_RE.sub(" ", line).split())
        if not body and sounds:            # e.g. "[sighs]" on its own line: the voice performs just the sound,
            body = " ".join(f"{t} {SOUND_WORDS.get(t, 'ഹാ…')}" for t in sounds)   # with a word (a bare tag says nothing)
            sounds = []
        if not body:                       # a line that is only tags: pauses / laughs
            steps.extend(events)
            if not events and (emotion or effect):
                warnings.append(f"line {lineno}: tag without text ignored")
            continue
        if len(body) > MAX_LINE_CHARS:
            warnings.append(f"line {lineno}: longer than {MAX_LINE_CHARS} characters; split it for best results")
        speaker = narrator
        sm = SPEAKER_RE.match(body)
        if sm and len(sm.group(1).split()) <= 3 and body[sm.end():].strip():
            speaker, body = sm.group(1).strip(), body[sm.end():].strip()
        q = QUOTE_RE.match(body)
        if q:
            body = q.group(1).strip()
            if speaker == narrator:
                speaker = "voice"
        if sounds:
            body = " ".join(sounds) + " " + body
        pause_after = 0.6 if body.endswith(("...", "…")) else 0.35
        steps.append({"kind": "speech", "text": body, "speaker": speaker, "emotion": emotion or "neutral",
                      "effect": effect, "pause_after": pause_after, "line": lineno})
        steps.extend(events)                # tags like "[giggles]" written after the text on the same line
    return steps, warnings


# ------------------------------------------------------------------ numbers in Malayalam words
_UNITS = ["പൂജ്യം", "ഒന്ന്", "രണ്ട്", "മൂന്ന്", "നാല്", "അഞ്ച്", "ആറ്", "ഏഴ്", "എട്ട്", "ഒമ്പത്"]
_TEENS = ["പത്ത്", "പതിനൊന്ന്", "പന്ത്രണ്ട്", "പതിമൂന്ന്", "പതിനാല്", "പതിനഞ്ച്", "പതിനാറ്", "പതിനേഴ്",
          "പതിനെട്ട്", "പത്തൊമ്പത്"]
_TENS = {2: "ഇരുപത്", 3: "മുപ്പത്", 4: "നാല്പത്", 5: "അമ്പത്", 6: "അറുപത്", 7: "എഴുപത്", 8: "എൺപത്",
         9: "തൊണ്ണൂറ്"}
_TENS_JOIN = {2: "ഇരുപത്തി", 3: "മുപ്പത്തി", 4: "നാല്പത്തി", 5: "അമ്പത്തി", 6: "അറുപത്തി", 7: "എഴുപത്തി",
              8: "എൺപത്തി", 9: "തൊണ്ണൂറ്റി"}
_HUNDREDS = {1: "നൂറ്", 2: "ഇരുനൂറ്", 3: "മുന്നൂറ്", 4: "നാനൂറ്", 5: "അഞ്ഞൂറ്", 6: "അറുനൂറ്", 7: "എഴുനൂറ്",
             8: "എണ്ണൂറ്", 9: "തൊള്ളായിരം"}
_HUNDREDS_JOIN = {k: (v[:-2] + "റ്റി" if v.endswith("റ്") else "തൊള്ളായിരത്തി") for k, v in _HUNDREDS.items()}
_THOUSANDS = {1: "ആയിരം", 2: "രണ്ടായിരം", 3: "മൂവായിരം", 4: "നാലായിരം", 5: "അയ്യായിരം", 6: "ആറായിരം",
              7: "ഏഴായിരം", 8: "എണ്ണായിരം", 9: "ഒമ്പതിനായിരം"}
_VOWEL_SIGN = {"അ": "യ", "ആ": "യാ", "ഇ": "യി", "ഈ": "യീ", "ഉ": "യു", "എ": "യെ", "ഏ": "യേ", "ഒ": "യൊ", "ഓ": "യോ"}


def _join(head, rest):
    """Sandhi after a joining form ending in -ി: a vowel becomes യ+sign, പ/ത double, others attach directly."""
    if rest[0] in _VOWEL_SIGN:
        return head + _VOWEL_SIGN[rest[0]] + rest[1:]
    if rest[0] in "പത":
        return head + rest[0] + "്" + rest
    return head + rest


def _below_100(n):
    if n < 10:
        return _UNITS[n]
    if n < 20:
        return _TEENS[n - 10]
    t, u = divmod(n, 10)
    return _TENS[t] if u == 0 else _join(_TENS_JOIN[t], _UNITS[u])


def _below_1000(n):
    if n < 100:
        return _below_100(n)
    h, r = divmod(n, 100)
    return _HUNDREDS[h] if r == 0 else _join(_HUNDREDS_JOIN[h], _below_100(r))


def _thousand_word(k):
    if k in _THOUSANDS:
        return _THOUSANDS[k]
    w = _below_1000(k)
    if w.endswith("ത്ത്"):
        return w[:-4] + "തിനായിരം"
    if w.endswith("ത്"):
        return w[:-2] + "തിനായിരം"
    return w[:-1] + "ായിരം" if w.endswith("്") else w + "ത്തിനായിരം"


def number_words(n):
    """A whole number (0 .. 99,99,99,999) in Malayalam words, Indian grouping (ആയിരം, ലക്ഷം, കോടി)."""
    if n < 1000:
        return _below_1000(n)
    if n < 100000:
        k, r = divmod(n, 1000)
        head = _thousand_word(k)
        return head if r == 0 else _join(head[:-1] + "ത്തി", _below_1000(r))
    if n < 10000000:
        lakh, r = divmod(n, 100000)
        head = ("ഒരു" if lakh == 1 else number_words(lakh)) + " ലക്ഷം"
        return head if r == 0 else head[:-1] + "ത്തി " + number_words(r)
    crore, r = divmod(n, 10000000)
    head = ("ഒരു" if crore == 1 else number_words(crore)) + " കോടി"
    return head if r == 0 else head + " " + number_words(r)


NUM_RE = re.compile(r"(?<![\d.,])(\d{1,3}(?:,\d{2,3})+|\d+)(?:\.(\d+))?(?![\d,]*\d)(?:\s*(%))?"
                    r"(?:-(ൽ|ലെ|ന്റെ|ാം|ആം)|\s*-?\s*(ന്|നു)(?![ഀ-ൿ]))?")
_SUFFIX = {"ൽ": ("ിൽ", "ത്തിൽ"), "ലെ": ("ിലെ", "ത്തിലെ"), "ന്റെ": ("ിന്റെ", "ത്തിന്റെ"), "ാം": ("ാം", "ാമത്തെ"),
           "ആം": ("ാം", "ാമത്തെ"), "ന്": ("ിന്", "ത്തിന്"), "നു": ("ിനു", "ത്തിനു")}


def _attach(word, suffix):
    """'1953-ൽ' -> '…മൂന്നിൽ', '5-ാം' -> 'അഞ്ചാം', '2000-ൽ' -> 'രണ്ടായിരത്തിൽ'."""
    after_virama, after_m = _SUFFIX[suffix]
    if word.endswith("്"):
        return word[:-1] + after_virama
    if word.endswith("ം"):
        return word[:-1] + after_m
    return word + suffix


def numbers_to_words(text, warnings=None):
    """Numbers become Malayalam words so they are spoken fluently: 1953, 6,00,000, 3.5, 25%. Very long digit runs
    (phone numbers, ids) are read digit by digit."""
    def rep(m):
        digits, frac, pct = m.group(1).replace(",", ""), m.group(2), m.group(3)
        if len(digits) > 9:
            words = " ".join(_UNITS[int(d)] for d in digits)
        else:
            words = number_words(int(digits))
        if frac:
            words += " പോയിന്റ് " + " ".join(_UNITS[int(d)] for d in frac)
        words += " ശതമാനം" if pct else ""
        suffix = m.group(4) or m.group(5)
        return _attach(words, suffix) if suffix else words
    def time(m):                                    # 7:30 -> ഏഴ് മുപ്പത്, 10:00 -> പത്ത് മണി
        h, mi = int(m.group(1)), int(m.group(2))
        return number_words(h) + (" മണി" if mi == 0 else " " + number_words(mi))
    text = re.sub(r"(?<![\d:])(\d{1,2}):([0-5]\d)(?![\d:])(?:\s*-?\s*(ന്|നു)(?![ഀ-ൿ]))?",
                  lambda m: _attach(time(m), m.group(3)) if m.group(3) else time(m), text)
    return NUM_RE.sub(rep, text)


# ------------------------------------------------------------------ fluency
def tidy_for_speech(text):
    """Punctuation the voice model reads smoothly: '....' -> '…', '!!!' -> '!', no doubled spaces, and a full stop
    at the end so the sentence lands instead of trailing off."""
    t = re.sub(r"\.{3,}|…+", "…", text)
    t = re.sub(r"([!?])[!?]+", r"\1", t)
    t = re.sub(r"\s*([,;:])\s*", r"\1 ", t)
    t = re.sub(r"\s+([.!?…])", r"\1", t)
    t = " ".join(t.split())
    if t and t[-1] not in ".!?…\"'”’)" and not t.endswith("]"):
        t += "."
    return t


_SENT_RE = re.compile(r"(?<=[.!?…।])\s+")


def split_for_speech(text, limit=200):
    """Split a long line into sentence-sized parts (at most `limit` characters where possible): the voice model
    keeps a natural pace on short input but rushes or slurs very long input. Short lines are returned as is."""
    if len(text) <= limit:
        return [text]
    parts, cur = [], ""
    pieces = []
    for s in _SENT_RE.split(text):
        if len(s) <= limit:
            pieces.append(s)
            continue
        chunk = ""                                   # a very long sentence: split at commas
        for c in re.split(r"(?<=[,;])\s+", s):
            if chunk and len(chunk) + 1 + len(c) > limit:
                pieces.append(chunk)
                chunk = c
            else:
                chunk = f"{chunk} {c}".strip()
        if chunk:
            pieces.append(chunk)
    for p in pieces:
        if cur and len(cur) + 1 + len(p) > limit:
            parts.append(cur)
            cur = p
        else:
            cur = f"{cur} {p}".strip()
    if cur:
        parts.append(cur)
    return parts
