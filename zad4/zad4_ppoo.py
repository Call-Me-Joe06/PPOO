import numpy as np
from scipy import stats

# ============================================================================
# ZADANIE 4 - WYRÓWNANIE WYSOKOŚCI METODĄ NAJMNIEJSZYCH KWADRATÓW
# ============================================================================

HR = 1.00
h = np.array([1.04, 2.05, 3.03])
m = np.array([0.02, 0.02, 0.04])

n = 3
u = 2

print("="*70)
print("WYRÓWNANIE WYSOKOŚCI METODĄ NAJMNIEJSZYCH KWADRATÓW")
print("="*70)
print(f"\nDane wejściowe:")
print(f"HR = {HR} m")
print(f"h1 = {h[0]} m, m1 = {m[0]*100} cm")
print(f"h2 = {h[1]} m, m2 = {m[1]*100} cm")
print(f"h3 = {h[2]} m, m3 = {m[2]*100} cm")
print(f"\nLiczba obserwacji: {n}")
print(f"Liczba niewiadomych: {u}")
print(f"Liczba nadmiarowych obserwacji: {n-u}")

# ============================================================================
# 1. MACIERZ PROJEKTOWANIA (A) I WEKTOR WYRAZÓW WOLNYCH (L)
# ============================================================================

A = np.array([
    [1, 0],
    [-1, 1],
    [0, -1]
])

L = np.array([
    h[0],
    h[1],
    h[2] - HR
])

print(f"\nMacierz projektowania A:\n{A}")
print(f"\nWektor wyrazów wolnych L:\n{L}")

# ============================================================================
# 2. MACIERZ WAG (P)
# ============================================================================

P = np.diag(1 / (m**2))

print(f"\nMacierz wag (P):\n{P}")
print(f"\nBłędy średnie obserwacji (m): {m}")
print(f"Wariancje obserwacji (m^2): {m**2}")

# ============================================================================
# 3. ROZWIĄZANIE METODĄ NAJMNIEJSZYCH KWADRATÓW
# ============================================================================

N = A.T @ P @ A
n_vec = A.T @ P @ L

print(f"\nMacierz normalnych równań N = A^T P A:\n{N}")
print(f"\nWektor n = A^T P L:\n{n_vec}")

N_inv = np.linalg.inv(N)
x = N_inv @ n_vec

HP1, HP2 = x

print(f"\n{'='*70}")
print(f"WYRÓWNANE WYSOKOŚCI:")
print(f"{'='*70}")
print(f"HP1 = {HP1:.6f} m")
print(f"HP2 = {HP2:.6f} m")

# ============================================================================
# 4. RESZTY OBSERWACJI
# ============================================================================
v = A @ x - L

print(f"\n{'='*70}")
print(f"RESZTY OBSERWACJI:")
print(f"{'='*70}")
print(f"v1 = {v[0]:.6f} m = {v[0]*1000:.2f} mm")
print(f"v2 = {v[1]:.6f} m = {v[1]*1000:.2f} mm")
print(f"v3 = {v[2]:.6f} m = {v[2]*1000:.2f} mm")
print(f"\nSuma reszt: {np.sum(v):.10f} m")

# ============================================================================
# 5. KONTROLA OBLICZEŃ
# ============================================================================
print(f"\n{'='*70}")
print(f"KONTROLA OBLICZEŃ:")
print(f"{'='*70}")

h1w_calc = HP1 - HR
h2w_calc = HP2 - HP1
h3w_calc = HR - HP2

print(f"\nWyrównane przewyższenia:")
print(f"h1^w (HP1 - HR) = {h1w_calc:.6f} m")
print(f"h2^w (HP2 - HP1) = {h2w_calc:.6f} m")
print(f"h3^w (HR - HP2) = {h3w_calc:.6f} m")

