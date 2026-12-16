import pytest
from modules import matrix_math as mm

K2 = [[3, 3], [2, 5]]
K3 = [[6, 24, 1], [13, 16, 10], [20, 17, 15]]


def test_determinan_2x2():
    assert mm.calculate_determinant(K2) == 9


def test_determinan_3x3():
    assert mm.calculate_determinant(K3) == 441


def test_validasi_ganjil_genap():
    assert mm.gcd_validation(K2)[0] is True
    valid, det, g = mm.gcd_validation([[2, 3], [2, 5]])   # det = 4 (genap)
    assert (valid, det, g) == (False, 4, 4)
    assert mm.gcd_validation([[1, 2], [2, 4]])[0] is False  # det = 0


def test_extended_euclidean():
    g, x, y = mm.extended_euclidean(9, 256)
    assert g == 1 and 9 * x + 256 * y == 1


def test_invers_determinan():
    for a in (1, 3, 9, 185, 255):
        assert a * mm.modular_inverse(a, 256) % 256 == 1
    with pytest.raises(ValueError):
        mm.modular_inverse(4, 256)


def test_adjugate_2x2():
    assert mm.matrix_adjugate(K2) == [[5, -3], [-2, 3]]


@pytest.mark.parametrize("K", [K2, K3])
def test_invers_matriks(K):
    assert mm.is_identity_mod(mm.mat_mul_mod(K, mm.matrix_inverse_mod(K)))
    assert mm.is_identity_mod(mm.mat_mul_mod(mm.matrix_inverse_mod(K), K))


def test_invers_matriks_tidak_valid():
    with pytest.raises(ValueError):
        mm.matrix_inverse_mod([[2, 3], [2, 5]])


def test_matriks_tidak_persegi():
    with pytest.raises(ValueError):
        mm.calculate_determinant([[1, 2, 3], [4, 5, 6]])


@pytest.mark.parametrize("n", [2, 3])
def test_generate_valid_key(n):
    for seed in range(30):
        K = mm.generate_valid_key(n, seed)
        assert len(K) == n and mm.gcd_validation(K)[0]
        assert mm.is_identity_mod(mm.mat_mul_mod(K, mm.matrix_inverse_mod(K)))
