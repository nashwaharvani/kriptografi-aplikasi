"""HILL CIPHER LAB - dashboard SATU LAYAR (tanpa scroll).  Jalankan:  streamlit run app.py"""
import hashlib
import math
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

import tema
from modules import hill_cipher as hc
from modules import image_analysis as ia
from modules import image_processing as ip
from modules import matrix_math as mm
from modules import visualization as viz

st.set_page_config(page_title="Hill Cipher Lab", page_icon="🧮", layout="wide", initial_sidebar_state="collapsed")
tema.terapkan_tema()
S = st.session_state
SAMPLE = Path(__file__).parent / "assets" / "contoh.png"
DEFAULT_KEY = {2: [[3, 3], [2, 5]], 3: [[6, 24, 1], [13, 16, 10], [20, 17, 15]]}


def bmat(M):
    return r"\begin{bmatrix}" + r"\\".join("&".join(str(x) for x in b) for b in M) + r"\end{bmatrix}"


def psnr_txt(p):
    return "∞" if p == math.inf else f"{p:.2f}"


def png_kb(arr):
    return len(ip.array_to_png_bytes(arr)) / 1024


# kerangka layar: dibuat dulu, diisi sesuai urutan logika
tb = st.columns([2.3, 2.3, 1.1, 1.1, 1.1, 0.8])
rowA = st.columns([1, 1, 1, 1.1])
rowB = st.columns([1, 1, 1, 1.6])
rowC = st.columns([1, 1.25, 1.5, 1.25])
rowD = st.columns([0.6, 1, 1, 1, 1, 1, 1.2])

# ---------------------------------------------------------------- toolbar (bagian 1)
with tb[0]:
    tema.brand()
with tb[1]:
    up = st.file_uploader("Unggah citra", type=["png", "jpg", "jpeg", "bmp"], label_visibility="collapsed")
if tb[2].button("🖼️ Contoh", key="btn_sample", width="stretch"):
    S["use_sample"] = True
if tb[5].button("↺ Reset", key="btn_reset", width="stretch"):
    for k in ("use_sample", "enc", "dec", "sp", "kpa"):
        S.pop(k, None)

info = None
try:
    if up:
        info = ip.load_image(up.getvalue(), up.name)
    elif S.get("use_sample"):
        info = ip.load_image(SAMPLE.read_bytes(), "contoh.png")
