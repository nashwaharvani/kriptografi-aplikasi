import io
import math

import numpy as np
import pytest
from PIL import Image
from modules import hill_cipher as hc
from modules import image_analysis as ia
from modules import image_processing as ip
from modules import matrix_math as mm

K2 = [[3, 3], [2, 5]]


def file_bytes(mode, fmt, size=(9, 7)):
    im = Image.fromarray(np.random.default_rng(0).integers(0, 256, (size[1], size[0]) + ((4,) if mode == "RGBA" else (3,) if mode == "RGB" else ()), dtype=np.uint8), mode)
    b = io.BytesIO()
    im.save(b, format=fmt)
    return b.getvalue()


@pytest.mark.parametrize("fmt,ext", [("PNG", "png"), ("JPEG", "jpg"), ("BMP", "bmp")])
def test_load_rgb(fmt, ext):
    info = ip.load_image(file_bytes("RGB", fmt), f"a.{ext}")
    assert info.mode == "RGB" and info.channels == 3 and info.array.shape == (7, 9, 3) and info.pixels == 63


def test_load_grayscale_dan_rgba():
    g = ip.load_image(file_bytes("L", "PNG"), "g.png")
    assert g.mode == "Grayscale" and g.array.ndim == 2
    a = ip.load_image(file_bytes("RGBA", "PNG"), "a.png")
    assert a.mode == "RGB" and a.note


@pytest.mark.parametrize("data,name", [(b"", "a.png"), (b"bukan gambar", "a.png"), (file_bytes("RGB", "PNG"), "a.gif"), (file_bytes("RGB", "PNG"), "tanpa_ekstensi")])
def test_validasi_file(data, name):
    with pytest.raises(ip.ImageValidationError):
        ip.load_image(data, name)


def test_validasi_terlalu_besar(monkeypatch):
    monkeypatch.setattr(ip, "MAX_PIXELS", 10)
    with pytest.raises(ip.ImageValidationError):
        ip.load_image(file_bytes("RGB", "PNG"), "a.png")


def test_pixel_matrix_dan_padding():
    blocks, pad = ip.image_to_pixel_matrix(np.arange(9, dtype=np.uint8).reshape(3, 3), 2)
    assert blocks.shape == (5, 2) and pad == 1 and blocks[-1].tolist() == [8, 0]
    assert ip.pixel_matrix_to_image(blocks, (3, 3), pad).tolist() == [[0, 1, 2], [3, 4, 5], [6, 7, 8]]


def test_png_bytes_bisa_dibaca_ulang():
    img = np.random.default_rng(2).integers(0, 256, (6, 5, 3), dtype=np.uint8)
    assert np.array_equal(ip.load_image(ip.array_to_png_bytes(img), "x.png").array, img)


def test_entropy():
    assert ia.calculate_entropy(np.zeros((8, 8), np.uint8)) == 0
    assert ia.calculate_entropy(np.arange(256, dtype=np.uint8)) == pytest.approx(8)
    assert ia.calculate_entropy(np.array([0, 1] * 8, np.uint8)) == pytest.approx(1)


def test_mse_psnr():
    a = np.zeros((4, 4), np.uint8)
    b = np.full((4, 4), 10, np.uint8)
    assert ia.calculate_mse(a, b) == 100
    assert ia.calculate_psnr(a, b) == pytest.approx(10 * math.log10(255 ** 2 / 100))
    assert ia.calculate_psnr(a, a) == math.inf


def test_npcr_uaci():
    a = np.zeros(100, np.uint8)
    b = a.copy(); b[:10] = 255
    assert ia.calculate_npcr(a, a) == 0 and ia.calculate_uaci(a, a) == 0
    assert ia.calculate_npcr(a, b) == pytest.approx(10)
    assert ia.calculate_uaci(a, b) == pytest.approx(10)


def test_verifikasi_dekripsi():
    img = np.random.default_rng(3).integers(0, 256, (5, 5, 3), dtype=np.uint8)
    v = ia.verify_decryption(img, img.copy())
    assert v["success"] and v["diff"] == 0 and v["percent"] == 100
    x = img.copy(); x[0, 0, 0] ^= 1; x[2, 2, 1] ^= 1
    v = ia.verify_decryption(img, x)
    assert not v["success"] and v["diff"] == 2 and v["total"] == 25
    assert not ia.verify_decryption(img, img[:4])["success"]


def test_pixel_demi_pixel_setelah_roundtrip():
    img = ip.make_sample_image(31, 17)
    e = hc.hill_encrypt(img, K2)
    d = hc.hill_decrypt(e.flat, mm.matrix_inverse_mod(K2), e.meta)
    assert ia.verify_decryption(img, d)["success"]


def test_uji_satu_piksel_dan_tabel_metrik():
    img = ip.make_sample_image(40, 30)
    sp = ia.single_pixel_test(img, K2)
    assert sp["changed"] == 2 and sp["npcr"] == pytest.approx(2 / sp["total"] * 100)   # hanya 1 blok (2 byte) berubah
    e = hc.hill_encrypt(img, K2)
    d = hc.hill_decrypt(e.flat, mm.matrix_inverse_mod(K2), e.meta)
    tabel = ia.analysis_table(img, e.image, d, sp)
    assert {"NPCR %", "UACI %", "MSE (Original vs Decrypted)"} <= set(tabel["Metrik"])
    assert tabel.set_index("Metrik").loc["Piksel berbeda (Original vs Decrypted)", "Nilai"] == 0
