"""tema.py - Tema dark navy, dikompres menjadi dashboard SATU LAYAR tanpa scroll.
Semua ukuran memakai rem, dan ukuran root mengikuti tinggi layar (100vh), sehingga seluruh
halaman mengecil/membesar mengikuti layar dan tidak pernah perlu digulir."""
import streamlit as st

CSS = """
<style>
html { font-size: calc(100vh / 52); }
header[data-testid="stHeader"], [data-testid="stToolbar"], footer, #MainMenu,
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { overflow: hidden !important; height: 100vh; }
.stApp { background: radial-gradient(900px 500px at 0% -10%, #14307a66, transparent),
                     radial-gradient(800px 450px at 100% 0%, #5b21b644, transparent), #0a1128; }
.block-container { padding: .45rem .9rem 0 !important; max-width: 100% !important; }
[data-testid="stVerticalBlock"] { gap: .3rem !important; }
[data-testid="stHorizontalBlock"] { gap: .5rem !important; }
.stMarkdown p, label, .stCaption, [data-testid="stCaptionContainer"] { font-size: .72rem !important; line-height: 1.25 !important; margin: 0 !important; }

[data-testid="stVerticalBlockBorderWrapper"] { background: rgba(17,29,60,.75); border: 1px solid rgba(34,211,238,.2) !important;
  border-radius: .7rem !important; box-shadow: 0 .3rem 1rem rgba(0,0,0,.3); padding: .1rem .15rem; }
[data-testid="stMarkdownContainer"] > *, [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.ct { display: block; line-height: 1.3; padding-bottom: .15rem; color: #67e8f9; font-weight: 800; font-size: .78rem; letter-spacing: .03rem; text-transform: uppercase; margin-bottom: .1rem; }
.brand { font-weight: 800; font-size: 1.5rem; line-height: 1.05;
  background: linear-gradient(90deg,#67e8f9,#60a5fa,#c4b5fd); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.brand span { display: block; font-size: .62rem; font-weight: 600; color: #93c5fd; -webkit-text-fill-color: #93c5fd; letter-spacing: .02rem; }
.err { color: #fca5a5; font-size: .7rem; }

.chips { display: flex; flex-wrap: wrap; gap: .25rem; }
.chip { background: rgba(10,17,40,.8); border: 1px solid rgba(96,165,250,.28); border-radius: .4rem; padding: .1rem .4rem; line-height: 1.15; }
.chip .l { color: #93a4c7; font-size: .55rem; text-transform: uppercase; display: block; }
.chip .v { color: #67e8f9; font-size: .85rem; font-weight: 800; font-family: 'JetBrains Mono', monospace; }
.chip.ok .v { color: #4ade80; } .chip.bad .v { color: #f87171; } .chip.pp .v { color: #c4b5fd; }
.ok-banner { background: rgba(34,197,94,.15); border: 1px solid #22c55e; color: #86efac; border-radius: .4rem; padding: .15rem .4rem; font-size: .68rem; font-weight: 700; margin-top: .2rem; }
.bad-banner { background: rgba(239,68,68,.15); border: 1px solid #ef4444; color: #fca5a5; border-radius: .4rem; padding: .15rem .4rem; font-size: .68rem; font-weight: 700; }
.vs { font-size: .6rem; color: #8b9bbd; }

table.t { width: 100%; border-collapse: collapse; font-size: .62rem; }
table.t th { color: #67e8f9; text-align: left; border-bottom: 1px solid rgba(34,211,238,.35); padding: .08rem .25rem; }
table.t td { color: #dbe4f5; padding: .08rem .25rem; border-bottom: 1px solid rgba(96,165,250,.12); font-family: 'JetBrains Mono', monospace; white-space: nowrap; }
div.p { margin: 0; color: #cbd5e1; font-size: .6rem; line-height: 1.3; font-family: 'JetBrains Mono', monospace; background: rgba(10,17,40,.7); border-radius: .4rem; padding: .25rem .4rem; white-space: normal; }
ul.k { margin: 0; padding-left: .9rem; color: #cbd5e1; font-size: .62rem; line-height: 1.3; }

[data-testid="stImage"] img { height: auto; width: auto !important; max-width: 100%; max-height: 14rem; object-fit: contain; display: block; margin: 0 auto; border-radius: .3rem; }
[data-testid="stImage"] { display: flex; justify-content: center; }

.stButton > button, .stDownloadButton > button, [data-testid="stPopover"] > button { min-height: 1.9rem; padding: .05rem .4rem; font-size: .68rem; font-weight: 700;
  border-radius: .45rem; border: 1px solid rgba(34,211,238,.4); white-space: nowrap; }
.stButton > button[kind="primary"] { background: linear-gradient(90deg,#06b6d4,#3b82f6); border: 0; color: #04101f; }
.stButton > button:disabled, .stDownloadButton > button:disabled { opacity: .35; }
[data-testid="stFileUploaderDropzone"] { padding: .15rem .4rem; min-height: 0; }
[data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderFile"], [data-testid="stFileUploaderPagination"] { display: none !important; }
[data-testid="stFileUploaderDropzone"] button { font-size: .68rem; padding: .1rem .5rem; min-height: 1.6rem; }
[data-testid="stNumberInput"] input { padding: .1rem .3rem; font-size: .72rem; min-height: 1.7rem; text-align: center; }
[data-testid="stNumberInput"] [data-baseweb="input"] { min-height: 1.7rem; }
[data-testid="stNumberInputStepUp"], [data-testid="stNumberInputStepDown"] { display: none; }
[data-testid="stRadio"] label p { font-size: .68rem !important; }
[data-testid="stRadio"] [role="radiogroup"] { gap: .5rem; }
</style>
"""


def terapkan_tema():
    st.markdown(CSS, unsafe_allow_html=True)


def brand():
    st.markdown('<div class="brand">HILL CIPHER LAB<span>Image Encryption &amp; Decryption · Hill Cipher Modulo 256</span></div>', unsafe_allow_html=True)


def judul(teks):
    st.markdown(f'<div class="ct">{teks}</div>', unsafe_allow_html=True)


def chips(daftar):
    """daftar = [(label, nilai, gaya), ...]"""
    h = "".join(f'<div class="chip {g}"><span class="l">{l}</span><span class="v">{v}</span></div>' for l, v, g in daftar)
    st.markdown(f'<div class="chips">{h}</div>', unsafe_allow_html=True)


def tabel(kepala, baris):
    h = "".join(f"<th>{x}</th>" for x in kepala)
    b = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in baris)
    st.markdown(f'<table class="t"><tr>{h}</tr>{b}</table>', unsafe_allow_html=True)


def pre(teks):
    st.markdown('<div class="p">' + teks.replace("\n", "<br>") + "</div>", unsafe_allow_html=True)
