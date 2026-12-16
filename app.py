"""HILL CIPHER LAB - satu halaman.  Jalankan:  streamlit run app.py"""
import hashlib
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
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


def vek(v):
    return bmat([[x] for x in v])


def tampil(fig):
    st.pyplot(fig)
    plt.close(fig)


def fmt_psnr(p):
    return "∞ (identik)" if p == math.inf else f"{p:.2f} dB"


tema.hero()

# ============================================================ 1. IMAGE INPUT
tema.judul(1, "Image Input")
info = None
with st.container(border=True):
    c1, c2 = st.columns([3, 1])
    up = c1.file_uploader("Unggah citra (PNG, JPG, JPEG, BMP)", type=["png", "jpg", "jpeg", "bmp"])
    c2.write("")
    c2.write("")
    if c2.button("🖼️ Pakai gambar contoh", key="btn_sample", width="stretch"):
        S["use_sample"] = True
    try:
        if up:
            info = ip.load_image(up.getvalue(), up.name)
        elif S.get("use_sample"):
            info = ip.load_image(SAMPLE.read_bytes(), "contoh.png")
    except ip.ImageValidationError as e:
        st.error(f"❌ {e}")
    if info:
        a, b = st.columns([1, 2])
        a.image(info.array, caption="Preview citra asli", width="stretch")
        with b:
            r1 = st.columns(3)
            with r1[0]: tema.kartu("Nama file", info.name)
            with r1[1]: tema.kartu("Format", info.fmt)
            with r1[2]: tema.kartu("Ukuran file", f"{info.size_bytes / 1024:.1f} KB")
            r2 = st.columns(3)
            with r2[0]: tema.kartu("Dimensi", f"{info.width}×{info.height}", "lebar × tinggi (px)")
            with r2[1]: tema.kartu("Jumlah piksel", f"{info.pixels:,}")
            with r2[2]: tema.kartu("Mode · Kanal", f"{info.mode} · {info.channels}", "R,G,B" if info.channels == 3 else "intensitas")
            if info.note:
                st.warning(info.note)
    elif not up:
        st.info("Unggah gambar atau klik **Pakai gambar contoh** untuk memulai.")

# ============================================================ 2. MATRIX KEY
tema.judul(2, "Matrix Key Generator")
with st.container(border=True):
    a, b = st.columns(2)
    n = a.radio("Ukuran matriks", [2, 3], horizontal=True, format_func=lambda v: f"{v} × {v}", key="n")
    mode_kunci = b.radio("Metode pengisian kunci", ["Manual", "Otomatis"], horizontal=True, key="mode_kunci")
    if mode_kunci == "Manual":
        K = []
        for i in range(n):
            row, cols = [], st.columns(n)
            for j in range(n):
                row.append(int(cols[j].number_input(f"K[{i + 1},{j + 1}]", 0, 255, DEFAULT_KEY[n][i][j], 1, key=f"k{n}_{i}_{j}")))
            K.append(row)
    else:
        if st.button("🎲 Generate kunci baru", key="btn_gen") or f"auto{n}" not in S:
            S[f"auto{n}"] = mm.generate_valid_key(n)
        K = S[f"auto{n}"]

    valid, det, g = mm.gcd_validation(K)
    Kinv = mm.matrix_inverse_mod(K) if valid else None
    inv_det = mm.modular_inverse(det % 256) if valid else None
    cs = st.columns(5)
    with cs[0]: tema.kartu("Determinan", det, "det(K) eksak")
    with cs[1]: tema.kartu("det mod 256", det % 256)
    with cs[2]: tema.kartu("GCD(det, 256)", g, "harus 1")
    with cs[3]: tema.kartu("Status", "VALID" if valid else "TIDAK VALID", "", "ok" if valid else "bad")
    with cs[4]: tema.kartu("det⁻¹ mod 256", inv_det if valid else "-", "", "pp")
    m1, m2 = st.columns(2)
    m1.markdown("**Matriks K**")
    m1.latex("K=" + bmat(K))
    m2.markdown("**Matriks invers K⁻¹ (mod 256)**")
    if valid:
        m2.latex(r"K^{-1}=" + bmat(Kinv))
    else:
        st.error(f"Matriks tidak valid: gcd(det(K), 256) = {g} ≠ 1 (determinan {det} bersifat "
                 f"{'genap' if det % 2 == 0 else 'tidak relatif prima dengan 256'}). Ubah elemen matriks. Tombol enkripsi dinonaktifkan.")
    if valid:
        with st.expander("Langkah menghitung invers matriks modulo 256"):
            adj = mm.matrix_adjugate(K)
            st.markdown(f"1. det(K) = **{det}**, sehingga det mod 256 = **{det % 256}** dan gcd(det, 256) = **{g}** → punya invers.")
            st.markdown(f"2. Invers determinan (Extended Euclidean): det⁻¹ = **{inv_det}**, cek: {det % 256} × {inv_det} mod 256 = **{(det % 256) * inv_det % 256}**.")
            st.latex(r"\mathrm{adj}(K)=" + bmat(adj))
            st.latex(r"K^{-1}=\det^{-1}\cdot\mathrm{adj}(K)\bmod 256=" + bmat(Kinv))
            st.markdown("3. Cek: K · K⁻¹ mod 256 = " + ("**matriks identitas ✅**" if mm.is_identity_mod(mm.mat_mul_mod(K, Kinv)) else "**bukan identitas ❌**"))
            st.latex(bmat(mm.mat_mul_mod(K, Kinv)))

