"""Membaca/validasi gambar dan mengubahnya menjadi blok piksel untuk Hill Cipher.

Pengelompokan blok: gambar diratakan baris demi baris. RGB berurutan R,G,B,R,G,B,...
lalu dipotong menjadi blok berisi n angka. Jika jumlah angka bukan kelipatan n,
ditambah `padding` nol di akhir (jumlahnya disimpan di metadata, sehingga bisa dibuang).
"""
import io
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

EXT = {"png", "jpg", "jpeg", "bmp"}
FORMAT = {"PNG", "JPEG", "BMP"}
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 4_000_000


class ImageValidationError(ValueError):
    pass


@dataclass
class ImageInfo:
    name: str
    fmt: str
    width: int
    height: int
    channels: int
    mode: str          # "RGB" atau "Grayscale"
    pixels: int
    size_bytes: int
    array: np.ndarray  # uint8, (H,W) atau (H,W,3)
    note: str = ""


def load_image(data: bytes, filename: str) -> ImageInfo:
    ext = Path(filename).suffix.lower().lstrip(".")
    if ext not in EXT:
        raise ImageValidationError("Format file tidak didukung. Gunakan PNG, JPG, JPEG, atau BMP.")
    if not data:
        raise ImageValidationError("File kosong.")
    if len(data) > MAX_BYTES:
        raise ImageValidationError(f"File terlalu besar (maks {MAX_BYTES // 1024 // 1024} MB).")
    try:
        im = Image.open(io.BytesIO(data))
        fmt = im.format
        im.load()
    except Exception:
        raise ImageValidationError("File rusak atau bukan gambar yang valid.")
    if fmt not in FORMAT:
        raise ImageValidationError("Isi file bukan PNG, JPEG, atau BMP.")
    note = ""
    try:
        if im.mode in ("L", "1"):
            arr, mode = np.array(im.convert("L"), dtype=np.uint8), "Grayscale"
        else:
            if "A" in im.mode or (im.mode == "P" and "transparency" in im.info):
                note = "Kanal transparansi (alpha) dibuang."
            arr, mode = np.array(im.convert("RGB"), dtype=np.uint8), "RGB"
    except Exception:
        raise ImageValidationError("Mode warna gambar tidak dapat diproses.")
    h, w = arr.shape[:2]
    if w * h > MAX_PIXELS:
        raise ImageValidationError(f"Gambar terlalu besar ({w * h:,} piksel, maks {MAX_PIXELS:,}).")
    return ImageInfo(filename, fmt, w, h, 1 if arr.ndim == 2 else 3, mode, w * h, len(data), arr, note)


def image_to_pixel_matrix(arr: np.ndarray, n: int):
    """Ratakan gambar -> blok (jumlah_blok, n) bertipe int64 + jumlah padding."""
    flat = np.ascontiguousarray(arr, dtype=np.uint8).reshape(-1)
    pad = (-flat.size) % n
    if pad:
        flat = np.concatenate([flat, np.zeros(pad, np.uint8)])
    return flat.astype(np.int64).reshape(-1, n), int(pad)


def pixel_matrix_to_image(blocks: np.ndarray, shape, pad: int) -> np.ndarray:
    flat = blocks.reshape(-1).astype(np.uint8)
    return flat[: flat.size - pad].reshape(shape)


def array_to_png_bytes(arr: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return buf.getvalue()


def make_sample_image(w: int = 240, h: int = 160) -> np.ndarray:
    """Gambar contoh sintetis (langit, matahari, bukit, rumah) untuk demo/laporan."""
    y, x = np.mgrid[0:h, 0:w]
    img = np.zeros((h, w, 3), np.uint8)
    img[..., 0] = 90 + 60 * y // h
    img[..., 1] = 150 + 70 * y // h
    img[..., 2] = 235 - 40 * y // h
    img[((x - 190) ** 2 + (y - 35) ** 2) < 22 ** 2] = (255, 210, 60)
    img[y > 105 + 14 * np.sin(x / 22.0)] = (70, 160, 80)
    img[(x > 60) & (x < 120) & (y > 80) & (y < 125)] = (200, 90, 70)
    img[(x > 52) & (x < 128) & (y > 62) & (y <= 80) & ((y - 62) * 38 > np.abs(x - 90) * 18 * 0 + (np.abs(x - 90)) * 18)] = (120, 50, 40)
    img[(x > 82) & (x < 98) & (y > 98) & (y < 125)] = (250, 240, 200)
    return img