except ip.ImageValidationError as e:
    with tb[1]:
        st.markdown(f'<div class="err">❌ {e}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- kunci (bagian 2)
with rowA[3].container(border=True):
    tema.judul("🔑 Matrix key")
    r1, r2 = st.columns(2)
    n = r1.radio("Ukuran", [2, 3], horizontal=True, format_func=lambda v: f"{v}×{v}", key="n", label_visibility="collapsed")
    mode_kunci = r2.radio("Metode", ["Manual", "Otomatis"], horizontal=True, key="mode_kunci", label_visibility="collapsed")
    if mode_kunci == "Manual":
        K = []
        for i in range(n):
            cols, row = st.columns(n), []
            for j in range(n):
                row.append(int(cols[j].number_input(f"K{i + 1}{j + 1}", 0, 255, DEFAULT_KEY[n][i][j], 1, key=f"k{n}_{i}_{j}", label_visibility="collapsed")))
            K.append(row)
    else:
        if st.button("🎲 Generate kunci baru", key="btn_gen", width="stretch") or f"auto{n}" not in S:
            S[f"auto{n}"] = mm.generate_valid_key(n)
        K = S[f"auto{n}"]
        st.latex("K=" + bmat(K))
    valid, det, g = mm.gcd_validation(K)
    Kinv = mm.matrix_inverse_mod(K) if valid else None
    inv_det = mm.modular_inverse(det % 256) if valid else None
    tema.chips([("det", det, ""), ("gcd(det,256)", g, ""), ("status", "VALID" if valid else "INVALID", "ok" if valid else "bad"),
                ("det⁻¹", inv_det if valid else "-", "pp")])
    if valid:
        st.markdown(f'<div class="vs">K⁻¹ = {Kinv}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="bad-banner">Kunci tidak valid: det harus ganjil (gcd = 1). Enkripsi dinonaktifkan.</div>', unsafe_allow_html=True)

sig = None
if info and valid:
    sig = (info.name, info.size_bytes, hashlib.md5(info.array.tobytes()).hexdigest(), n, tuple(map(tuple, K)))
if S.get("sig") != sig:
    S["sig"] = sig
    for k in ("enc", "dec", "sp", "kpa"):
        S.pop(k, None)

# ---------------------------------------------------------------- tombol aksi (bagian 4-5)
if tb[3].button("🔒 Encrypt", type="primary", disabled=sig is None, key="btn_enc", width="stretch"):
    t = time.perf_counter()
    S["enc"] = hc.hill_encrypt(info.array, K)
    S["t_enc"] = (time.perf_counter() - t) * 1000
    S["sp"] = ia.single_pixel_test(info.array, K)
    hasil = hc.recover_key_known_plaintext(info.array, S["enc"].flat, n)
    S["kpa"] = None if hasil is None else (hasil[0] == K)
    S.pop("dec", None)
if tb[4].button("🔓 Decrypt", disabled="enc" not in S, key="btn_dec", width="stretch"):
    t = time.perf_counter()
    S["dec"] = hc.hill_decrypt(S["enc"].flat, Kinv, S["enc"].meta)
    S["t_dec"] = (time.perf_counter() - t) * 1000
enc, dec, sp = S.get("enc"), S.get("dec"), S.get("sp")

# ---------------------------------------------------------------- 3 gambar (bagian 1, 7)
def panel_gambar(col, judul, arr, ket):
    with col.container(border=True):
        tema.judul(judul)
        if arr is None:
            st.markdown(f'<div class="vs" style="height:14rem;display:flex;align-items:center;justify-content:center">{ket}</div>', unsafe_allow_html=True)
        else:
            st.image(arr)
            st.caption(ket(arr) if callable(ket) else ket)


if info:
    panel_gambar(rowA[0], "Original image", info.array,
                 f"{info.name} · {info.fmt} · {info.width}×{info.height} · {info.mode} ({info.channels} kanal) · {info.pixels:,} px · {info.size_bytes / 1024:.1f} KB")
else:
    panel_gambar(rowA[0], "Original image", None, "Unggah gambar atau klik «Contoh».")
panel_gambar(rowA[1], "Encrypted image", enc.image if enc else None,
             (lambda a: f"{a.shape[1]}×{a.shape[0]} · {png_kb(a):.1f} KB · C = K·P mod 256") if enc else "Klik Encrypt.")
panel_gambar(rowA[2], "Decrypted image", dec,
             (lambda a: f"{a.shape[1]}×{a.shape[0]} · {png_kb(a):.1f} KB · P = K⁻¹·C mod 256") if dec is not None else "Klik Decrypt.")

# ---------------------------------------------------------------- histogram (bagian 9)
for col, judul, arr in ((rowB[0], "Histogram · asli", info.array if info else None),
                        (rowB[1], "Histogram · terenkripsi", enc.image if enc else None),
                        (rowB[2], "Histogram · terdekripsi", dec)):
    with col.container(border=True):
        tema.judul(judul)
        if arr is None:
            st.markdown('<div class="vs" style="height:8.5rem"></div>', unsafe_allow_html=True)
        else:
            fig = viz.mini_hist(arr, "")
            st.pyplot(fig)
            plt.close(fig)

# ---------------------------------------------------------------- metrik (bagian 10)
with rowB[3].container(border=True):
    tema.judul("Statistical analysis")
    if enc is not None:
        eo, ee = ia.calculate_entropy(info.array), ia.calculate_entropy(enc.image)
        ed = ia.calculate_entropy(dec) if dec is not None else None
        pe, pd_ = ia.calculate_psnr(info.array, enc.image), (ia.calculate_psnr(info.array, dec) if dec is not None else None)
        tema.tabel(["Metrik", "Asli", "Enkripsi", "Dekripsi"], [
            ["Entropy (maks 8)", f"{eo:.4f}", f"{ee:.4f}", f"{ed:.4f}" if ed is not None else "-"],
            ["MSE vs asli", "-", f"{ia.calculate_mse(info.array, enc.image):.2f}", f"{ia.calculate_mse(info.array, dec):.2f}" if dec is not None else "-"],
            ["PSNR (dB)", "-", psnr_txt(pe), psnr_txt(pd_) if pd_ is not None else "-"],
            ["NPCR % (uji 1 piksel)", "-", f"{sp['npcr']:.6f}", "-"],
            ["UACI % (uji 1 piksel)", "-", f"{sp['uaci']:.6f}", "-"],
            ["Waktu (ms)", "-", f"{S['t_enc']:.1f}", f"{S['t_dec']:.1f}" if dec is not None else "-"]])
        st.markdown(f'<div class="vs">Uji: 1 nilai piksel diubah (indeks {sp["index"]}, {sp["old"]}→{sp["new"]}) → hanya <b>{sp["changed"]} dari {sp["total"]:,}</b> '
                    f'nilai ciphertext berubah (1 blok). Acuan acak ideal: NPCR ≈ {ia.NPCR_IDEAL}%, UACI ≈ {ia.UACI_IDEAL}%. '
                    'Hill linear tanpa difusi antarblok, bukan avalanche effect seperti AES. Histogram tidak dijamin rata.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="vs">Entropy, MSE, PSNR, NPCR, UACI muncul setelah Encrypt.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- verifikasi (bagian 8)
with rowC[0].container(border=True):
    tema.judul("Decryption verification")
    if dec is not None:
        v = ia.verify_decryption(info.array, dec)
        tema.chips([("total px", f"{v['total']:,}", ""), ("identik", f"{v['same']:,}", "ok"), ("beda", f"{v['diff']:,}", "ok" if v["diff"] == 0 else "bad"),
                    ("kesamaan", f"{v['percent']:.2f}%", "")])
        st.markdown('<div class="ok-banner">SUCCESS — Original image successfully recovered.</div>' if v["success"]
                    else f'<div class="bad-banner">GAGAL — {v["diff"]:,} piksel berbeda.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="vs">Perbandingan piksel demi piksel muncul setelah Decrypt.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- matematika (bagian 4)
with rowC[1].container(border=True):
    tema.judul("Math · blok ke-1 (dari gambar Anda)")
    if sig:
        t = hc.block_trace(info.array, K, Kinv, 4)
        b = t[0]
        enc_l = [f"C{i + 1}=" + "+".join(f"{K[i][j]}·{b['P'][j]}" for j in range(n)) + f"={b['KP'][i]} → {b['C'][i]}" for i in range(n)]
        dec_l = [f"P{i + 1}=" + "+".join(f"{Kinv[i][j]}·{b['C'][j]}" for j in range(n)) + f"={b['KinvC'][i]} → {b['Pdec'][i]}" for i in range(n)]
        tema.pre("C = K·P mod 256\n" + "\n".join(enc_l) + "\nP = K⁻¹·C mod 256\n" + "\n".join(dec_l))
    else:
        st.markdown('<div class="vs">Muncul setelah gambar dimuat dan kunci valid.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- analisis piksel (bagian 11)
with rowC[2].container(border=True):
    tema.judul("Pixel analysis · 4 blok pertama")
    if sig:
        tema.tabel(["Blok", "P", "K·P", "C = mod 256", "P' (dekrip)"], [[r["blok"], r["P"], r["KP"], r["C"], r["Pdec"]] for r in t])
        st.markdown(f'<div class="vs">Blok = {n} angka berurutan ({"R,G,B,R,G,B,…" if info.channels == 3 else "piksel berurutan"}); sisa blok diberi padding nol: '
                    f'{hc.hill_encrypt(info.array, K).meta["padding"]} nilai pada gambar ini.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="vs">Muncul setelah gambar dimuat dan kunci valid.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- keterbatasan
with rowC[3].container(border=True):
    tema.judul("Keterbatasan Hill Cipher")
    kpa = S.get("kpa", "?") if enc is not None else None
    demo = "" if enc is None else ("<li><b>Demo:</b> kunci berhasil dipulihkan dari " + str(n) + " blok known-plaintext ✅</li>" if kpa is True
                                   else "<li>Demo known-plaintext: tidak ada blok yang dapat diinvers pada gambar ini.</li>")
    st.markdown('<ul class="k"><li><b>Linear</b> (C = K·P): struktur plaintext terbawa ke ciphertext.</li>'
                '<li><b>Known-plaintext attack</b>: K = C·P⁻¹ mod 256 dari n pasang blok.</li>'
                '<li><b>Tanpa difusi antarblok</b>: blok sama → ciphertext sama (mirip ECB), pola bisa bocor.</li>'
                '<li>Kunci 2×2 hanya 4 byte (≤ 2³²): mudah di-brute-force.</li>'
                '<li>Untuk belajar, bukan pengamanan data nyata.</li>' + demo + '</ul>', unsafe_allow_html=True)

# ---------------------------------------------------------------- download + detail (bagian 12)
rowD[0].markdown('<div class="ct" style="padding-top:.5rem">⬇ Download</div>', unsafe_allow_html=True)
rowD[1].download_button("Encrypted PNG", ip.array_to_png_bytes(enc.image) if enc else b"", "encrypted.png", "image/png", disabled=enc is None, width="stretch")
rowD[2].download_button("Decrypted PNG", ip.array_to_png_bytes(dec) if dec is not None else b"", "decrypted.png", "image/png", disabled=dec is None, width="stretch")
rowD[3].download_button("Analisis CSV", ia.analysis_table(info.array, enc.image, dec, sp).to_csv(index=False).encode() if enc else b"", "analisis.csv", "text/csv", disabled=enc is None, width="stretch")
rowD[4].download_button("Ciphertext .hill", hc.pack_ciphertext(enc.flat, enc.meta) if enc else b"", "ciphertext.hill", "application/octet-stream", disabled=enc is None, width="stretch")
with rowD[5].popover("📐 Invers K", width="stretch"):
    if valid:
        st.markdown(f"det(K) = **{det}** → det mod 256 = **{det % 256}**, gcd = **{g}**")
        st.markdown(f"Extended Euclidean: det⁻¹ = **{inv_det}** (cek: {det % 256}×{inv_det} mod 256 = {(det % 256) * inv_det % 256})")
        st.latex(r"\mathrm{adj}(K)=" + bmat(mm.matrix_adjugate(K)))
        st.latex(r"K^{-1}=\det^{-1}\cdot\mathrm{adj}(K)\bmod 256=" + bmat(Kinv))
        st.latex(r"K\cdot K^{-1}\bmod 256=" + bmat(mm.mat_mul_mod(K, Kinv)))
    else:
        st.error("Kunci tidak valid, invers tidak ada.")
with rowD[6].popover("📂 Dekripsi file .hill", width="stretch"):
    st.caption("Memakai matriks kunci yang sedang aktif.")
    hf = st.file_uploader("File .hill", type=["hill"], key="hill_up")
    if hf:
        try:
            flat, meta = hc.unpack_ciphertext(hf.getvalue())
            if not valid:
                raise ValueError("Matriks kunci saat ini tidak valid.")
            if meta["block_size"] != n:
                raise ValueError(f"File memakai blok {meta['block_size']}×{meta['block_size']}; ubah ukuran matriks.")
            st.image(hc.hill_decrypt(flat, Kinv, meta), caption=f"{meta['width']}×{meta['height']} {meta['mode']}. Kunci salah → derau.")
        except ValueError as e:
            st.error(str(e))
