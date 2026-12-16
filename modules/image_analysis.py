"""Metrik evaluasi citra: entropy, MSE, PSNR, NPCR, UACI, dan verifikasi dekripsi."""
import math

import numpy as np
import pandas as pd

from modules.hill_cipher import hill_encrypt

NPCR_IDEAL, UACI_IDEAL = 99.6094, 33.4635   # nilai acuan untuk data acak 8-bit (literatur)


def calculate_entropy(arr: np.ndarray) -> float:
    """H(X) = -Σ p(x) log2 p(x), dihitung dari seluruh nilai 0..255."""
    c = np.bincount(np.asarray(arr).reshape(-1), minlength=256)
    p = c[c > 0] / c.sum()
    return float(-(p * np.log2(p)).sum())


def entropy_per_channel(arr: np.ndarray):
    return [calculate_entropy(arr)] if arr.ndim == 2 else [calculate_entropy(arr[..., i]) for i in range(3)]


def calculate_mse(a: np.ndarray, b: np.ndarray) -> float:
    d = a.astype(np.int64) - b.astype(np.int64)
    return float((d * d).mean())


def calculate_psnr(a: np.ndarray, b: np.ndarray) -> float:
    mse = calculate_mse(a, b)
    return math.inf if mse == 0 else 10 * math.log10(255 ** 2 / mse)


def calculate_npcr(c1: np.ndarray, c2: np.ndarray) -> float:
    return float((c1 != c2).mean() * 100)


def calculate_uaci(c1: np.ndarray, c2: np.ndarray) -> float:
    return float(np.abs(c1.astype(np.int64) - c2.astype(np.int64)).mean() / 255 * 100)


def verify_decryption(orig: np.ndarray, dec: np.ndarray) -> dict:
    """Bandingkan data piksel asli vs hasil dekripsi (bukan sekadar tampilan)."""
    if orig.shape != dec.shape:
        return {"total": int(np.prod(orig.shape[:2])), "same": 0, "diff": int(np.prod(orig.shape[:2])),
                "percent": 0.0, "success": False}
    beda = orig != dec
    if beda.ndim == 3:
        beda = beda.any(axis=2)
    total = int(beda.size)
    diff = int(beda.sum())
    return {"total": total, "same": total - diff, "diff": diff,
            "percent": (total - diff) / total * 100, "success": diff == 0}


def single_pixel_test(arr: np.ndarray, K) -> dict:
    """Ubah SATU nilai piksel (+1 mod 256), enkripsi keduanya dengan kunci sama, bandingkan ciphertext."""
    idx = arr.size // 2
    a2 = arr.copy().reshape(-1)
    old = int(a2[idx])
    a2[idx] = (old + 1) % 256
    c1, c2 = hill_encrypt(arr, K).flat, hill_encrypt(a2.reshape(arr.shape), K).flat
    return {"index": idx, "old": old, "new": (old + 1) % 256, "npcr": calculate_npcr(c1, c2),
            "uaci": calculate_uaci(c1, c2), "changed": int((c1 != c2).sum()), "total": int(c1.size)}


def analysis_table(orig, enc_img, dec, sp) -> pd.DataFrame:
    r = []
    for nama, a in (("Original", orig), ("Encrypted", enc_img), ("Decrypted", dec)):
        if a is None:
            continue
        ch = entropy_per_channel(a)
        r.append((f"Entropy {nama}", round(calculate_entropy(a), 6),
                  "per kanal: " + ", ".join(f"{e:.4f}" for e in ch)))
    r.append(("MSE (Original vs Encrypted)", round(calculate_mse(orig, enc_img), 6), ""))
    p = calculate_psnr(orig, enc_img)
    r.append(("PSNR dB (Original vs Encrypted)", "inf" if p == math.inf else round(p, 6), ""))
    if dec is not None:
        r.append(("MSE (Original vs Decrypted)", round(calculate_mse(orig, dec), 6), ""))
        p = calculate_psnr(orig, dec)
        r.append(("PSNR dB (Original vs Decrypted)", "inf" if p == math.inf else round(p, 6), "inf = identik"))
        v = verify_decryption(orig, dec)
        r.append(("Piksel berbeda (Original vs Decrypted)", v["diff"], f"dari {v['total']} piksel"))
    r.append(("NPCR %", round(sp["npcr"], 6), f"{sp['changed']} dari {sp['total']} nilai ciphertext berubah"))
    r.append(("UACI %", round(sp["uaci"], 6), "uji: 1 nilai piksel diubah"))
    return pd.DataFrame(r, columns=["Metrik", "Nilai", "Keterangan"])
