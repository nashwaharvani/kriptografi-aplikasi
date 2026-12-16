import numpy as np
import pytest
from modules import hill_cipher as hc
from modules import matrix_math as mm

K2 = [[3, 3], [2, 5]]
K3 = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]
rng = np.random.default_rng(1)


def rand_img(*shape):
    return rng.integers(0, 256, shape, dtype=np.uint8)


def test_enkripsi_blok_manual():
    # C = K·P mod 256 dihitung tangan: 3·72+3·101 = 519 -> 7 ; 2·72+5·101 = 649 -> 137
    e = hc.hill_encrypt(np.array([[72, 101]], np.uint8), K2)
    assert e.flat.tolist() == [7, 137]


def test_dekripsi_blok():
    e = hc.hill_encrypt(np.array([[72, 101]], np.uint8), K2)
    assert hc.hill_decrypt(e.flat, mm.matrix_inverse_mod(K2), e.meta).tolist() == [[72, 101]]


@pytest.mark.parametrize("K", [K2, K3])
@pytest.mark.parametrize("shape", [(10, 12), (9, 7, 3), (11, 13, 3), (1, 1), (1, 1, 3), (5, 3)])
def test_roundtrip_identik(K, shape):
    img = rand_img(*shape)
    e = hc.hill_encrypt(img, K)
    d = hc.hill_decrypt(e.flat, mm.matrix_inverse_mod(K), e.meta)
    assert d.shape == img.shape and np.array_equal(d, img)


def test_padding_dibuang():
    img = rand_img(3, 3)            # 9 nilai, blok 2 -> padding 1
    e = hc.hill_encrypt(img, K2)
    assert e.meta["padding"] == 1 and e.flat.size == 10 and e.image.shape == (3, 3)
    assert np.array_equal(hc.hill_decrypt(e.flat, mm.matrix_inverse_mod(K2), e.meta), img)


def test_tanpa_padding_jika_habis_dibagi():
    assert hc.hill_encrypt(rand_img(4, 4, 3), K3).meta["padding"] == 0


def test_kunci_tidak_valid_ditolak():
    with pytest.raises(ValueError):
        hc.hill_encrypt(rand_img(4, 4), [[2, 3], [2, 5]])


def test_kunci_salah_tidak_identik():
    img = rand_img(16, 16, 3)
    e = hc.hill_encrypt(img, K3)
    salah = [[7, 24, 1], [13, 16, 10], [20, 17, 15]]
    assert mm.gcd_validation(salah)[0]
    assert not np.array_equal(hc.hill_decrypt(e.flat, mm.matrix_inverse_mod(salah), e.meta), img)


def test_pack_unpack_ciphertext():
    img = rand_img(7, 5, 3)
    e = hc.hill_encrypt(img, K2)
    flat, meta = hc.unpack_ciphertext(hc.pack_ciphertext(e.flat, e.meta))
    assert np.array_equal(flat, e.flat) and meta == e.meta
    assert np.array_equal(hc.hill_decrypt(flat, mm.matrix_inverse_mod(K2), meta), img)


def test_unpack_file_rusak():
    with pytest.raises(ValueError):
        hc.unpack_ciphertext(b"bukan file hill")
    e = hc.hill_encrypt(rand_img(4, 4), K2)
    with pytest.raises(ValueError):
        hc.unpack_ciphertext(hc.pack_ciphertext(e.flat, e.meta)[:-3])


def test_known_plaintext_attack():
    img = rand_img(30, 30, 3)
    e = hc.hill_encrypt(img, K3)
    assert hc.recover_key_known_plaintext(img, e.flat, 3)[0] == K3