sig = None
if info and valid:
    sig = (info.name, info.size_bytes, hashlib.md5(info.array.tobytes()).hexdigest(), n, tuple(map(tuple, K)))
if S.get("sig") != sig:
    S["sig"] = sig
    for k in ("enc", "dec", "sp"):
        S.pop(k, None)

# ============================================================ 3. MATH VISUALIZATION
tema.judul(3, "Mathematical Visualization")
with st.container(border=True):
    t1, t2 = st.columns(2)
    t1.latex(r"C=(K\times P)\bmod 256")
    t2.latex(r"P=(K^{-1}\times C)\bmod 256")
    st.caption("K = matriks kunci · P = vektor piksel asli · C = vektor piksel terenkripsi · K⁻¹ = invers K modulo 256. "
               "Gambar diratakan, lalu setiap n angka berurutan menjadi satu vektor P (pada RGB: urutan R,G,B,R,G,B,…).")
    if sig:
        tr = hc.block_trace(info.array, K, Kinv, 8)
        t = tr[0]
        e1, e2 = st.columns(2)
        with e1:
            st.markdown("**Enkripsi blok ke-1 (dari gambar Anda)**")
            st.latex(bmat(K) + vek(t["P"]) + "=" + vek(t["KP"]) + r"\equiv" + vek(t["C"]) + r"\pmod{256}")
            st.code("\n".join(f"C{i + 1} = " + " + ".join(f"{K[i][j]}·{t['P'][j]}" for j in range(n)) + f" = {t['KP'][i]}  →  {t['KP'][i]} mod 256 = {t['C'][i]}" for i in range(n)))
        with e2:
            st.markdown("**Dekripsi blok ke-1 (memakai K⁻¹)**")
            st.latex(bmat(Kinv) + vek(t["C"]) + "=" + vek(t["KinvC"]) + r"\equiv" + vek(t["Pdec"]) + r"\pmod{256}")
            st.code("\n".join(f"P{i + 1} = " + " + ".join(f"{Kinv[i][j]}·{t['C'][j]}" for j in range(n)) + f" = {t['KinvC'][i]}  →  {t['KinvC'][i]} mod 256 = {t['Pdec'][i]}" for i in range(n)))
    else:
        st.info("Contoh perhitungan muncul setelah gambar diunggah dan matriks kunci valid.")

# ============================================================ 4. ACTIONS
tema.judul(4, "Encrypt & Decrypt")
ba, bb = st.columns(2)
if ba.button("🔒 Encrypt Image", type="primary", disabled=sig is None, key="btn_enc", width="stretch"):
    S["enc"] = hc.hill_encrypt(info.array, K)
    S["sp"] = ia.single_pixel_test(info.array, K)
    S.pop("dec", None)
