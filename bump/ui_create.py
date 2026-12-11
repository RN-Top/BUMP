"""Song tab, bottom half: AI sings the song, then you can
swap in your own voice."""
import hashlib

import numpy as np
import streamlit as st

from . import keys, music, song_plan, voice
from .audio_io import SR, db_gain, resample, to_wav
from .ui_voice import _voice_options


def _beat_song_id(key):
    """Uploads your beat once and remembers its id."""
    beat = st.session_state.get("beat")
    if beat is None or len(beat) == 0:
        raise RuntimeError("Make a beat in the Beat tab first.")
    reps = int(np.ceil(30 * SR / len(beat)))
    loop = np.tile(beat, reps)[: 30 * SR]
    wav = to_wav(loop)
    tag = hashlib.md5(wav).hexdigest()
    if st.session_state.get("beat_up_tag") != tag:
        st.session_state["beat_up_id"] = music.upload(key, wav)
        st.session_state["beat_up_tag"] = tag
    return st.session_state["beat_up_id"], 30000


def _plan():
    return song_plan.build(
        st.session_state.get("style_text", ""),
        st.session_state.get("lyrics", ""),
        st.session_state.get("bpm", 90),
        st.session_state.get("vocal_text", "") or "",
        st.session_state.get("exact_order", False))


def _generate(key, use_beat, strength):
    plan, secs = _plan()
    if not plan["chunks"]:
        st.warning("Add lyrics above first.")
        return
    if use_beat:
        sid, ms = _beat_song_id(key)
        plan = song_plan.add_beat(plan, sid, ms, strength)
    st.session_state["song_mp3"] = music.compose(key, plan)
    st.session_state.pop("voiced_wav", None)


def _voice_swap(key, voice_id, vocal_db):
    parts = music.stems(key, st.session_state["song_mp3"])
    vocal = None
    band = []
    for name, (x, sr) in parts.items():
        y = resample(x, sr, SR)
        if "vocal" in name.lower() and vocal is None:
            vocal = (x, sr)
        else:
            band.append(y)
    if vocal is None or not band:
        raise RuntimeError("Couldn't find a vocal part. "
                           f"Got: {', '.join(parts)}")
    vx, vsr = vocal
    mine = voice.convert(key, voice_id, to_wav(vx, vsr))
    n = max(len(mine), max(len(b) for b in band))
    mix = np.zeros(n)
    for b in band:
        mix[: len(b)] += b
    mix[: len(mine)] += mine * db_gain(vocal_db)
    peak = float(np.max(np.abs(mix))) or 1.0
    if peak > 0.98:
        mix *= 0.98 / peak
    st.session_state["voiced_wav"] = to_wav(mix)


def _step_one(key):
    st.markdown("### Create the song")
    st.caption("Sings your lyrics with the vocal sound "
               "and style you described above.")
    use_beat = st.checkbox(
        "Optional: build it around my beat (Beat tab)",
        key="use_beat")
    strength = "medium"
    if use_beat:
        strength = st.select_slider(
            "How closely to follow my beat",
            ["low", "medium", "high", "xhigh"],
            value="medium", key="beat_strength")
    st.checkbox("Keep my exact order (no auto-arranging "
                "of repeats)", key="exact_order")
    plan, secs = _plan()
    if plan["chunks"]:
        mins = f"{int(secs // 60)}:{int(secs % 60):02d}"
        st.caption(f"About {mins} long. Song order: "
                   + " → ".join(song_plan.order(plan)))
    if st.button("Create song", disabled=not key):
        with st.spinner("Making your song. This can take "
                        "a few minutes..."):
            try:
                _generate(key, use_beat, strength)
            except Exception as e:
                st.error(str(e))
    song = st.session_state.get("song_mp3")
    if song:
        st.audio(song, format="audio/mpeg")
        st.download_button("Download song (MP3)", song,
                           file_name="bump7s_song.mp3",
                           mime="audio/mpeg")


def _step_two(key):
    st.markdown("### Optional: sing it in my voice")
    if not st.session_state.get("song_mp3"):
        st.caption("Create a song first. Then your saved "
                   "voice can sing the lyrics.")
        return
    opts = _voice_options()
    if not opts:
        st.caption("Learn or make a voice in the Voice "
                   "tab, then pick it here.")
        return
    pick = st.selectbox("Voice", list(opts), key="swap_pick")
    vdb = st.slider("My vocal level (dB)", -12.0, 12.0, 0.0,
                    0.5, key="swap_db")
    st.caption("Takes the sung vocal out, turns it into "
               "your voice, then mixes it back in.")
    if st.button("Sing it in this voice"):
        with st.spinner("Separating and converting..."):
            try:
                _voice_swap(key, opts[pick], vdb)
            except Exception as e:
                st.error(str(e))
    out = st.session_state.get("voiced_wav")
    if out:
        st.audio(out, format="audio/wav")
        st.download_button("Download with my voice (WAV)",
                           out, file_name="bump7s_my_voice.wav",
                           mime="audio/wav")


def render():
    st.divider()
    key = keys.get("ELEVENLABS_API_KEY")
    if not key:
        st.info("Add ELEVENLABS_API_KEY to create songs. "
                "Needs a paid ElevenLabs plan.")
    st.caption("Don't name real artists in Style. "
               "Describe the sound instead.")
    _step_one(key)
    st.divider()
    _step_two(key)
