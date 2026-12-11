"""Describe a voice in words and AI creates it."""
import streamlit as st

from . import lyrics_parse, voice

IDEAS = [
    "Ethereal female, airy and breathy, soft Irish lilt",
    "Deep Southern male rapper, raspy, laid-back drawl",
    "Fast Midwest rapper, bright and punchy, young adult",
    "Warm gospel alto, powerful and soulful",
]

DEFAULT_TEXT = (
    "Yeah, this is the sound check. One, two. I'm in the "
    "booth tonight and the beat is knocking, so let's "
    "take it slow, then let it ride all the way home."
)


def _sample_text():
    lyrics = st.session_state.get("lyrics", "") or ""
    text = lyrics_parse.hook(lyrics) or DEFAULT_TEXT
    while len(text) < 100:
        text = text + " " + DEFAULT_TEXT
    return text[:1000]


def render(key):
    st.markdown("**Describe a voice (AI creates it)**")
    st.caption("Like Suno: say what you want to hear. "
               "Include gender, age, accent, tone, mood.")
    st.selectbox("Ideas", ["(write my own)"] + IDEAS,
                 key="design_idea")
    idea = st.session_state["design_idea"]
    start = "" if idea.startswith("(") else idea
    desc = st.text_area("Voice description", value=start,
                        height=90, key=f"desc_{idea}")
    st.caption("Previews read your Hook from the Lyrics "
               "tab, or a sound-check line if it's empty.")
    ok = bool(key and len(desc.strip()) >= 20)
    if st.button("Create previews", disabled=not ok):
        with st.spinner("Designing voices..."):
            try:
                st.session_state["previews"] = (
                    voice.design_previews(
                        key, desc.strip(), _sample_text()))
                st.session_state["preview_desc"] = desc
            except Exception as e:
                st.error(str(e))
    if key and 0 < len(desc.strip()) < 20:
        st.caption("Add a bit more detail (20+ letters).")

    previews = st.session_state.get("previews") or []
    if not previews:
        return
    for i, (_, audio) in enumerate(previews, 1):
        st.caption(f"Preview {i}")
        st.audio(audio, format="audio/mpeg")
    pick = st.radio("Keep which one?",
                    list(range(1, len(previews) + 1)),
                    horizontal=True, key="preview_pick")
    name = st.text_input("Name it", "BUMP7s designed voice",
                         key="design_name")
    if st.button("Save this voice"):
        gen_id = previews[pick - 1][0]
        try:
            vid = voice.save_designed(
                key, name,
                st.session_state.get("preview_desc", desc),
                gen_id)
            st.session_state["voice_id"] = vid
            st.success("Saved. It's now in the voice list "
                       "below. To keep it, add "
                       f"ELEVENLABS_VOICE_ID = \"{vid}\" "
                       "to your Secrets.")
        except Exception as e:
            st.error(str(e))
