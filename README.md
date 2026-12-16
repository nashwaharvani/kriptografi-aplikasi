# HILL CIPHER LAB
**Image Encryption & Decryption Using Hill Cipher Modulo 256** (UAS Kriptografi)

Aplikasi Streamlit **satu layar tanpa scroll** (semua ukuran mengikuti tinggi layar; diuji di 1366×768, 1536×730, dan 1920×1080). Hanya satu algoritma: **Hill Cipher mod 256** (C = K·P mod 256, P = K⁻¹·C mod 256), blok 2×2 dan 3×3, citra RGB dan Grayscale.

## Menjalankan
```
python -m venv .venv
.venv\Scripts\activate          # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```
Tes: `pytest` · Laporan: buka `laporan.ipynb` (Run All).

## Struktur
| File | Isi |
|---|---|
| `app.py` | Dashboard satu layar (gambar, kunci, histogram, metrik, verifikasi, matematika, download) |
| `tema.py` | Tema dark navy + komponen kartu |
| `modules/matrix_math.py` | determinan, gcd, Extended Euclidean, adjugate, invers mod 256, generator kunci |
| `modules/hill_cipher.py` | enkripsi/dekripsi blok, metadata, format `.hill`, demo known-plaintext |
| `modules/image_processing.py` | baca & validasi gambar, blok piksel, padding |
| `modules/image_analysis.py` | entropy, MSE, PSNR, NPCR, UACI, verifikasi |
| `modules/visualization.py` | histogram & grafik Matplotlib |
| `tests/` | 50 tes pytest |

## Cara pengelompokan blok & padding
Gambar diratakan baris demi baris (RGB: R,G,B,R,G,B,…), dipotong menjadi blok n angka. Bila tidak habis dibagi n, ditambah nol di akhir; jumlah padding disimpan di metadata (file `.hill`) dan dibuang saat dekripsi.

## Catatan akademik
Hill Cipher linear dan tanpa difusi antarblok, sehingga rentan known-plaintext attack dan NPCR/UACI-nya rendah. Aplikasi ini untuk pembelajaran, bukan pengamanan data nyata.
