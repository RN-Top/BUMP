"""Shows your lyrics in the Booth while you record."""
import html

import streamlit as st

from . import lyrics_parse

SIZES = {"Small": 1.0, "Medium": 1.25,
         "Large": 1.5, "Huge": 1.9}


def _sections():
    text = st.session_state.get("lyrics", "") or ""
    out = []
    seen = {}
    for name, body in lyrics_parse.split(text):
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


def render():
    parts = _sections()
    with st.expander("Lyric sheet", expanded=True):
        if not parts:
            st.caption("No lyrics yet. Write them in the "
                       "Lyrics tab and they show up here.")
            return
        names = ["Whole song"] + [n for n, _ in parts]
        a, b = st.columns(2)
        show = a.selectbox("Show", names, key="sheet_show")
        size = b.selectbox("Text size", list(SIZES),
                           index=2, key="sheet_size")
        if show != "Whole song":
            parts = [p for p in parts if p[0] == show]
        rem = SIZES[size]
        page = "".join(_block(n, t, rem) for n, t in parts)
        st.markdown(page, unsafe_allow_html=True)
