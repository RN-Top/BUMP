"""Song tab, bottom half: AI sings the song, then you can
swap in your own voice."""
import hashlib
import subprocess

import numpy as np
import streamlit as st

from . import decode, keys, music, song_plan, voice
from .audio_io import SR, db_gain, resample, to_wav
from .ui_voice import _voice_options


def _beat_audio():
    beat = st.session_state.get("beat")
    if beat is None or len(beat) == 0:
        raise RuntimeError("Make or upload a beat in the "
                           "Beat tab first.")
    return np.asarray(beat, dtype=np.float64)


def _beat_file(beat):
    """Small file of the full beat for uploading: MP3
    if ffmpeg is there, else a lighter WAV."""
    if decode.has_ffmpeg():
        wav = to_wav(beat)
        p = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error",
             "-i", "pipe:0", "-b:a", "192k", "-f", "mp3",
             "pipe:1"], input=wav, capture_output=True,
            timeout=120)
        if p.returncode == 0 and p.stdout:
            return p.stdout, "beat.mp3", "audio/mpeg"
    small = resample(beat, SR, 22050)
    return to_wav(small, 22050), "beat.wav", "audio/wav"


MIN_UPLOAD_S = 30    # ElevenLabs needs 10 s to 10 min
MAX_UPLOAD_S = 590


def _upload_ready(beat):
    """Loops a short beat (whole loops) up to at least
    30 s, and trims anything over ~10 minutes."""
    n = len(beat)
    if n < MIN_UPLOAD_S * SR:
        beat = np.tile(beat, int(np.ceil(MIN_UPLOAD_S * SR / n)))
    return beat[: MAX_UPLOAD_S * SR]


def _beat_song_id(key):
    """Uploads your FULL beat once, remembers its id.
    Returns (song_id, beat length in ms)."""
    beat = _upload_ready(_beat_audio())
    tag = hashlib.md5(beat.tobytes()).hexdigest()
    if st.session_state.get("beat_up_tag") != tag:
        data, name, mime = _beat_file(beat)
        st.session_state["beat_up_id"] = music.upload(
            key, data, name, mime)
        st.session_state["beat_up_tag"] = tag
    return (st.session_state["beat_up_id"],
            int(len(beat) * 1000 / SR))


def _fit(beat, n):
    """Your beat, looped or cut to n samples."""
    if len(beat) < n:
        beat = np.tile(beat, int(np.ceil(n / len(beat))))
    return beat[:n]


def _vocal_stem(key, mp3):
    """Splits the song; returns (vocal floats, others)."""
    parts = music.stems(key, mp3)
    vocal, band = None, []
    for name, (x, sr) in parts.items():
        y = resample(x, sr, SR)
        if "vocal" in name.lower() and vocal is None:
            vocal = y
        else:
            band.append(y)
    if vocal is None:
        raise RuntimeError("Couldn't find a vocal part. "
                           f"Got: {', '.join(parts)}")
    return vocal, band


def _mix(vocal, band, vocal_gain=1.0):
    n = max([len(vocal)] + [len(b) for b in band])
    out = np.zeros(n)
    for b in band:
        out[: len(b)] += b
    out[: len(vocal)] += vocal * vocal_gain
    peak = float(np.max(np.abs(out))) or 1.0
    if peak > 0.98:
        out *= 0.98 / peak
    return out


def _exact_beat_song(key):
    """AI vocals over your exact, full beat."""
    vocal, _ = _vocal_stem(key, st.session_state["song_mp3"])
    beat = _fit(_beat_audio() * 0.8, len(vocal))
    st.session_state["exact_wav"] = to_wav(_mix(vocal, [beat]))


def _plan():
    return song_plan.build(
        st.session_state.get("style_text", ""),
        st.session_state.get("lyrics", ""),
        st.session_state.get("bpm", 90),
        st.session_state.get("vocal_text", "") or "",
        st.session_state.get("exact_order", False))


def _generate(key, use_beat, strength, exact):
    plan, secs = _plan()
    if not plan["chunks"]:
        st.warning("Add lyrics above first.")
        return
    if use_beat:
        sid, ms = _beat_song_id(key)
        plan = song_plan.add_beat(plan, sid, ms, strength)
    st.session_state["song_mp3"] = music.compose(key, plan)
    st.session_state.pop("voiced_wav", None)
    st.session_state.pop("exact_wav", None)
    st.session_state["exact_used"] = bool(use_beat and exact)
    if use_beat and exact:
        _exact_beat_song(key)


def _voice_swap(key, voice_id, vocal_db):
    vocal, band = _vocal_stem(key, st.session_state["song_mp3"])
    if st.session_state.get("exact_used"):
        band = [_fit(_beat_audio() * 0.8, len(vocal))]
    if not band:
        raise RuntimeError("Couldn't find the music part.")
    mine = voice.convert(key, voice_id,
                         to_wav(resample(vocal, SR, 24000),
                                24000))
    out = _mix(mine, band, db_gain(vocal_db))
    st.session_state["voiced_wav"] = to_wav(out)


def _step_one(key):
    st.markdown("### Create the song")
    st.caption("Sings your lyrics with the vocal sound "
               "and style you described above.")
    use_beat = st.checkbox(
        "Optional: build it around my beat (Beat tab)",
        key="use_beat")
    strength = "medium"
    exact = False
    if use_beat:
        strength = st.select_slider(
            "How closely to follow my beat",
            ["low", "medium", "high", "xhigh"],
            value="medium", key="beat_strength")
        exact = st.checkbox(
            "Use my exact beat as the music (AI only "
            "sings over it)", key="exact_beat")
        st.caption("The song follows your whole beat, part "
                   "by part. With 'exact beat', the AI "
                   "vocals are laid over your full beat "
                   "(uses extra credits to split vocals).")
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
                _generate(key, use_beat, strength, exact)
            except Exception as e:
                st.error(str(e))
    ex = st.session_state.get("exact_wav")
    if ex:
        st.caption("AI vocals over your exact beat:")
        st.audio(ex, format="audio/wav")
        st.download_button("Download (my beat + vocals)", ex,
                           file_name="bump7s_my_beat_song.wav",
                           mime="audio/wav")
        st.caption("The AI's full version:")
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