if bb.button("🔓 Decrypt Image", disabled="enc" not in S, key="btn_dec", width="stretch"):
    S["dec"] = hc.hill_decrypt(S["enc"].flat, Kinv, S["enc"].meta)
enc, dec, sp = S.get("enc"), S.get("dec"), S.get("sp")
if sig is None:
    st.caption("Tombol aktif setelah ada gambar dan matriks kunci yang valid.")

# ============================================================ 5. IMAGE COMPARISON
tema.judul(5, "Image Comparison")
with st.container(border=True):
    cols = st.columns(3)
    paneli = [("Original Image", info.array if info else None, info.size_bytes if info else 0, "Citra masukan."),
              ("Encrypted Image", enc.image if enc else None, 0, "C = K·P mod 256 (padding tidak ditampilkan)."),
              ("Decrypted Image", dec, 0, "P = K⁻¹·C mod 256.")]
    for col, (judul, arr, size, ket) in zip(cols, paneli):
        with col:
            st.markdown(f"**{judul}**")
            if arr is None:
                st.info("Belum tersedia.")
                continue
            if size == 0:
                size = len(ip.array_to_png_bytes(arr))
            st.image(arr, width="stretch")
            st.caption(f"{judul.split()[0].lower()} · {arr.shape[1]}×{arr.shape[0]} px · {size / 1024:.1f} KB (PNG) · {ket}")

# ============================================================ 6. VERIFICATION
tema.judul(6, "Decryption Verification (pixel-by-pixel)")
with st.container(border=True):
    if dec is not None:
        v = ia.verify_decryption(info.array, dec)
        vc = st.columns(4)
        with vc[0]: tema.kartu("Total piksel", f"{v['total']:,}")
        with vc[1]: tema.kartu("Piksel identik", f"{v['same']:,}", "", "ok")
        with vc[2]: tema.kartu("Piksel berbeda", f"{v['diff']:,}", "", "ok" if v["diff"] == 0 else "bad")
        with vc[3]: tema.kartu("Kesamaan", f"{v['percent']:.4f}%")
        if v["success"]:
            st.success("SUCCESS — Original image successfully recovered.")
        else:
            st.error(f"GAGAL — {v['diff']:,} piksel berbeda dari citra asli.")
    else:
        st.info("Tekan **Encrypt Image** lalu **Decrypt Image** untuk verifikasi.")

# ============================================================ 7. HISTOGRAM
tema.judul(7, "Histogram Analysis")
with st.container(border=True):
    if enc is not None:
        imgs = {"Original": info.array, "Encrypted": enc.image}
        if dec is not None:
            imgs["Decrypted"] = dec
        tampil(viz.histogram_figure(imgs))
        uniq = {k: int(len(np.unique(a))) for k, a in imgs.items()}
        st.markdown("Jumlah nilai intensitas berbeda yang muncul (dari 256): " + ", ".join(f"**{k}** {u}" for k, u in uniq.items()) + ".")
        st.caption("Histogram Hill Cipher tidak dijamin rata. Pada gambar dengan banyak area seragam, pola histogram dapat tetap "
                   "terlihat karena blok yang sama menghasilkan ciphertext yang sama (cipher tanpa difusi antarblok). Histogram "
                   "hasil dekripsi harus sama dengan histogram asli.")
    else:
        st.info("Histogram muncul setelah enkripsi.")

