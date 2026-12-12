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


def blueprint(title, style, lyrics, bpm, bars):
    lines = [f"TITLE: {title or 'Untitled'}"]
    lines.append(f"TEMPO: {bpm} BPM, {bars}-bar loop")
    if style.strip():
        lines.append("STYLE: " + style.strip())
    lines.append("")
    if lyrics.strip():
        lines.append(lyrics.strip())
    return "\n".join(lines).strip() + "\n"


def _call(key, messages, max_tokens):
    body = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "system": SYSTEM,
        "messages": messages,
    }
    headers = {
        "x-api-key": key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    r = requests.post(API, json=body, headers=headers,
                      timeout=180)
    if r.status_code != 200:
        msg = r.text[:300]
        raise RuntimeError(f"Claude error {r.status_code}: {msg}")
    data = r.json()
    text = "".join(
        p.get("text", "") for p in data.get("content", [])
        if p.get("type") == "text")
    return text, data.get("stop_reason")


def ask_claude(key, request, plan, max_tokens=4000):
    """Writes lyrics. If the answer runs long, asks
    Claude to keep going, so nothing gets cut off."""
    prompt = (
        "Song blueprint so far:\n"
        f"{plan}\n\n"
        f"Request: {request}"
    )
    messages = [{"role": "user", "content": prompt}]
    out = ""
    for _ in range(3):
        text, stop = _call(key, messages, max_tokens)
        out += text
        if stop != "max_tokens":
            break
        messages = [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": out.rstrip()},
        ]
    return out.strip()