print(f"\nObserwowane przewyższenia:")
print(f"h1 = {h[0]:.6f} m, różnica = {h1w_calc - h[0]:.6f} m")
print(f"h2 = {h[1]:.6f} m, różnica = {h2w_calc - h[1]:.6f} m")
print(f"h3 = {h[2]:.6f} m, różnica = {h3w_calc - h[2]:.6f} m")

closure = h1w_calc - h2w_calc - h3w_calc
print(f"\nZamknięcie pętli (h1^w - h2^w - h3^w) = {closure:.10f} m")

# ============================================================================
# 6. BŁĄD ŚREDNI TYPOWEGO SPOSTRZEŻENIA
# ============================================================================

vPv = v @ P @ v
m0_sq = vPv / (n - u)
m0 = np.sqrt(m0_sq)

print(f"\n{'='*70}")
print(f"BŁĄD ŚREDNI TYPOWEGO SPOSTRZEŻENIA:")
print(f"{'='*70}")
print(f"v^T P v = {vPv:.10f}")
print(f"m0^2 = v^T P v / (n-u) = {vPv:.10f} / {n-u} = {m0_sq:.10f}")
print(f"m0 = {m0:.6f} m = {m0*1000:.2f} mm")

# ============================================================================
# 7. MACIERZ KOWARIANCJI ESTYMATORÓW
# ============================================================================

Qxx = N_inv
Kxx = m0_sq * Qxx

m_HP1 = np.sqrt(Kxx[0, 0])
m_HP2 = np.sqrt(Kxx[1, 1])

print(f"\n{'='*70}")
print(f"BŁĘDY ŚREDNIE ESTYMATORÓW WYSOKOŚCI:")
print(f"{'='*70}")
print(f"\nMacierz Q_xx = N^-1:\n{Qxx}")
print(f"\nMacierz kowariancji K_xx = m0^2 * Q_xx:\n{Kxx}")
print(f"\nBłędy średnie:")
print(f"m(HP1) = {m_HP1:.6f} m = {m_HP1*1000:.2f} mm")
print(f"m(HP2) = {m_HP2:.6f} m = {m_HP2*1000:.2f} mm")

# ============================================================================
# 8. WSPÓŁCZYNNIK KORELACJI
# ============================================================================

r_HP1_HP2 = Kxx[0, 1] / (m_HP1 * m_HP2)

print(f"\n{'='*70}")
print(f"WSPÓŁCZYNNIK KORELACJI:")
print(f"{'='*70}")
print(f"r(HP1, HP2) = {r_HP1_HP2:.6f}")
print(f"Kowariancja: Cov(HP1, HP2) = {Kxx[0, 1]:.10f} m^2")

# ============================================================================
# 9. MACIERZ KOWARIANCJI POPRAWEK OBSERWACJI
# ============================================================================

I = np.eye(n)
Qvv = I @ np.linalg.inv(P) - A @ N_inv @ A.T
Kvv = m0_sq * Qvv
m_v = np.sqrt(np.diag(Kvv))

print(f"\n{'='*70}")
print(f"MACIERZ KOWARIANCJI I BŁĘDY ŚREDNIE POPRAWEK:")
print(f"{'='*70}")
print(f"\nMacierz Q_vv:\n{Qvv}")
print(f"\nMacierz kowariancji K_vv = m0^2 * Q_vv:\n{Kvv}")
print(f"\nBłędy średnie poprawek:")
print(f"m(v1) = {m_v[0]:.6f} m = {m_v[0]*1000:.2f} mm")
print(f"m(v2) = {m_v[1]:.6f} m = {m_v[1]*1000:.2f} mm")
print(f"m(v3) = {m_v[2]:.6f} m = {m_v[2]*1000:.2f} mm")
print(f"\nReszty obserwacji:")
print(f"v1 = {v[0]:.6f} m = {v[0]*1000:.2f} mm")
print(f"v2 = {v[1]:.6f} m = {v[1]*1000:.2f} mm")
print(f"v3 = {v[2]:.6f} m = {v[2]*1000:.2f} mm")

