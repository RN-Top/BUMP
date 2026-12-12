"""Shows your lyrics in the Booth while you record."""
import html

import streamlit as st

from . import lyrics_parse

SHEET_HEIGHT = 380

SIZES = {"Small": 1.0, "Medium": 1.25,
         "Large": 1.5, "Huge": 1.9}


def _sections():
    text = st.session_state.get("lyrics", "") or ""
    out = []
    seen = {}
    for name, body in lyrics_parse.split(text):
        body = "\n".join(
            lyrics_parse.clean(x) for x in body.splitlines()
            if not x.strip().startswith("#")).strip()
        if not body:
            continue
        seen[name] = seen.get(name, 0) + 1
        if seen[name] > 1:
            name = f"{name} ({seen[name]})"
        out.append((name, body))
    return out


def _block(name, text, size):
    body = html.escape(text).replace("\n", "<br>")
    return (
        '<div class="bump-sheet" '
        f'style="font-size:{size}rem">'
        f'<div class="bump-sheet-tag">[{html.escape(name)}]'
        f'</div>{body}</div>'
    )


def show(parts, prefix="sheet"):
    """Big readable lyrics with section + size pickers."""
    names = ["Whole song"] + [n for n, _ in parts]
    a, b = st.columns(2)
    pick = a.selectbox("Show", names, key=f"{prefix}_show")
    size = b.selectbox("Text size", list(SIZES),
                       index=2, key=f"{prefix}_size")
    if pick != "Whole song":
        parts = [p for p in parts if p[0] == pick]
    rem = SIZES[size]
    page = "".join(_block(n, t, rem) for n, t in parts)
    # Own scroll box, so the record button above it
    # stays on screen while you scroll the words.
    with st.container(height=SHEET_HEIGHT, border=True):
        st.markdown(page, unsafe_allow_html=True)


def sections():
    return _sections()


def render():
    parts = _sections()
    with st.expander("Lyric sheet", expanded=True):
        if not parts:
            st.caption("No lyrics yet. Write them in the "
                       "Song tab and they show up here.")
            return
        show(parts, "sheet")
