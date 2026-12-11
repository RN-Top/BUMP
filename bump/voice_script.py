"""Something to read or sing while you record
voice samples, so you're never stuck."""
import streamlit as st

from . import lyric_sheet, lyrics_parse

PRACTICE = """[Talk]
Hey, this is me, testing one, two, three.
I'm recording in a quiet room tonight.
The quick brown fox jumps over the lazy dog.
Bright lights, deep nights, slow rhythm, fast flow.

[Rap]
I came in quiet, now the room is loud,
feet on the ground but my head in the cloud,
every word I say is a seed I sowed,
seven days in, and I'm still on the road.

[Sing]
Ooh, oh, oh, hold the note and let it ring,
la la la, low then high, let me sing,
I am here, I am now, I am always,
carry me home through the long hallways."""

SOURCES = ["My lyrics", "Practice script", "Type my own"]


def render():
    with st.expander("What to read or sing",
                     expanded=True):
        src = st.radio("Read from", SOURCES,
                       horizontal=True, key="vs_source")
        if src == "My lyrics":
            parts = lyric_sheet.sections()
            if not parts:
                st.caption("No lyrics yet. Paste them in "
                           "the Song tab, or use the "
                           "practice script.")
                return
        elif src == "Practice script":
            parts = lyrics_parse.split(PRACTICE)
        else:
            text = st.text_area(
                "Your text", key="vs_text", height=140,
                placeholder="Type or paste anything you "
                "want to read or sing.")
            parts = lyrics_parse.split(text)
            if not parts:
                return
        lyric_sheet.show(parts, "vs")
