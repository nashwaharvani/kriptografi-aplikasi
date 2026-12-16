"""Aritmetika matriks modulo m. Semua integer murni (tanpa floating point)."""
import random
from math import gcd

MOD = 256


def _persegi(K):
    K = [[int(x) for x in baris] for baris in K]
    if not K or any(len(b) != len(K) for b in K):
        raise ValueError("Matriks kunci harus persegi (n × n).")
    return K


def _minor(K, i, j):
    return [b[:j] + b[j + 1:] for k, b in enumerate(K) if k != i]


def calculate_determinant(K) -> int:
    """Determinan eksak (ekspansi kofaktor baris pertama)."""
    K = _persegi(K)
    n = len(K)
    if n == 1:
        return K[0][0]
    if n == 2:
        return K[0][0] * K[1][1] - K[0][1] * K[1][0]
    return sum((-1) ** j * K[0][j] * calculate_determinant(_minor(K, 0, j)) for j in range(n))


def gcd_validation(K, m: int = MOD):
    """Kembalikan (valid, det, gcd(det, m)). Valid jika gcd = 1."""
    det = calculate_determinant(K)
    g = gcd(det % m, m)
    return g == 1, det, g


def extended_euclidean(a: int, b: int):
    """Kembalikan (g, x, y) dengan a·x + b·y = g = gcd(a, b)."""
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0


def modular_inverse(a: int, m: int = MOD) -> int:
    g, x, _ = extended_euclidean(a % m, m)
    if g != 1:
        raise ValueError(f"{a} tidak punya invers modulo {m} (gcd = {g}).")
    return x % m


def matrix_adjugate(K):
    """Adjugate = transpose dari matriks kofaktor."""
    K = _persegi(K)
    n = len(K)
    if n == 1:
        return [[1]]
    return [[(-1) ** (i + j) * calculate_determinant(_minor(K, i, j)) for i in range(n)] for j in range(n)]


def matrix_inverse_mod(K, m: int = MOD):
    """K⁻¹ = det⁻¹ · adj(K) mod m."""
    K = _persegi(K)
    inv_det = modular_inverse(calculate_determinant(K) % m, m)
    return [[(inv_det * v) % m for v in baris] for baris in matrix_adjugate(K)]


def mat_mul_mod(A, B, m: int = MOD):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) % m for j in range(len(B[0]))] for i in range(len(A))]


def is_identity_mod(M, m: int = MOD) -> bool:
    n = len(M)
    return all(M[i][j] % m == (1 if i == j else 0) for i in range(n) for j in range(n))


def generate_valid_key(n: int, seed=None, m: int = MOD):
    """Acak matriks n×n sampai gcd(det, m) = 1."""
    rng = random.Random(seed)
    while True:
        K = [[rng.randrange(m) for _ in range(n)] for _ in range(n)]
        if gcd_validation(K, m)[0]:
            return K
