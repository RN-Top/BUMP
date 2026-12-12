"""API keys from Streamlit secrets or the sidebar."""
import streamlit as st

NAMES = ("ELEVENLABS_API_KEY", "ANTHROPIC_API_KEY")


def secret(name):
    try:
        return str(st.secrets.get(name, ""))
    except Exception:
        return ""


def get(name):
    typed = st.session_state.get(f"key_{name}", "") or ""
    return typed.strip() or secret(name)


def sidebar():
    st.sidebar.header("API keys")
    st.sidebar.caption(
        "Best: Streamlit Cloud > your app > Settings > "
        "Secrets. Keys typed here only last this session."
    )
    for name in NAMES:
        st.sidebar.text_input(
            name, type="password", key=f"key_{name}"
        )
        status = "ready" if get(name) else "missing"
        st.sidebar.caption(f"{name}: {status}")
