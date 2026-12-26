"""Turns title + style + lyrics into an ElevenLabs
music composition plan."""
import re

from . import lyrics_parse

MAX_CHUNKS = 30
MAX_TOTAL_MS = 300000  # ElevenLabs: 5 min per song
MIN_PART_MS = 3000
MAX_IN_A_ROW = 2
REPEAT = re.compile(
    r"^\s*\(?\s*(repeat\s*)?x\s*(\d{1,2})\s*\)?\s*$",
    re.IGNORECASE)

# Each part gets its own production notes, so the
# song has real sections instead of one loop.
PART_STYLES = [
    ("final", ["biggest final chorus", "extra layers",
               "maximum energy", "soaring vocals"],
     ["sparse", "quiet"]),
    ("intro", ["sparse atmospheric intro", "slow build",
               "minimal drums", "soft"],
     ["full drums", "loud", "busy"]),
    ("outro", ["outro", "fading out", "sparse ending",
               "drums thin out"],
     ["full drums", "big chorus"]),
    ("bridge", ["breakdown bridge", "drums drop out",
                "new chord change", "different texture",
                "tension and release"],
     ["same groove as verse"]),
    ("pre", ["pre-chorus", "rising tension", "building"],
     ["full chorus energy"]),
    ("hook", ["big full chorus", "full drums and bass",
              "layered vocals", "high energy"],
     ["sparse", "minimal"]),
    ("chorus", ["big full chorus", "full drums and bass",
                "layered vocals", "high energy"],
     ["sparse", "minimal"]),
    ("refrain", ["catchy refrain", "full energy"],
     ["sparse"]),
    ("verse", ["stripped back verse", "space for vocals",
               "lighter drums", "groove"],
     ["huge chorus energy", "wall of sound"]),
]
# How strongly your beat guides each kind of part
BEAT_STRENGTH = {"intro": "low", "bridge": "low",
                 "outro": "low"}
LEVELS = ["low", "medium", "high", "xhigh"]


def part_styles(name):
    """(positive, negative) notes for a part name."""
    low = name.lower()
    for word, pos, neg in PART_STYLES:
        if word in low:
            return pos, neg
    return [], []


# Parts the hook should not land right after
NO_HOOK_AFTER = ("intro", "outro", "pre", "hook",
                 "chorus", "refrain")


def styles(style_text, bpm):
    parts = re.split(r"[,.;\n]+", style_text or "")
    out = [p.strip() for p in parts if p.strip()]
    if bpm:
        out.append(f"{int(bpm)} BPM")
    if bpm and len(out) == 1:
        out.insert(0, "modern polished production")
    return out[:50]


def _repeat(body):
    """Pulls a '(repeat x7)' line out of a section."""
    keep, times = [], 1
    for line in body.splitlines():
        m = REPEAT.match(line)
        if m:
            times = max(1, min(int(m.group(2)), 10))
        else:
            keep.append(line)
    return "\n".join(keep).strip(), times


def _is_slot(name):
    low = name.lower()
    return not any(low.startswith(w) for w in NO_HOOK_AFTER)


def arrange(lyrics, exact=False):
    """Returns the song order as (name, lyrics) pairs.

    A part marked (repeat xN) comes back after each
    verse and the bridge, like a real song, instead
    of playing N times in a row. At most 2 in a row
    at the end. exact=True keeps your order as typed.
    """
    parts = []
    for name, body in lyrics_parse.split(lyrics):
        if name == "Lyrics":
            name = "Verse"
        body, times = _repeat(body)
        body = _clean_body(body)
        if body:
            parts.append((name, body, times))

    if exact:
        out = []
        for name, body, times in parts:
            out += [(name, body)] * times
        return out

    rep = [p for p in parts if p[2] > 1]
    if not rep:
        return [(n, b) for n, b, _ in parts]
    h_name, h_body, h_times = rep[0]
    others = [p for p in parts if p is not rep[0]]
    slots = [i for i, p in enumerate(others)
             if _is_slot(p[0])]
    last = slots[-1] if slots else len(others) - 1

    out = []
    left = h_times
    for i, (name, body, times) in enumerate(others):
        out += [(name, body)] * times
        if i in slots and i != last and left > 1:
            out.append((h_name, h_body))
            left -= 1
        if i == last:
            out += _ending(h_name, h_body, left)
            left = 0
    if left:
        out += _ending(h_name, h_body, left)
    return out


def _ending(name, body, left):
    """Last hooks: at most 2 in a row."""
    n = min(left, MAX_IN_A_ROW)
    out = []
    for i in range(n):
        final = n > 1 and i == n - 1
        out.append((f"Final {name}" if final else name,
                    body))
    return out


MAX_LINE = 180  # ElevenLabs allows 200 per line


