"""Splits one lyrics box into sections.

A section starts at a tag line like [Verse 1] or
[Hook], or a plain line like "Chorus:".
"""
import re

TAG = re.compile(r"^\[([^\]]{1,60})\]$")
SECTION = (r"(intro|outro|hook|chorus|bridge|refrain|"
           r"interlude|breakdown|drop|post[- ]?chorus|"
           r"pre[- ]?(hook|chorus)|verse)")
# "Verse 1", "Verse 2 (Her)", "Chorus:", "Bridge - slow"
WORD = re.compile(
    r"^(?P<name>" + SECTION + r"(\s*\d+)?)\s*"
    r"(?P<extra>[-–—:(].{0,30})?$",
    re.IGNORECASE,
)
MARKS = "*_~`>"


def clean(line):
    """Strips markdown like **bold**, # headings, > quotes."""
    t = line.strip()
    t = t.lstrip("#").strip()
    t = t.strip(MARKS).strip()
    return t


def is_note(line):
    """True for lines that are notes, not lyrics:
    # headings, and long (production notes) or ones
    with BPM. Short (yeah)-style ad-libs stay."""
    raw = line.strip()
    if raw.startswith("#"):
        return True
    t = clean(raw)
    if not t:
        return False
    inside = t[0] in "([" and t[-1] in ")]"
    if inside and (len(t) > 40 or "bpm" in t.lower()):
        return True
    return False


def _tag(line):
    t = clean(line)
    if not t or len(t) > 60:
        return None
    m = TAG.match(t)
    if m:
        return clean(m.group(1))
    m = WORD.match(t)
    if m and len(t) <= 40:
        name = m.group("name").strip().title()
        extra = (m.group("extra") or "").strip(" -–—:")
        return f"{name} {extra}".strip() if extra else name
    return None


def split(text):
    """Returns a list of (section name, lyrics)."""
    parts = []
    name, lines = "Lyrics", []
    for line in (text or "").splitlines():
        tag = _tag(line)
        if tag:
            if "\n".join(lines).strip():
                parts.append((name, "\n".join(lines).strip()))
            name, lines = tag, []
        else:
            lines.append(line)
    if "\n".join(lines).strip():
        parts.append((name, "\n".join(lines).strip()))
    return parts


def hook(text):
    """The hook or chorus if tagged, else the start."""
    parts = split(text)
    for name, body in parts:
        low = name.lower()
        if "hook" in low or "chorus" in low:
            return body
    return parts[0][1] if parts else ""
