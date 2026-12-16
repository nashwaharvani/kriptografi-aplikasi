"""Hill Cipher modulo 256 untuk citra: C = K·P mod 256, P = K⁻¹·C mod 256."""
import json
import struct
from dataclasses import dataclass

import numpy as np

from modules import matrix_math as mm
from modules.image_processing import image_to_pixel_matrix, pixel_matrix_to_image

MAGIC = b"HL56"
KUNCI_META = {"block_size", "padding", "length", "shape", "mode", "height", "width", "channels"}


@dataclass
class EncryptionResult:
    flat: np.ndarray    # ciphertext lengkap (termasuk padding), uint8 1D
    image: np.ndarray   # ciphertext untuk ditampilkan (tanpa padding), bentuk = gambar asli
    meta: dict


def _apply(blocks: np.ndarray, K) -> np.ndarray:
    """Hitung K·P (mod 256) untuk semua blok sekaligus; blok = vektor kolom P."""
    return (blocks @ np.asarray(K, dtype=np.int64).T) % 256


def hill_encrypt(arr: np.ndarray, K) -> EncryptionResult:
    n = len(K)
    if not mm.gcd_validation(K)[0]:
        raise ValueError("Matriks kunci tidak valid: gcd(det(K), 256) harus 1.")
    blocks, pad = image_to_pixel_matrix(arr, n)
    flat = _apply(blocks, K).reshape(-1).astype(np.uint8)
    h, w = arr.shape[:2]
    meta = {"format": "HILL-CIPHER-LAB", "version": 1, "modulus": 256, "block_size": n,
            "height": int(h), "width": int(w), "channels": 1 if arr.ndim == 2 else 3,
            "mode": "Grayscale" if arr.ndim == 2 else "RGB",
            "shape": [int(s) for s in arr.shape], "length": int(arr.size), "padding": int(pad)}
    return EncryptionResult(flat, flat[: arr.size].reshape(arr.shape), meta)


def hill_decrypt(flat: np.ndarray, K_inv, meta: dict) -> np.ndarray:
    n = meta["block_size"]
    if len(K_inv) != n:
        raise ValueError(f"Ukuran kunci ({len(K_inv)}) tidak sama dengan ukuran blok ciphertext ({n}).")
    if flat.size != meta["length"] + meta["padding"] or flat.size % n:
        raise ValueError("Panjang ciphertext tidak cocok dengan metadata.")
    blocks = _apply(flat.astype(np.int64).reshape(-1, n), K_inv)
    return pixel_matrix_to_image(blocks, tuple(meta["shape"]), meta["padding"])


def pack_ciphertext(flat: np.ndarray, meta: dict) -> bytes:
    """Format file .hill: 'HL56' + panjang header (4 byte) + header JSON + ciphertext mentah."""
    head = json.dumps(meta).encode()
    return MAGIC + struct.pack(">I", len(head)) + head + flat.tobytes()


def unpack_ciphertext(data: bytes):
    if data[:4] != MAGIC or len(data) < 8:
        raise ValueError("Bukan file ciphertext Hill Cipher Lab (.hill).")
    (hl,) = struct.unpack(">I", data[4:8])
    try:
        meta = json.loads(data[8:8 + hl].decode())
    except Exception:
        raise ValueError("Header metadata rusak.")
    if not KUNCI_META <= set(meta):
        raise ValueError("Metadata tidak lengkap.")
    flat = np.frombuffer(data[8 + hl:], dtype=np.uint8)
    if flat.size != meta["length"] + meta["padding"]:
        raise ValueError("Panjang ciphertext tidak cocok dengan metadata.")
    return flat, meta


def block_trace(arr: np.ndarray, K, K_inv, count: int = 8):
    """Hitungan nyata beberapa blok pertama (untuk visualisasi & tabel analisis piksel)."""
    blocks, _ = image_to_pixel_matrix(arr, len(K))
    Km, Ki = np.array(K, np.int64), np.array(K_inv, np.int64)
    rows = []
    for i, p in enumerate(blocks[:count]):
        raw = Km @ p
        c = raw % 256
        raw_d = Ki @ c
        rows.append({"blok": i + 1, "P": p.tolist(), "KP": raw.tolist(), "C": c.tolist(),
                     "KinvC": raw_d.tolist(), "Pdec": (raw_d % 256).tolist()})
    return rows


def recover_key_known_plaintext(arr: np.ndarray, flat_cipher: np.ndarray, n: int, tries: int = 3000, seed: int = 0):
    """Serangan known-plaintext: pilih n blok (P, C) yang matriks P-nya punya invers mod 256,
    lalu K = C·P⁻¹ mod 256. Mengembalikan (K, indeks_blok) atau None."""
    import random
    P, _ = image_to_pixel_matrix(arr, n)
    C = flat_cipher.astype(np.int64).reshape(-1, n)
    if len(P) < n:
        return None
    rng = random.Random(seed)
    for _ in range(tries):
        idx = rng.sample(range(len(P)), n)
        Pm = P[idx].T.tolist()
        if mm.gcd_validation(Pm)[0]:
            return mm.mat_mul_mod(C[idx].T.tolist(), mm.matrix_inverse_mod(Pm)), idx
    return None
