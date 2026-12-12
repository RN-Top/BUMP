"""Songs tab: save a song file, open it later."""
import streamlit as st

from . import songs


def _open():
    up = st.session_state.get("song_upload")
    if up is None:
        return
    try:
        settings, audio = songs.unpack(up.getvalue())
    except Exception as e:
        st.session_state["song_msg"] = f"error:{e}"
        return
    for k, v in settings.items():
        st.session_state[k] = v
    st.session_state["grid_ready"] = True
    st.session_state["kb_rev"] = st.session_state.get(
        "kb_rev", 0) + 1
    st.session_state.pop("converted", None)
    for k in songs.AUDIO:
        st.session_state.pop(k, None)
    for k, v in audio.items():
        st.session_state[k] = v
    if "take_wav" in audio:
        st.session_state["take_from"] = "song"
    title = settings.get("song_title") or "your song"
    st.session_state["song_msg"] = f"ok:Opened {title}."


def render():
    st.subheader("Saved songs")
    st.markdown("**Save this song**")
    st.caption("Saves the beat grid, settings, lyrics, "
               "style, your take, your mix and any created "
               "song in one file. "
               "On iPhone it goes to Files > Downloads.")
    title = st.session_state.get("song_title", "")
    blob = songs.pack(st.session_state)
    st.download_button("Save song file", blob,
                       file_name=songs.file_name(title),
                       mime="application/zip")

    st.divider()
    st.markdown("**Open a saved song**")
    st.file_uploader("Song file (.bump7s.zip)",
                     type=["zip"], key="song_upload",
                     on_change=_open)
    msg = st.session_state.get("song_msg", "")
    if msg.startswith("ok:"):
        st.success(msg[3:])
    elif msg.startswith("error:"):
        st.error("Could not open that file: " + msg[6:])