# ============================================================ 8. STATISTICS
tema.judul(8, "Statistical Analysis")
with st.container(border=True):
    if enc is not None:
        eo, ee = ia.calculate_entropy(info.array), ia.calculate_entropy(enc.image)
        ed = ia.calculate_entropy(dec) if dec is not None else None
        mse_e, psnr_e = ia.calculate_mse(info.array, enc.image), ia.calculate_psnr(info.array, enc.image)
        mc = st.columns(4)
        with mc[0]: tema.kartu("Entropy asli", f"{eo:.4f}", "bit/nilai, maks 8")
        with mc[1]: tema.kartu("Entropy terenkripsi", f"{ee:.4f}", "", "pp")
        with mc[2]: tema.kartu("Entropy terdekripsi", f"{ed:.4f}" if ed is not None else "-")
        with mc[3]: tema.kartu("MSE asli vs enkripsi", f"{mse_e:.2f}")
        md = st.columns(4)
        with md[0]: tema.kartu("PSNR asli vs enkripsi", fmt_psnr(psnr_e))
        with md[1]: tema.kartu("MSE asli vs dekripsi", f"{ia.calculate_mse(info.array, dec):.2f}" if dec is not None else "-", "", "ok")
        with md[2]: tema.kartu("NPCR (uji 1 piksel)", f"{sp['npcr']:.4f}%", f"ideal acak ≈ {ia.NPCR_IDEAL}%")
        with md[3]: tema.kartu("UACI (uji 1 piksel)", f"{sp['uaci']:.4f}%", f"ideal acak ≈ {ia.UACI_IDEAL}%")
        g1, g2 = st.columns(2)
        with g1:
            tampil(viz.bar_figure(["Asli", "Enkripsi"] + (["Dekripsi"] if ed is not None else []), [eo, ee] + ([ed] if ed is not None else []),
                                  "Entropy", "bit", ymax=8.5))
        with g2:
            tampil(viz.bar_figure(["NPCR %", "UACI %"], [sp["npcr"], sp["uaci"]], "NPCR & UACI vs acuan acak ideal (garis oranye)", "%",
                                  refs=[ia.NPCR_IDEAL, ia.UACI_IDEAL], ymax=105))
        arah = "naik" if ee > eo + 0.05 else "turun" if ee < eo - 0.05 else "hampir sama"
        st.markdown(f"- **Entropy** {arah}: {eo:.4f} → {ee:.4f} (maksimum 8). Entropy hanya menghitung sebaran nilai, bukan struktur spasial.")
        st.markdown(f"- **NPCR/UACI**: satu nilai piksel (indeks {sp['index']}, {sp['old']} → {sp['new']}) diubah dengan kunci yang sama. "
                    f"Hanya **{sp['changed']} dari {sp['total']:,}** nilai ciphertext berubah, karena perubahan hanya memengaruhi satu blok ({n} angka). "
                    "Ini sifat Hill Cipher yang linear dan tidak punya difusi antarblok, **bukan** avalanche effect seperti pada AES.")
        with st.expander("Rumus yang dipakai"):
            st.latex(r"H(X)=-\sum p(x)\log_2 p(x)\qquad MSE=\frac{1}{MN}\sum (I-K)^2\qquad PSNR=10\log_{10}\frac{255^2}{MSE}")
            st.latex(r"NPCR=\frac{\sum D(i,j)}{M\times N}\times100\%\qquad UACI=\frac{1}{255\,MN}\sum|C_1-C_2|\times100\%")
    else:
        st.info("Statistik dihitung dari data gambar setelah enkripsi.")

# ============================================================ 9. PIXEL ANALYSIS
tema.judul(9, "Pixel Analysis (8 blok pertama)")
with st.container(border=True):
    if sig and enc is not None:
        rows = hc.block_trace(info.array, K, Kinv, 8)
        df = pd.DataFrame([{"Blok": r["blok"], "P (asli)": str(r["P"]), "K·P (sebelum mod)": str(r["KP"]),
                            "C = K·P mod 256": str(r["C"]), "K⁻¹·C (sebelum mod)": str(r["KinvC"]),
                            "P' (dekripsi)": str(r["Pdec"]), "Sama dengan P": r["P"] == r["Pdec"]} for r in rows])
        st.dataframe(df, hide_index=True, width="stretch")
    else:
        st.info("Tabel muncul setelah enkripsi.")

