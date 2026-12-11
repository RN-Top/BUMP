"""Splits one lyrics box into sections.

A section starts at a tag line like [Verse 1] or
[Hook], or a plain line like "Chorus:".
"""
import re

TAG = re.compile(r"^\s*\[([^\]]{1,40})\]\s*$")
WORD = re.compile(
    r"^\s*((intro|outro|hook|chorus|bridge|refrain|"
    r"pre[- ]?(hook|chorus)|verse(\s*\d+)?))\s*:?\s*$",
    re.IGNORECASE,
)


def _tag(line):
    m = TAG.match(line)
    if m:
        return m.group(1).strip()
    m = WORD.match(line)
    if m:
        return m.group(1).strip().title()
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
