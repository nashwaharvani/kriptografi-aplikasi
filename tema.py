"""tema.py - Tema 'laboratorium teknologi' (dark navy, electric blue, cyan, aksen ungu).
Panggil terapkan_tema() sekali setelah st.set_page_config()."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=JetBrains+Mono:wght@500&display=swap');
html, body, [class*="css"], .stMarkdown { font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; }
.stApp { background: radial-gradient(1200px 600px at 10% -10%, #14307a55, transparent),
                     radial-gradient(900px 500px at 100% 0%, #5b21b633, transparent), #0a1128; }
.block-container { padding-top: 1.8rem; max-width: 1280px; }
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none; }

[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(17, 29, 60, .72); border: 1px solid rgba(34, 211, 238, .18) !important;
  border-radius: 16px !important; box-shadow: 0 8px 24px rgba(0, 0, 0, .28); padding: .4rem .6rem; }

.hero { padding: 2.2rem 2rem; border-radius: 20px; margin-bottom: 1.4rem;
  background: linear-gradient(135deg, #0e2a6b 0%, #1d1b6b 55%, #3b1d7a 100%);
  border: 1px solid rgba(34, 211, 238, .35); box-shadow: 0 10px 40px rgba(34, 211, 238, .12); }
.hero h1 { margin: 0; font-size: clamp(2rem, 5vw, 3.2rem); font-weight: 800; letter-spacing: 1px;
  background: linear-gradient(90deg, #67e8f9, #60a5fa, #c4b5fd); -webkit-background-clip: text;
  -webkit-text-fill-color: transparent; }
.hero .sub { color: #93c5fd; font-size: 1.05rem; margin: .3rem 0 .9rem; font-weight: 600; }
.hero p { color: #cbd5e1; max-width: 860px; line-height: 1.6; margin: 0 0 1rem; }
.badge { display: inline-block; padding: .25rem .8rem; margin: 0 .4rem .4rem 0; border-radius: 999px;
  font-size: .8rem; font-weight: 600; border: 1px solid rgba(34, 211, 238, .5); color: #67e8f9;
  background: rgba(34, 211, 238, .1); }
.badge.v { border-color: rgba(167, 139, 250, .6); color: #c4b5fd; background: rgba(139, 92, 246, .14); }

.sec { display: flex; align-items: center; gap: .7rem; margin: 1.8rem 0 .6rem; font-size: 1.35rem; font-weight: 800; }
.sec .no { background: linear-gradient(135deg, #22d3ee, #6366f1); color: #06122b; border-radius: 10px;
  padding: .1rem .6rem; font-family: 'JetBrains Mono', monospace; font-size: 1rem; }

.mcard { background: rgba(10, 17, 40, .75); border: 1px solid rgba(96, 165, 250, .25); border-radius: 12px;
  padding: .7rem .9rem; margin-bottom: .5rem; }
.mcard .l { color: #93a4c7; font-size: .74rem; text-transform: uppercase; letter-spacing: .6px; }
.mcard .v { color: #67e8f9; font-size: 1.35rem; font-weight: 800; font-family: 'JetBrains Mono', monospace; word-break: break-all; }
.mcard .s { color: #8b9bbd; font-size: .74rem; }
.mcard.ok .v { color: #4ade80; } .mcard.bad .v { color: #f87171; } .mcard.pp .v { color: #c4b5fd; }

.stButton > button, .stDownloadButton > button { border-radius: 10px; font-weight: 700; border: 1px solid rgba(34, 211, 238, .4); }
.stButton > button[kind="primary"] { background: linear-gradient(90deg, #06b6d4, #3b82f6); border: 0; color: #04101f; }
.stButton > button:disabled, .stDownloadButton > button:disabled { opacity: .35; }
code, pre { font-family: 'JetBrains Mono', monospace !important; }
</style>
"""


def terapkan_tema():
    st.markdown(CSS, unsafe_allow_html=True)


def hero():
    st.markdown("""
<div class="hero">
  <h1>HILL CIPHER LAB</h1>
  <div class="sub">Image Encryption &amp; Decryption Using Hill Cipher Modulo 256</div>
  <p>Aplikasi pembelajaran kriptografi berbasis web yang mengimplementasikan algoritma Hill Cipher dengan
  aritmetika modulo 256 untuk enkripsi dan dekripsi <b>citra digital</b>. Memakai perkalian matriks dan vektor piksel,
  validasi matriks kunci, determinan, invers matriks modulo 256, histogram, dan analisis statistik.</p>
  <span class="badge">🧮 Hill Cipher · mod 256</span><span class="badge">🖼️ Citra Digital RGB &amp; Grayscale</span>
  <span class="badge v">📐 Aljabar Linear</span><span class="badge v">📊 Entropy · MSE · PSNR · NPCR · UACI</span>
</div>""", unsafe_allow_html=True)


def judul(no: int, teks: str):
    st.markdown(f'<div class="sec"><span class="no">{no:02d}</span>{teks}</div>', unsafe_allow_html=True)


def kartu(label: str, nilai, sub: str = "", gaya: str = ""):
    st.markdown(f'<div class="mcard {gaya}"><div class="l">{label}</div><div class="v">{nilai}</div>'
                f'<div class="s">{sub}</div></div>', unsafe_allow_html=True)