# ============================================================ 10. DOWNLOAD
tema.judul(10, "Download")
with st.container(border=True):
    d = st.columns(4)
    d[0].download_button("⬇️ Encrypted image (PNG)", ip.array_to_png_bytes(enc.image) if enc else b"", "encrypted.png", "image/png", disabled=enc is None, width="stretch")
    d[1].download_button("⬇️ Decrypted image (PNG)", ip.array_to_png_bytes(dec) if dec is not None else b"", "decrypted.png", "image/png", disabled=dec is None, width="stretch")
    csv = ia.analysis_table(info.array, enc.image, dec, sp).to_csv(index=False).encode() if enc else b""
    d[2].download_button("⬇️ Hasil analisis (CSV)", csv, "analisis.csv", "text/csv", disabled=enc is None, width="stretch")
    d[3].download_button("⬇️ Ciphertext + metadata (.hill)", hc.pack_ciphertext(enc.flat, enc.meta) if enc else b"", "ciphertext.hill", "application/octet-stream", disabled=enc is None, width="stretch")
    st.caption("PNG hanya untuk dilihat. Untuk dekripsi ulang gunakan file **.hill** (berisi ciphertext lengkap beserta dimensi, mode warna, ukuran blok, dan padding).")
    with st.expander("Dekripsi dari file .hill (memakai matriks kunci di Bagian 2)"):
        hf = st.file_uploader("Unggah file .hill", type=["hill"], key="hill_up")
        if hf:
            try:
                flat, meta = hc.unpack_ciphertext(hf.getvalue())
                if not valid:
                    raise ValueError("Matriks kunci saat ini tidak valid.")
                if meta["block_size"] != n:
                    raise ValueError(f"File memakai blok {meta['block_size']}×{meta['block_size']}; pilih ukuran matriks yang sama.")
                st.image(hc.hill_decrypt(flat, Kinv, meta), caption=f"Hasil dekripsi ({meta['width']}×{meta['height']}, {meta['mode']}). Kunci salah → hasil berupa derau.", width="stretch")
            except ValueError as e:
                st.error(str(e))

# ============================================================ 11. LIMITATIONS
tema.judul(11, "Keterbatasan Keamanan Hill Cipher")
with st.container(border=True):
    st.markdown("""
- **Linear**: C = K·P. Akibatnya E(P₁ + P₂) = E(P₁) + E(P₂) (mod 256); struktur aljabar plaintext terbawa ke ciphertext.
- **Rentan known-plaintext attack**: bila penyerang punya n pasangan blok (P, C) dengan matriks P yang punya invers modulo 256, kuncinya langsung diperoleh dari K = C·P⁻¹ mod 256.
- **Tidak ada difusi antarblok**: blok plaintext yang sama selalu menjadi ciphertext yang sama (mirip ECB), sehingga pola gambar dapat bocor; perubahan 1 piksel hanya memengaruhi satu blok.
- **Ruang kunci kecil untuk 2×2**: hanya 4 elemen 8-bit (≤ 2³² kemungkinan), mudah di-brute-force.
- Hill Cipher bersifat **edukatif**; untuk data nyata gunakan cipher modern (misalnya AES-GCM). Aplikasi ini sengaja hanya memakai satu algoritma dan tidak menambah algoritma lain untuk menutupi kelemahan tersebut.
""")
    with st.expander("Demo nyata: memulihkan kunci dengan known-plaintext attack"):
        if enc is not None:
            hasil = hc.recover_key_known_plaintext(info.array, enc.flat, n)
            if hasil:
                Kr, idx = hasil
                st.markdown(f"Dari {n} pasangan blok acak (indeks blok {idx}), penyerang menghitung K = C·P⁻¹ mod 256:")
                st.latex(r"K_{\text{hasil serangan}}=" + bmat(Kr))
                st.success("Kunci berhasil dipulihkan — sama dengan kunci asli ✅" if Kr == K else "Kunci hasil serangan berbeda dari kunci asli.")
            else:
                st.warning("Tidak ditemukan n blok dengan matriks P yang dapat diinvers pada gambar ini.")
        else:
            st.info("Tekan Encrypt Image terlebih dahulu.")
