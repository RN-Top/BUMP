"""Dark studio look."""
import streamlit as st

CSS = """
<style>
.stApp { background: #0f1218; color: #f5f7fa; }
section[data-testid="stSidebar"] {
  background: #161b24;
}
h1, h2, h3, label { color: #f5f7fa !important; }
.stButton > button, .stDownloadButton > button {
  background: #1f2633;
  color: #ffffff;
  border: 1px solid #3a4558;
  border-radius: 10px;
  font-weight: 600;
}
.stButton > button:hover,
.stDownloadButton > button:hover {
  border-color: #7dd3fc;
  color: #7dd3fc;
}
.stTabs [data-baseweb="tab"] {
  color: #9aa4b2;
  font-weight: 700;
}
.stTabs [aria-selected="true"] { color: #ffffff; }
.bump-title {
  font-size: 2.4rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  color: #ffffff;
}
.bump-sheet {
  background: #161b24;
  border-left: 3px solid #7dd3fc;
  border-radius: 8px;
  padding: 0.7rem 0.9rem;
  margin-bottom: 0.7rem;
  line-height: 1.55;
  color: #ffffff;
}
.bump-sheet-tag {
  color: #7dd3fc;
  font-size: 0.8rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  margin-bottom: 0.3rem;
}
.bump-sub {
  color: #9aa4b2;
  margin-top: -0.4rem;
  margin-bottom: 0.8rem;
}
</style>
"""


def apply():
    st.markdown(CSS, unsafe_allow_html=True)
