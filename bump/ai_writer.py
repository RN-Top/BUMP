"""Song blueprint + optional Claude lyric help."""
import requests

API = "https://api.anthropic.com/v1/messages"
MODEL = "claude-sonnet-5-5"

SYSTEM = (
    "You are a songwriting partner inside BUMP7s, a "
    "music studio app. Write only original lyrics; never "
    "copy lines from existing songs. Label sections like "
    "[Verse 1] or [Hook]. Keep lines rhythmic and easy "
    "to rap or sing at the given BPM. Add short "
    "production notes in (parentheses) when helpful."
)


def blueprint(title, tags, notes, sections, bpm, bars):
    lines = [f"TITLE: {title or 'Untitled'}"]
    lines.append(f"TEMPO: {bpm} BPM, {bars}-bar loop")
    if tags:
        lines.append("STYLE: " + ", ".join(tags))
    if notes.strip():
        lines.append("PRODUCTION NOTES: " + notes.strip())
    lines.append("")
    for name, text in sections.items():
        if text.strip():
            lines.append(f"[{name}]")
            lines.append(text.strip())
            lines.append("")
    return "\n".join(lines).strip() + "\n"


def ask_claude(key, request, plan, max_tokens=1200):
    prompt = (
        "Song blueprint so far:\n"
        f"{plan}\n\n"
        f"Request: {request}"
    )
    body = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "system": SYSTEM,
        "messages": [{"role": "user", "content": prompt}],
    }
    headers = {
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    r = requests.post(API, json=body, headers=headers,
                      timeout=90)
    if r.status_code != 200:
        msg = r.text[:300]
        raise RuntimeError(f"Claude error {r.status_code}: {msg}")
    parts = r.json().get("content", [])
    return "".join(
        p.get("text", "") for p in parts
        if p.get("type") == "text"
    ).strip()