def _wrap(line):
    """Breaks a long line at spaces so none is too long."""
    out, cur = [], ""
    for word in line.split():
        if len(cur) + len(word) + 1 > MAX_LINE and cur:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    if cur:
        out.append(cur[:MAX_LINE])
    return out


def _clean_body(body):
    """Drops headings and production notes; strips
    markdown; wraps long lines."""
    lines = []
    for raw in body.splitlines():
        if lyrics_parse.is_note(raw):
            continue
        t = lyrics_parse.clean(raw)
        if t:
            lines += _wrap(t)
    return "\n".join(lines)


def _split_long(name, body, max_lines=16):
    lines = [x for x in body.splitlines() if x.strip()]
    if len(lines) <= max_lines:
        return [(name, "\n".join(lines))]
    out = []
    for i in range(0, len(lines), max_lines):
        part = "\n".join(lines[i: i + max_lines])
        label = name if i == 0 else f"{name} (cont.)"
        out.append((label, part))
    return out


def _duration(body, bpm):
    """Time for a part, so every word fits.

    Each line gets at least one bar, more if it's
    wordy (about 2.5 sung words a second), rounded up
    to whole bars.
    """
    lines = [x for x in body.splitlines() if x.strip()]
    bar = 4 * 60.0 / max(40, bpm or 90)
    secs = 0.0
    for line in lines or [""]:
        need = len(line.split()) / 2.5
        bars = max(1, int(-(-need // bar)))
        secs += bars * bar
    secs += bar  # a little room to breathe at the end
    ms = int(secs * 1000)
    return max(6000, min(ms, 120000))


def build(style_text, lyrics, bpm=90, vocal_text="",
          exact=False):
    """Returns (plan dict, total seconds).

    Vocal styles go first and into every part, so the
    singer sounds the same the whole way through.
    """
    vox = styles(vocal_text, 0) if vocal_text.strip() else []
    base = styles(style_text, bpm)
    chunks = []
    total = 0
    for name, body in arrange(lyrics, exact):
        p_pos, p_neg = part_styles(name)
        pos = (p_pos + vox + base)[:50]
        for label, part in _split_long(name, body):
            ms = _duration(part, bpm)
            if len(chunks) >= MAX_CHUNKS:
                break
            chunks.append({
                "text": f"[{label}]\n{part}",
                "duration_ms": ms,
                "positive_styles": pos,
                "negative_styles": list(p_neg),
                "context_adherence": "high",
            })
            total += ms
    total = _fit(chunks, total)
    return {"chunks": chunks}, total / 1000.0


def _fit(chunks, total):
    """Over 5 minutes? Shrink every part evenly instead
    of cutting parts off the end."""
    if total <= MAX_TOTAL_MS:
        return total
    k = MAX_TOTAL_MS / total
    for c in chunks:
        c["duration_ms"] = max(MIN_PART_MS,
                               int(c["duration_ms"] * k))
    over = sum(c["duration_ms"] for c in chunks) - MAX_TOTAL_MS
    if over > 0:
        longest = max(chunks, key=lambda c: c["duration_ms"])
        longest["duration_ms"] -= over
    return sum(c["duration_ms"] for c in chunks)


def order(plan):
    """Section names in play order, for a preview."""
    out = []
    for c in plan["chunks"]:
        first = c["text"].split("\n", 1)[0]
        out.append(first.strip("[]"))
    return out


REF_MAX_MS = 30000   # ElevenLabs: up to 30 s per reference
REF_MIN_MS = 3000


def beat_windows(plan, beat_ms):
    """For each part, the stretch of your beat that
    plays at that point in the song (looping if the
    song is longer), so the WHOLE beat gets used."""
    beat_ms = max(int(beat_ms), REF_MIN_MS)
    out, t = [], 0
    for c in plan["chunks"]:
        start = t % beat_ms
        length = min(c["duration_ms"], REF_MAX_MS)
        end = min(start + length, beat_ms)
        if end - start < REF_MIN_MS:
            start, end = 0, min(length, beat_ms)
        out.append((start, end))
        t += c["duration_ms"]
    return out


def add_beat(plan, song_id, beat_ms, strength="medium"):
    """Makes every part follow its own part of your
    uploaded beat."""
    wins = beat_windows(plan, beat_ms)
    for c, (start, end) in zip(plan["chunks"], wins):
        name = c["text"].split("\n", 1)[0].lower()
        level = strength
        for word, soft in BEAT_STRENGTH.items():
            if word in name:
                level = min(soft, strength, key=LEVELS.index)
        c["conditioning_ref"] = {
            "song_id": song_id,
            "range": {"start_ms": int(start),
                      "end_ms": int(end)}}
        c["condition_strength"] = level
    return plan
