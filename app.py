"""BUMP7s - beat grid, lyrics, vocal booth, your voice.

Runs on Streamlit Community Cloud. No torch, no GPU.
"""
import streamlit as st

from bump import keys, theme
from bump import ui_beat, ui_booth, ui_lyrics
from bump import ui_create, ui_songs, ui_voice

st.set_page_config(page_title="BUMP7s", page_icon="🎛️",
                   layout="centered")
theme.apply()
keys.sidebar()

st.markdown('<div class="bump-title">BUMP7s</div>',
            unsafe_allow_html=True)
st.markdown('<div class="bump-sub">Your lyrics · AI vocals · '
            'your beat · your voice</div>',
            unsafe_allow_html=True)

tabs = st.tabs(["Song", "Beat", "Voice", "Booth",
               "Saved"])
with tabs[0]:
    ui_lyrics.render()
    ui_create.render()
with tabs[1]:
    ui_beat.render()
with tabs[2]:
    ui_voice.render()
with tabs[3]:
    ui_booth.render()
with tabs[4]:
    ui_songs.render()
