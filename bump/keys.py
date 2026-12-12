"""Who pays: the owner's keys (behind a password) or
each person's own keys.

Owner keys live in Streamlit Secrets and are only
used after APP_PASSWORD is typed in. Everyone else
types their own keys; those last for their session
only and are never saved.
"""
import hmac

import streamlit as st

NAMES = ("ELEVENLABS_API_KEY", "ANTHROPIC_API_KEY")
LABELS = {"ELEVENLABS_API_KEY": "Your ElevenLabs key",
          "ANTHROPIC_API_KEY": "Your Anthropic key "
                               "(optional, for lyrics)"}


def _raw(name):
    try:
        return str(st.secrets.get(name, ""))
    except Exception:
        return ""


def owner():
    return bool(st.session_state.get("owner_ok"))


def secret(name):
    """An owner secret, only once unlocked."""
    return _raw(name) if owner() else ""


def get(name):
    typed = st.session_state.get(f"key_{name}", "") or ""
    return typed.strip() or secret(name)


def _unlock():
    pw = st.session_state.get("owner_pw", "") or ""
    real = _raw("APP_PASSWORD")
    ok = bool(real) and hmac.compare_digest(
        pw.encode(), real.encode())
    st.session_state["owner_ok"] = ok
    st.session_state["pw_failed"] = bool(pw) and not ok
    st.session_state["owner_pw"] = ""


def _lock():
    st.session_state["owner_ok"] = False


def panel():
    ready = bool(get("ELEVENLABS_API_KEY"))
    label = "Access: ready" if ready else \
        "Access: unlock or add your key"
    with st.expander(label, expanded=not ready):
        if owner():
            st.success("Unlocked: using the owner's keys.")
            st.button("Lock", on_click=_lock)
            return
        st.text_input("Owner password", type="password",
                      key="owner_pw", on_change=_unlock)
        if st.session_state.get("pw_failed"):
            st.error("Wrong password.")
        if not _raw("APP_PASSWORD"):
            st.caption("Owner: add APP_PASSWORD to Secrets "
                       "to unlock your keys here.")
        st.markdown("**Or use your own keys**")
        st.caption("Get one free at elevenlabs.io → "
                   "Developers → API Keys. Creating songs "
                   "and cloning need a paid plan. Your key "
                   "is only kept for this visit.")
        for name in NAMES:
            st.text_input(LABELS[name], type="password",
                          key=f"key_{name}")
        st.caption("The beat grid, Booth, effects and "
                   "saving work without any key.")