# ============================================================================
# 10. MACIERZ KOWARIANCJI WYRÓWNANYCH PRZEWYŻSZEŃ
# ============================================================================

Qhw = A @ N_inv @ A.T
Khw = m0_sq * Qhw
m_hw = np.sqrt(np.diag(Khw))

print(f"\n{'='*70}")
print(f"MACIERZ KOWARIANCJI I BŁĘDY ŚREDNIE WYRÓWNANYCH PRZEWYŻSZEŃ:")
print(f"{'='*70}")
print(f"\nMacierz Q_hw:\n{Qhw}")
print(f"\nMacierz kowariancji K_hw = m0^2 * Q_hw:\n{Khw}")
print(f"\nBłędy średnie wyrównanych przewyższeń:")
print(f"m(h1^w) = {m_hw[0]:.6f} m = {m_hw[0]*1000:.2f} mm")
print(f"m(h2^w) = {m_hw[1]:.6f} m = {m_hw[1]*1000:.2f} mm")
print(f"m(h3^w) = {m_hw[2]:.6f} m = {m_hw[2]*1000:.2f} mm")

# ============================================================================
# 11. BŁĘDY ŚREDNIE FUNKCJI: u = H2^w - H1^w
# ============================================================================

F1 = np.array([-1, 1])
m_u1_sq = F1 @ Kxx @ F1.T
m_u1 = np.sqrt(m_u1_sq)
u1_val = HP2 - HP1

print(f"\n{'='*70}")
print(f"BŁĘDY ŚREDNIE FUNKCJI:")
print(f"{'='*70}")
print(f"\n1) u = H2^w - H1^w = HP2 - HP1")
print(f"   u = {u1_val:.6f} m")
print(f"   m(u) = {m_u1:.6f} m = {m_u1*1000:.2f} mm")

# ============================================================================
# 12. BŁĘDY ŚREDNIE FUNKCJI: u = h1^w + h2^w + h3^w
# ============================================================================

F2 = np.array([0, 0])
m_u2_sq = F2 @ Kxx @ F2.T
m_u2 = np.sqrt(m_u2_sq)
u2_val = h1w_calc + h2w_calc + h3w_calc

print(f"\n2) u = h1^w + h2^w + h3^w")
print(f"   u = {u2_val:.10f} m")
print(f"   m(u) = {m_u2:.10f} m")

# ============================================================================
# 13. BŁĘDY ŚREDNIE FUNKCJI: u = h1^w - h2^w
# ============================================================================

F3 = np.array([2, -1])
m_u3_sq = F3 @ Kxx @ F3.T
m_u3 = np.sqrt(m_u3_sq)
u3_val = h1w_calc - h2w_calc

print(f"\n3) u = h1^w - h2^w")
print(f"   u = {u3_val:.6f} m")
print(f"   m(u) = {m_u3:.6f} m = {m_u3*1000:.2f} mm")

# ============================================================================
# 14. PODSUMOWANIE WYNIKÓW
# ============================================================================
print(f"\n{'='*70}")
print(f"PODSUMOWANIE WYNIKÓW:")
print(f"{'='*70}")

print(f"\n{'Parametr':<12} {'Wartość [m]':<15} {'Błąd średni [m]':<18} {'Błąd średni [mm]':<15}")
print(f"{'-'*60}")
print(f"{'HP1':<12} {HP1:<15.6f} {m_HP1:<18.6f} {m_HP1*1000:<15.2f}")
print(f"{'HP2':<12} {HP2:<15.6f} {m_HP2:<18.6f} {m_HP2*1000:<15.2f}")

print(f"\n\nBłąd średni typowego spostrzeżenia: m0 = {m0:.6f} m = {m0*1000:.2f} mm")
print(f"Współczynnik korelacji r(HP1, HP2) = {r_HP1_HP2:.6f}")

print(f"\n{'='*70}")
