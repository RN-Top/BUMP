"""Voice tab: clone your voice, convert your take."""
import streamlit as st

from . import keys, ui_design, voice, voice_script
from .audio_io import to_wav

SAMPLE_KEYS = ["sample_1", "sample_2", "sample_3"]


def _collect():
    out = []
    for i, k in enumerate(SAMPLE_KEYS, 1):
        rec = st.session_state.get(k)
        if rec is not None:
            out.append((f"sample_{i}.wav", rec.getvalue()))
    for f in st.session_state.get("sample_files") or []:
        out.append((f.name, f.getvalue()))
    return out


def _voice_options():
    opts = dict(st.session_state.get("voice_list", {}))
    saved = keys.secret("ELEVENLABS_VOICE_ID")
    if saved:
        opts["Saved voice (secrets)"] = saved
    made = st.session_state.get("voice_id")
    if made:
        opts["Voice made this session"] = made
    return opts


def _teach(key):
    st.markdown("**1. Teach it your voice**")
    quiet = st.checkbox(
        "Nothing is playing out loud (no beat, music "
        "or TV)", key="hp_ok")
    if not quiet:
        st.info("Turn off any sound first. Beat or room "
                "noise in the samples gets baked into your "
                "voice model and makes it muddy. "
                "Headphones help if you want a beat on.")
        return
    st.caption("Quiet room, phone about a hand's width "
               "from your mouth. Aim for 1 to 2 minutes "
               "total: talk, rap and sing a little.")
    st.caption("Tap a sample's mic, then read from the "
               "box right below.")
    for i, k in enumerate(SAMPLE_KEYS, 1):
        st.audio_input(f"Sample {i}", key=k)
    voice_script.render()
    st.file_uploader("Or upload samples",
                     type=["wav", "mp3", "m4a"],
                     accept_multiple_files=True,
                     key="sample_files")
    name = st.text_input("Voice name", "My BUMP7s voice")
    consent = st.checkbox("This is my own voice and I "
                          "agree to clone it.")
    ok = bool(key and consent)
    if st.button("Create my voice", disabled=not ok):
        samples = _collect()
        if not samples:
            st.warning("Record or upload a sample first.")
            return
        with st.spinner("Cloning..."):
            try:
                vid = voice.clone_voice(key, name, samples)
                st.session_state["voice_id"] = vid
                st.success("Voice created. To keep it, add "
                           f"ELEVENLABS_VOICE_ID = \"{vid}\" "
                           "to your Secrets.")
            except Exception as e:
                st.error(str(e))


def _convert(key):
    st.markdown("**2. Put your voice on your take**")
    if key and st.button("Load my ElevenLabs voices"):
        try:
            st.session_state["voice_list"] = (
                voice.list_voices(key))
        except Exception as e:
            st.error(str(e))
    opts = _voice_options()
    if not opts:
        st.caption("No voice yet. Create one above.")
        return
    pick = st.selectbox("Voice", list(opts))
    take = st.session_state.get("take_wav")
    if take is None:
        st.caption("Record a take in the Booth tab first.")
    ok = bool(key and take is not None)
    if st.button("Convert my take", disabled=not ok):
        with st.spinner("Converting..."):
            try:
                arr = voice.convert(key, opts[pick], take)
                st.session_state["converted"] = arr
                st.session_state.pop("mix_wav", None)
                st.rerun()
            except Exception as e:
                st.error(str(e))
    conv = st.session_state.get("converted")
    if conv is not None:
        st.audio(to_wav(conv), format="audio/wav")
        st.caption("Go to the Booth tab and pick "
                   "'My cloned voice' to mix it.")


def render():
    st.subheader("Voice Lab")
    key = keys.get("ELEVENLABS_API_KEY")
    if not key:
        st.info("Add ELEVENLABS_API_KEY to turn this on. "
                "Cloning needs a paid ElevenLabs plan.")
    choice = st.radio(
        "Where should the voice come from?",
        ["Learn my voice", "Describe a voice"],
        horizontal=True, key="voice_source")
    if choice == "Learn my voice":
        _teach(key)
    else:
        ui_design.render(key)
    st.divider()
    _convert(key)
