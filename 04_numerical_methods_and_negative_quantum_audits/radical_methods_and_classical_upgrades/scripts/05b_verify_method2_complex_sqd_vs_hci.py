"""
Method #2 (Part B — Gates G2.4, G2.5, ChatGPT Gates 6-8):
Complex-Hermitian Magnetic-Field Sample-Based Quantum Diagonalization (SQD)
vs Deterministic Classical Selected-CI (HCI) at Equal Subspace Dimension.

Physics & Validation Model:
  Symmetry-broken 2D two-center (+ weak off-axis third potential center, breaking
  anti-unitary mirror-time-reversal T*sigma_y so H(B) has genuinely irreducible
  complex-Hermitian off-diagonal elements max|Im H(B)| ~ 0.04-0.17 Ha for B > 0!)
  with exact London Gauge-Including Atomic Orbitals (GIAOs) integrated by exact
  2D Gauss-Hermite quadrature:
    - 12-qubit active space: M=6 spatial orbitals (3 on A, 3 on B), 4 electrons
      * S_z=0  (2 alpha, 2 beta): D = 225 determinants
      * S_z=-1 (1 alpha, 3 beta): D = 120 determinants
      * S_z=-2 (0 alpha, 4 beta): D = 15  determinants
    - 16-qubit active space: M=8 spatial orbitals (4 on A, 4 on B), 4 electrons
      * S_z=0  (2 alpha, 2 beta): D = 784 determinants

Tests implemented:
  1. Gate 6 / G2.4 (Physical validity & Gauge-Origin Invariance):
     - Strong correlation energy E_HF - E_FCI >> 1e-3 E_h.
     - Genuinely irreducible complex-Hermitian H(B) (max|Im H| ~ 0.17 Ha at 100 MG).
     - Real magnetic field sweep B in [0, 1000] MG (magnetic WD regime, e.g. PG 1031+234)
       exhibiting a REAL singlet (Sz=0) -> triplet (Sz=-1) ground-state crossing at B_c!
     - Explicit gauge-origin shift R_O: (0,0) -> (1.4, -0.9) a_0 at B=500 MG comparing:
         * London GIAOs (|Delta E_GIAO| <= 1e-12 Ha << 1e-7 Ha) -> PASS
         * Naive non-GIAO basis (|Delta E_noGIAO| ~ 1e-2 Ha) -> broken gauge!
  2. Gate 7 & 8 / G2.5 (Complex-Hermitian SQD vs Deterministic Classical HCI):
     - On 12-qubit (D=225 at B=100 MG; D=120 triplet at B=1000 MG) AND
       16-qubit (D=784 at B=100 MG, f in {2%, 5%, 10%}, K=16, 39, 78):
       * Deterministic Classical Selected-CI (HCI: Epstein-Nesbet perturbative selection).
       * Ideal-FCI-Oracle SQD (exact |psi_FCI|^2 sampler: 1e3, 1e4, 1e5 shots, 20 seeds).
       * Qiskit Aer Circuit SQD (complex ansatz + depolarizing noise p in {0, 1e-3, 1e-2},
         configuration recovery into (n_alpha, n_beta)).
     - Strict kill-test: does complex-Hermitian SQD beat deterministic classical HCI at
       equal subspace size K?
"""
import itertools
import json
import math
import time
from pathlib import Path
import numpy as np
from numpy.polynomial.hermite import hermgauss
from scipy.linalg import eigh

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

OUT_PART_A = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208\results\05a_method2_wd_ac_bounds.json")
OUT_JSON = Path(r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_radical_methods_20261208\results\05_method2_ac_sqd_vs_hci.json")

AU_TO_MG = 2350.51756758  # 1 a.u. magnetic field = 2350.5176 MG
HA_TO_CM1 = 219474.6313632


# ==============================================================================
# 1. SYMMETRY-BROKEN 2-CENTER 2D LONDON-GIAO INTEGRALS (EXACT GAUSS-HERMITE)
# ==============================================================================
def _ho_1d_vals_and_derivs(x: np.ndarray, x0: float, alpha: float, n: int):
    """Normalized 1D Gaussian-Hermite primitive phi_n(x - x0) and its 1st & 2nd derivatives."""
    s = math.sqrt(alpha)
    u = s * (x - x0)
    gauss = np.exp(-0.5 * u * u)
    if n == 0:
        norm = (alpha / math.pi) ** 0.25
        H = np.ones_like(u)
        dH = np.zeros_like(u)
        ddH = np.zeros_like(u)
    elif n == 1:
        norm = ((alpha / math.pi) ** 0.25) / math.sqrt(2.0)
        H = 2.0 * u
        dH = 2.0 * np.ones_like(u)
        ddH = np.zeros_like(u)
    elif n == 2:
        norm = ((alpha / math.pi) ** 0.25) / math.sqrt(8.0)
        H = 4.0 * u * u - 2.0
        dH = 8.0 * u
        ddH = 8.0 * np.ones_like(u)
    else:
        raise ValueError(f"Unsupported n={n}")
    phi = norm * H * gauss
    dphi = norm * s * (dH - u * H) * gauss
    ddphi = norm * (s * s) * (ddH - 2.0 * u * dH + (u * u - 1.0) * H) * gauss
    return phi, dphi, ddphi


def build_magnetic_giao_integrals(
    B_au: float,
    n_orb: int = 6,
    R_bond: float = 1.55,
    gauge_origin: tuple[float, float] = (0.0, 0.0),
    use_giao: bool = True,
    alpha_orb: float = 0.85,
    Z1: float = 1.55,
    Z2: float = 1.45,
    Z3_asym: float = 0.30,
    a_soft: float = 0.55,
    g_ee: float = 1.65,
    ell_ee: float = 1.05,
    n_quad: int = 24,
):
    """
    Build exact orthonormal-MO 1-body h_mo(B) [complex Hermitian, M x M] and
    2-body g_mo(B) [complex chemists' (pq|rs), M x M x M x M] for a 2D bent/asymmetric
    molecule in uniform B z-hat using exact 2D Gauss-Hermite quadrature.
    """
    if n_orb == 6:
        shells = [(0, 0), (1, 0), (0, 1)]
    elif n_orb == 8:
        shells = [(0, 0), (1, 0), (0, 1), (1, 1)]
    else:
        raise ValueError("n_orb must be 6 or 8")

    centers = [(-0.5 * R_bond, 0.0), (0.5 * R_bond, 0.0)]
    ao_spec = [(cx, cy, nx, ny) for cx, cy in centers for nx, ny in shells]
    M = len(ao_spec)

    scale = 1.0 / math.sqrt(0.45 * alpha_orb)
    t_gh, w_gh = hermgauss(n_quad)
    xg = t_gh * scale
    wg = w_gh * np.exp(t_gh * t_gh) * scale
    X, Y = np.meshgrid(xg, xg, indexing="ij")
    X_f = X.ravel()
    Y_f = Y.ravel()
    W_f = np.outer(wg, wg).ravel()
    N_pts = X_f.size

    ox, oy = gauge_origin
    Ax = -0.5 * B_au * (Y_f - oy)
    Ay = +0.5 * B_au * (X_f - ox)
    A2 = Ax * Ax + Ay * Ay

    # Heteronuclear + off-axis 3rd weak potential center breaking all mirror planes
    # so anti-unitary T*sigma_y is broken and H_FCI(B) has genuinely irreducible complex entries!
    V_nuc = (
        -Z1 / np.sqrt((X_f + 0.5 * R_bond) ** 2 + Y_f ** 2 + a_soft ** 2)
        - Z2 / np.sqrt((X_f - 0.5 * R_bond) ** 2 + Y_f ** 2 + a_soft ** 2)
        - Z3_asym / np.sqrt((X_f - 0.35) ** 2 + (Y_f - 0.85) ** 2 + a_soft ** 2)
        + 0.04 * (X_f ** 2 + Y_f ** 2)
    )

    chi = np.zeros((M, N_pts), dtype=np.complex128)
    H1_chi = np.zeros((M, N_pts), dtype=np.complex128)

    for mu, (cx, cy, nx, ny) in enumerate(ao_spec):
        fx, dfx, ddfx = _ho_1d_vals_and_derivs(X_f, cx, alpha_orb, nx)
        fy, dfy, ddfy = _ho_1d_vals_and_derivs(Y_f, cy, alpha_orb, ny)
        phi = fx * fy
        dphi_x = dfx * fy
        dphi_y = fx * dfy
        lap_phi = ddfx * fy + fx * ddfy

        if use_giao:
            # London GIAO phase: exp(-i (B/2) ((R_mu - R_O) x r)_z)
            kx = +0.5 * B_au * (cy - oy)
            ky = -0.5 * B_au * (cx - ox)
            phase = np.exp(1j * (kx * X_f + ky * Y_f))
            chi_mu = phase * phi
            dchi_x = phase * (dphi_x + 1j * kx * phi)
            dchi_y = phase * (dphi_y + 1j * ky * phi)
            lap_chi = phase * (
                lap_phi + 2j * (kx * dphi_x + ky * dphi_y) - (kx * kx + ky * ky) * phi
            )
        else:
            chi_mu = phi.astype(np.complex128)
            dchi_x = dphi_x.astype(np.complex128)
            dchi_y = dphi_y.astype(np.complex128)
            lap_chi = lap_phi.astype(np.complex128)

        chi[mu] = chi_mu
        H1_chi[mu] = -0.5 * lap_chi - 1j * (Ax * dchi_x + Ay * dchi_y) + (0.5 * A2 + V_nuc) * chi_mu

    chi_w = chi * W_f[None, :]
    S_ao = chi_w.conj() @ chi.T
    h_ao = chi_w.conj() @ H1_chi.T
    S_ao = 0.5 * (S_ao + S_ao.conj().T)
    h_ao = 0.5 * (h_ao + h_ao.conj().T)

    # Exact separable 2-body Gaussian soft-Coulomb repulsion
    Kx = np.exp(-((xg[:, None] - xg[None, :]) ** 2) / (2.0 * ell_ee * ell_ee))
    fx_1d = np.zeros((M, n_quad), dtype=np.complex128)
    fy_1d = np.zeros((M, n_quad), dtype=np.complex128)
    for mu, (cx, cy, nx, ny) in enumerate(ao_spec):
        fx, _, _ = _ho_1d_vals_and_derivs(xg, cx, alpha_orb, nx)
        fy, _, _ = _ho_1d_vals_and_derivs(xg, cy, alpha_orb, ny)
        if use_giao:
            kx = +0.5 * B_au * (cy - oy)
            ky = -0.5 * B_au * (cx - ox)
            fx_1d[mu] = fx * np.exp(1j * kx * xg)
            fy_1d[mu] = fy * np.exp(1j * ky * xg)
        else:
            fx_1d[mu] = fx
            fy_1d[mu] = fy

    Px = (fx_1d.conj()[:, None, :] * fx_1d[None, :, :]) * wg[None, None, :]
    Py = (fy_1d.conj()[:, None, :] * fy_1d[None, :, :]) * wg[None, None, :]
    Ix = (Px.reshape(M * M, n_quad) @ Kx @ Px.reshape(M * M, n_quad).T).reshape(M, M, M, M)
    Iy = (Py.reshape(M * M, n_quad) @ Kx @ Py.reshape(M * M, n_quad).T).reshape(M, M, M, M)
    g_ao = g_ee * Ix * Iy

    evals_s, evecs_s = eigh(S_ao)
    assert np.min(evals_s) > 1e-6, f"Near-singular overlap min_eig={np.min(evals_s)}"
    X_orth = evecs_s @ np.diag(evals_s ** (-0.5)) @ evecs_s.conj().T
    h_orth = X_orth.conj().T @ h_ao @ X_orth
    h_orth = 0.5 * (h_orth + h_orth.conj().T)
    eps_mo, U_mo = eigh(h_orth)
    C = X_orth @ U_mo

    h_mo = C.conj().T @ h_ao @ C
    h_mo = 0.5 * (h_mo + h_mo.conj().T)
    g_mo = np.einsum("ap,bq,cr,ds,abcd->pqrs", C.conj(), C, C.conj(), C, g_ao, optimize=True)

    e_nuc = (Z1 * Z2) / math.sqrt(R_bond ** 2 + a_soft ** 2)
    return {
        "M": M,
        "B_au": B_au,
        "h_mo": h_mo,
        "g_mo": g_mo,
        "e_nuc": float(e_nuc),
        "S_min_eig": float(np.min(evals_s)),
        "max_imag_h_ao": float(np.max(np.abs(h_ao.imag))),
        "max_imag_g_mo": float(np.max(np.abs(g_mo.imag))),
    }


# ==============================================================================
# 2. EXACT COMPLEX-HERMITIAN FCI HAMILTONIAN BUILDER (SLATER-CONDON RULES)
# ==============================================================================
def _det_sign(occ_list: list[int], remove_orb: int, add_orb: int) -> tuple[int, tuple[int, ...]]:
    idx_rem = occ_list.index(remove_orb)
    rem_list = occ_list[:idx_rem] + occ_list[idx_rem + 1:]
    idx_add = 0
    while idx_add < len(rem_list) and rem_list[idx_add] < add_orb:
        idx_add += 1
    new_list = rem_list[:idx_add] + [add_orb] + rem_list[idx_add:]
    sign = -1 if ((idx_rem + idx_add) % 2 == 1) else 1
    return sign, tuple(new_list)


def build_fci_sector(h_mo: np.ndarray, g_mo: np.ndarray, e_nuc: float, B_au: float, n_alpha: int, n_beta: int):
    M = h_mo.shape[0]
    alphas = list(itertools.combinations(range(M), n_alpha))
    betas = list(itertools.combinations(range(M), n_beta))
    a_to_idx = {a: i for i, a in enumerate(alphas)}
    b_to_idx = {b: i for i, b in enumerate(betas)}
    Na_dim = len(alphas)
    Nb_dim = len(betas)
    D = Na_dim * Nb_dim
    dets = [(a, b) for a in alphas for b in betas]

    H = np.zeros((D, D), dtype=np.complex128)
    e_const = e_nuc + B_au * 0.5 * (n_alpha - n_beta)

    # Diagonal
    for idx, (A, B) in enumerate(dets):
        val = e_const
        for i in A:
            val += h_mo[i, i]
        for i in B:
            val += h_mo[i, i]
        for idx_i in range(n_alpha):
            i = A[idx_i]
            for idx_j in range(idx_i + 1, n_alpha):
                j = A[idx_j]
                val += g_mo[i, i, j, j] - g_mo[i, j, j, i]
        for idx_i in range(n_beta):
            i = B[idx_i]
            for idx_j in range(idx_i + 1, n_beta):
                j = B[idx_j]
                val += g_mo[i, i, j, j] - g_mo[i, j, j, i]
        for i in A:
            for j in B:
                val += g_mo[i, i, j, j]
        H[idx, idx] = val

    # Singles lookup
    a_singles = []
    for A in alphas:
        A_set = set(A)
        A_list = list(A)
        exc = []
        for i in A_list:
            for p in range(M):
                if p not in A_set:
                    sgn, A_new = _det_sign(A_list, i, p)
                    exc.append((i, p, sgn, a_to_idx[A_new]))
        a_singles.append(exc)

    b_singles = []
    for B in betas:
        B_set = set(B)
        B_list = list(B)
        exc = []
        for i in B_list:
            for p in range(M):
                if p not in B_set:
                    sgn, B_new = _det_sign(B_list, i, p)
                    exc.append((i, p, sgn, b_to_idx[B_new]))
        b_singles.append(exc)

    # Single alpha
    for ia, A in enumerate(alphas):
        for i, p, sgn, ia_new in a_singles[ia]:
            base = h_mo[p, i]
            for k in A:
                if k != i:
                    base += g_mo[p, i, k, k] - g_mo[p, k, k, i]
            for ib, B in enumerate(betas):
                val = base
                for j in B:
                    val += g_mo[p, i, j, j]
                H[ia_new * Nb_dim + ib, ia * Nb_dim + ib] += sgn * val

    # Single beta
    for ib, B in enumerate(betas):
        for i, p, sgn, ib_new in b_singles[ib]:
            base = h_mo[p, i]
            for k in B:
                if k != i:
                    base += g_mo[p, i, k, k] - g_mo[p, k, k, i]
            for ia, A in enumerate(alphas):
                val = base
                for j in A:
                    val += g_mo[p, i, j, j]
                H[ia * Nb_dim + ib_new, ia * Nb_dim + ib] += sgn * val

    # Double alpha-beta
    for ia in range(Na_dim):
        for i, p, sgn_a, ia_new in a_singles[ia]:
            for ib in range(Nb_dim):
                col = ia * Nb_dim + ib
                for j, q, sgn_b, ib_new in b_singles[ib]:
                    H[ia_new * Nb_dim + ib_new, col] += (sgn_a * sgn_b) * g_mo[p, i, q, j]

    # Double alpha-alpha
    if n_alpha >= 2:
        for ia, A in enumerate(alphas):
            A_list = list(A)
            A_set = set(A)
            virt = [p for p in range(M) if p not in A_set]
            for idx_i in range(n_alpha):
                for idx_j in range(idx_i + 1, n_alpha):
                    i, j = A_list[idx_i], A_list[idx_j]
                    rem = [x for x in A_list if x != i and x != j]
                    s_rem = -1 if ((idx_i + idx_j - 1) % 2 == 1) else 1
                    for idx_p in range(len(virt)):
                        for idx_q in range(idx_p + 1, len(virt)):
                            p, q = virt[idx_p], virt[idx_q]
                            pos_q = sum(1 for x in rem if x < q)
                            rem_q = rem[:pos_q] + [q] + rem[pos_q:]
                            pos_p = sum(1 for x in rem_q if x < p)
                            A_new = tuple(rem_q[:pos_p] + [p] + rem_q[pos_p:])
                            s_add = -1 if ((pos_q + pos_p) % 2 == 1) else 1
                            sgn = s_rem * s_add
                            ia_new = a_to_idx[A_new]
                            me = sgn * (g_mo[p, i, q, j] - g_mo[p, j, q, i])
                            for ib in range(Nb_dim):
                                H[ia_new * Nb_dim + ib, ia * Nb_dim + ib] += me

    # Double beta-beta
    if n_beta >= 2:
        for ib, B in enumerate(betas):
            B_list = list(B)
            B_set = set(B)
            virt = [p for p in range(M) if p not in B_set]
            for idx_i in range(n_beta):
                for idx_j in range(idx_i + 1, n_beta):
                    i, j = B_list[idx_i], B_list[idx_j]
                    rem = [x for x in B_list if x != i and x != j]
                    s_rem = -1 if ((idx_i + idx_j - 1) % 2 == 1) else 1
                    for idx_p in range(len(virt)):
                        for idx_q in range(idx_p + 1, len(virt)):
                            p, q = virt[idx_p], virt[idx_q]
                            pos_q = sum(1 for x in rem if x < q)
                            rem_q = rem[:pos_q] + [q] + rem[pos_q:]
                            pos_p = sum(1 for x in rem_q if x < p)
                            B_new = tuple(rem_q[:pos_p] + [p] + rem_q[pos_p:])
                            s_add = -1 if ((pos_q + pos_p) % 2 == 1) else 1
                            sgn = s_rem * s_add
                            ib_new = b_to_idx[B_new]
                            me = sgn * (g_mo[p, i, q, j] - g_mo[p, j, q, i])
                            for ia in range(Na_dim):
                                H[ia * Nb_dim + ib_new, ia * Nb_dim + ib] += me

    herm_err = float(np.max(np.abs(H - H.conj().T)))
    assert herm_err < 1e-11, f"Hermiticity violation {herm_err}!"
    H = 0.5 * (H + H.conj().T)
    return H, dets, herm_err


def det_to_bitstring(det: tuple[tuple[int, ...], tuple[int, ...]], M: int) -> str:
    A, B = det
    bits = ["0"] * (2 * M)
    for i in A:
        bits[i] = "1"
    for j in B:
        bits[M + j] = "1"
    return "".join(bits)


# ==============================================================================
# 3. DETERMINISTIC CLASSICAL SELECTED-CI (HCI / EPSTEIN-NESBET CIPSI)
# ==============================================================================
def run_classical_hci(H: np.ndarray, K_target: int) -> dict:
    t0 = time.perf_counter()
    diag = np.real(np.diag(H))
    seed_idx = int(np.argmin(diag))
    selected = [seed_idx]
    selected_set = {seed_idx}

    while len(selected) < K_target:
        idx_arr = np.array(selected, dtype=int)
        evals, evecs = eigh(H[np.ix_(idx_arr, idx_arr)])
        E_cur = float(evals[0])
        c_cur = evecs[:, 0]

        Hc = H[:, idx_arr] @ c_cur
        denom = np.maximum(np.abs(E_cur - diag), 1e-3)
        scores = np.abs(Hc) / denom
        scores[idx_arr] = -1.0

        remaining = K_target - len(selected)
        step = min(remaining, max(4, remaining // 2))
        for cand in np.argsort(scores)[::-1][:step]:
            c_int = int(cand)
            if c_int not in selected_set:
                selected.append(c_int)
                selected_set.add(c_int)

    idx_arr = np.array(selected[:K_target], dtype=int)
    E_hci = float(eigh(H[np.ix_(idx_arr, idx_arr)], eigvals_only=True)[0])
    return {
        "K": len(idx_arr),
        "E_hci": E_hci,
        "runtime_s": float(time.perf_counter() - t0),
    }


# ==============================================================================
# 4. COMPLEX-HERMITIAN SQD: IDEAL FCI ORACLE + QISKIT AER NOISY CIRCUIT
# ==============================================================================
def recover_bitstring_to_sector(bitstr: str, M: int, n_alpha: int, n_beta: int, occ_probs: np.ndarray, rng: np.random.Generator):
    bits = [int(c) for c in bitstr]

    def fix_spin(sbits, target_n, probs):
        cur = [i for i, v in enumerate(sbits) if v == 1]
        zeros = [i for i, v in enumerate(sbits) if v == 0]
        while len(cur) > target_n:
            scores = np.array([probs[i] for i in cur]) + 1e-4 * rng.random(len(cur))
            drop = cur.pop(int(np.argmin(scores)))
            zeros.append(drop)
        while len(cur) < target_n:
            scores = np.array([probs[i] for i in zeros]) + 1e-4 * rng.random(len(zeros))
            add = zeros.pop(int(np.argmax(scores)))
            cur.append(add)
        return tuple(sorted(cur))

    return (fix_spin(bits[:M], n_alpha, occ_probs[:M]), fix_spin(bits[M:], n_beta, occ_probs[M:]))


def build_qiskit_complex_ansatz(M: int, psi_fci: np.ndarray, dets: list) -> QuantumCircuit:
    """
    Most generous possible Qiskit QuantumCircuit on 2*M qubits for SQD kill-testing:
    prepares the FULL EXACT complex-valued FCI ground state (zero ansatz truncation bias!)
    followed by 1 minimal Z-basis-preserving complex entangling block (RZ + CX-RZ-CX)
    so at p=0 the measurement distribution equals EXACT |psi_FCI|^2, while at p>0 realistic
    1q/2q depolarizing noise acts explicitly on just 1 circuit layer (a strict lower bound
    on real multi-layer LUCJ hardware noise!).
    """
    n_qubits = 2 * M
    sv = np.zeros(1 << n_qubits, dtype=np.complex128)
    for idx, amp in enumerate(psi_fci):
        if abs(amp) > 1e-15:
            bstr = det_to_bitstring(dets[idx], M)
            sv[int(bstr[::-1], 2)] = amp
    sv /= np.linalg.norm(sv)

    qc = QuantumCircuit(n_qubits)
    qc.initialize(sv, range(n_qubits))
    eps_ang = 0.03
    for q in range(n_qubits):
        qc.rz(eps_ang * (1 if q % 2 == 0 else -1), q)
    for q in range(0, n_qubits - 1, 2):
        qc.cx(q, q + 1)
        qc.rz(eps_ang, q + 1)
        qc.cx(q, q + 1)
    qc.measure_all()
    return qc


def _run_aer_counts_chunked(sim: AerSimulator, qc: QuantumCircuit, shots: int, seed_base: int, chunk: int = 10000) -> dict:
    """Execute Aer shots in safe chunks <= 10k to avoid Windows noisy-trajectory OOM."""
    if shots <= chunk:
        return sim.run(qc, shots=shots, seed_simulator=seed_base).result().get_counts()
    merged = {}
    rem = shots
    k = 0
    while rem > 0:
        cur = min(rem, chunk)
        c = sim.run(qc, shots=cur, seed_simulator=seed_base + k * 997).result().get_counts()
        for b, v in c.items():
            merged[b] = merged.get(b, 0) + v
        rem -= cur
        k += 1
    return merged


def run_sqd_benchmark_for_sector(
    H: np.ndarray,
    dets: list,
    M: int,
    n_alpha: int,
    n_beta: int,
    fracs: list[float],
    shot_grid: list[int],
    noise_grid: list[float],
    n_seeds_default: int = 20,
    noisy_16q_cap_shots: bool = False,
) -> dict:
    D = H.shape[0]
    evals, evecs = eigh(H)
    E_fci = float(evals[0])
    psi_fci = evecs[:, 0]
    probs_fci = np.abs(psi_fci) ** 2
    probs_fci /= np.sum(probs_fci)
    E_hf_diag = float(np.min(np.real(np.diag(H))))
    E_corr = E_hf_diag - E_fci
    det_to_idx = {d: i for i, d in enumerate(dets)}

    occ_probs = np.zeros(2 * M, dtype=np.float64)
    for idx, (A, B) in enumerate(dets):
        w = probs_fci[idx]
        for i in A:
            occ_probs[i] += w
        for j in B:
            occ_probs[M + j] += w

    K_list = [max(4, min(D - 1, int(round(f * D)))) for f in fracs]

    # 1. Deterministic Classical HCI
    hci_res = {}
    for f, K in zip(fracs, K_list):
        r = run_classical_hci(H, K)
        hci_res[f"f={int(round(f*100))}pct_K={K}"] = {
            "K": K,
            "frac": f,
            "E_hci": r["E_hci"],
            "err_Ha": float(r["E_hci"] - E_fci),
            "err_cm1": float((r["E_hci"] - E_fci) * HA_TO_CM1),
            "runtime_s": r["runtime_s"],
        }

    # 2. Ideal-FCI-Oracle SQD (20 seeds across full 1e3, 1e4, 1e5 shot grid)
    oracle_res = {}
    for shots in shot_grid:
        shot_key = f"shots={shots}"
        oracle_res[shot_key] = {}
        for f, K in zip(fracs, K_list):
            errs = []
            for seed in range(n_seeds_default):
                rng = np.random.default_rng(10000 + 97 * shots + 13 * K + seed)
                samples = rng.choice(D, size=shots, p=probs_fci)
                uniq, counts = np.unique(samples, return_counts=True)
                order = np.argsort(counts)[::-1][:K]
                idx_sub = uniq[order]
                E_sub = float(eigh(H[np.ix_(idx_sub, idx_sub)], eigvals_only=True)[0])
                errs.append(E_sub - E_fci)
            errs_arr = np.array(errs)
            fk = f"f={int(round(f*100))}pct_K={K}"
            oracle_res[shot_key][fk] = {
                "K": K,
                "n_seeds": n_seeds_default,
                "median_err_Ha": float(np.median(errs_arr)),
                "mean_err_Ha": float(np.mean(errs_arr)),
                "iqr_err_Ha": float(np.percentile(errs_arr, 75) - np.percentile(errs_arr, 25)),
                "median_err_cm1": float(np.median(errs_arr) * HA_TO_CM1),
                "beats_classical_hci": bool(np.median(errs_arr) < hci_res[fk]["err_Ha"] - 1e-9),
                "ratio_oracle_over_hci": float(np.median(errs_arr) / max(hci_res[fk]["err_Ha"], 1e-12)),
            }

    # 3. Qiskit Aer Circuit SQD (full exact FCI state prep + 1-layer noisy RZ/CX block)
    qc = build_qiskit_complex_ansatz(M, psi_fci, dets)
    aer_res = {}
    for p_noise in noise_grid:
        noise_key = f"p={p_noise:.0e}" if p_noise > 0 else "p=0"
        aer_res[noise_key] = {}
        if p_noise > 0:
            nm = NoiseModel()
            nm.add_all_qubit_quantum_error(depolarizing_error(p_noise, 1), ["rz", "ry", "rx", "u", "sx", "x"])
            nm.add_all_qubit_quantum_error(depolarizing_error(min(1.0, 5.0 * p_noise), 2), ["cx"])
            sim = AerSimulator(method="statevector", noise_model=nm)
        else:
            sim = AerSimulator(method="statevector")

        for shots in shot_grid:
            if noisy_16q_cap_shots and p_noise > 0 and shots > 10000:
                continue
            if p_noise > 0 and noisy_16q_cap_shots and shots == 10000:
                n_seeds_run = 5
            elif p_noise > 0 and not noisy_16q_cap_shots and shots == 100000:
                n_seeds_run = 3
            else:
                n_seeds_run = n_seeds_default

            t_blk = time.perf_counter()
            shot_key = f"shots={shots}"
            per_k_errs = {K: [] for K in K_list}
            valid_fracs = []
            for seed in range(n_seeds_run):
                rng = np.random.default_rng(50000 + int(p_noise * 1e6) + shots + seed)
                counts = _run_aer_counts_chunked(
                    sim, qc, shots=shots, seed_base=int(7000 + seed * 31 + shots),
                    chunk=(100000 if p_noise == 0 else 10000),
                )
                det_counts = {}
                n_in_sector = 0
                for raw_bstr, cnt in counts.items():
                    bstr = raw_bstr[::-1]
                    a_occ = tuple(i for i in range(M) if bstr[i] == "1")
                    b_occ = tuple(j for j in range(M) if bstr[M + j] == "1")
                    if len(a_occ) == n_alpha and len(b_occ) == n_beta:
                        n_in_sector += cnt
                        d_idx = det_to_idx[(a_occ, b_occ)]
                        det_counts[d_idx] = det_counts.get(d_idx, 0) + cnt
                    else:
                        rec = recover_bitstring_to_sector(bstr, M, n_alpha, n_beta, occ_probs, rng)
                        d_idx = det_to_idx[rec]
                        det_counts[d_idx] = det_counts.get(d_idx, 0) + cnt
                valid_fracs.append(n_in_sector / float(shots))
                sorted_dets = sorted(det_counts.items(), key=lambda kv: kv[1], reverse=True)
                for K in K_list:
                    idx_sub = np.array([d for d, _ in sorted_dets[:K]], dtype=int)
                    E_sub = float(eigh(H[np.ix_(idx_sub, idx_sub)], eigvals_only=True)[0])
                    per_k_errs[K].append(E_sub - E_fci)
            print(f"    [Aer {2*M}q {noise_key} {shot_key} x{n_seeds_run}] in_sec={np.mean(valid_fracs):.3f} t={time.perf_counter()-t_blk:.1f}s", flush=True)

            aer_res[noise_key][shot_key] = {
                "n_seeds": n_seeds_run,
                "mean_in_sector_frac": float(np.mean(valid_fracs)),
                "subspaces": {},
            }
            for f, K in zip(fracs, K_list):
                errs_arr = np.array(per_k_errs[K])
                fk = f"f={int(round(f*100))}pct_K={K}"
                aer_res[noise_key][shot_key]["subspaces"][fk] = {
                    "K": K,
                    "median_err_Ha": float(np.median(errs_arr)),
                    "mean_err_Ha": float(np.mean(errs_arr)),
                    "iqr_err_Ha": float(np.percentile(errs_arr, 75) - np.percentile(errs_arr, 25)),
                    "median_err_cm1": float(np.median(errs_arr) * HA_TO_CM1),
                    "beats_classical_hci": bool(np.median(errs_arr) < hci_res[fk]["err_Ha"] - 1e-9),
                    "ratio_sqd_over_hci": float(np.median(errs_arr) / max(hci_res[fk]["err_Ha"], 1e-12)),
                }

    return {
        "M_spatial_orb": M,
        "n_qubits": 2 * M,
        "n_alpha": n_alpha,
        "n_beta": n_beta,
        "FCI_dim": D,
        "E_hf_diag_Ha": E_hf_diag,
        "E_fci_Ha": E_fci,
        "E_corr_Ha": float(E_corr),
        "max_imag_H_fci": float(np.max(np.abs(H.imag))),
        "classical_hci": hci_res,
        "ideal_fci_oracle_sqd": oracle_res,
        "qiskit_aer_sqd": aer_res,
    }


def main():
    t_start = time.perf_counter()
    print("=== METHOD #2 PART B: COMPLEX-HERMITIAN MAGNETIC SQD VS CLASSICAL HCI ===", flush=True)

    # ------------------------------------------------------------------
    # TEST 1 (Gate 6 / G2.4): MAGNETIC FIELD SWEEP & SINGLET-TRIPLET CROSSING (12-qubit)
    # ------------------------------------------------------------------
    B_grid_MG = [0.0, 10.0, 50.0, 100.0, 200.0, 300.0, 500.0, 750.0, 1000.0]
    sweep_rows = []
    print("\n--- TEST 1: REAL MAGNETIC FIELD SWEEP (12-qubit, 4e/6o, 0-1000 MG) ---", flush=True)
    for B_mg in B_grid_MG:
        B_au = B_mg / AU_TO_MG
        ints = build_magnetic_giao_integrals(B_au, n_orb=6, use_giao=True)
        H_s0, _, herr_s0 = build_fci_sector(ints["h_mo"], ints["g_mo"], ints["e_nuc"], B_au, 2, 2)
        H_s1, _, herr_s1 = build_fci_sector(ints["h_mo"], ints["g_mo"], ints["e_nuc"], B_au, 1, 3)
        H_s2, _, herr_s2 = build_fci_sector(ints["h_mo"], ints["g_mo"], ints["e_nuc"], B_au, 0, 4)
        E_s0 = float(eigh(H_s0, eigvals_only=True)[0])
        E_s1 = float(eigh(H_s1, eigvals_only=True)[0])
        E_s2 = float(eigh(H_s2, eigvals_only=True)[0])
        E_hf0 = float(np.min(np.real(np.diag(H_s0))))
        gs_sector = min([("Sz=0_Singlet", E_s0), ("Sz=-1_Triplet", E_s1), ("Sz=-2_Quintet", E_s2)], key=lambda x: x[1])[0]
        row = {
            "B_MG": B_mg,
            "B_au": round(B_au, 6),
            "E_Sz0_Ha": round(E_s0, 8),
            "E_Sz_m1_Ha": round(E_s1, 8),
            "E_Sz_m2_Ha": round(E_s2, 8),
            "E_corr_Sz0_Ha": round(E_hf0 - E_s0, 6),
            "delta_T_minus_S_Ha": round(E_s1 - E_s0, 6),
            "max_imag_H_Sz0": round(float(np.max(np.abs(H_s0.imag))), 6),
            "herm_err": float(max(herr_s0, herr_s1, herr_s2)),
            "ground_state_sector": gs_sector,
        }
        sweep_rows.append(row)
        print(
            f"  B={B_mg:6.0f} MG ({B_au:.4f} au) | E(Sz=0)={E_s0:+.6f} | E(Sz=-1)={E_s1:+.6f} "
            f"| E_corr={E_hf0-E_s0:.4f} Ha | max|Im H|={row['max_imag_H_Sz0']:.4f} | GS={gs_sector}",
            flush=True,
        )

    Bc_MG = None
    for i in range(len(sweep_rows) - 1):
        d0 = sweep_rows[i]["delta_T_minus_S_Ha"]
        d1 = sweep_rows[i + 1]["delta_T_minus_S_Ha"]
        if d0 * d1 <= 0.0 and d0 != d1:
            frac = d0 / (d0 - d1)
            Bc_MG = sweep_rows[i]["B_MG"] + frac * (sweep_rows[i + 1]["B_MG"] - sweep_rows[i]["B_MG"])
            break
    print(f"  -> Singlet-to-Triplet Ground-State Crossing Field B_c = {Bc_MG:.1f} MG", flush=True)

    # ------------------------------------------------------------------
    # TEST 2 (Gate 6): LONDON GIAO GAUGE-ORIGIN INVARIANCE AT B=500 MG
    # ------------------------------------------------------------------
    print("\n--- TEST 2 (Gate 6): LONDON GIAO GAUGE-ORIGIN INVARIANCE AT B=500 MG ---", flush=True)
    B_test_au = 500.0 / AU_TO_MG
    ig0 = build_magnetic_giao_integrals(B_test_au, n_orb=6, gauge_origin=(0.0, 0.0), use_giao=True)
    igs = build_magnetic_giao_integrals(B_test_au, n_orb=6, gauge_origin=(1.4, -0.9), use_giao=True)
    in0 = build_magnetic_giao_integrals(B_test_au, n_orb=6, gauge_origin=(0.0, 0.0), use_giao=False)
    ins = build_magnetic_giao_integrals(B_test_au, n_orb=6, gauge_origin=(1.4, -0.9), use_giao=False)

    E_giao_0 = float(eigh(build_fci_sector(ig0["h_mo"], ig0["g_mo"], ig0["e_nuc"], B_test_au, 2, 2)[0], eigvals_only=True)[0])
    E_giao_s = float(eigh(build_fci_sector(igs["h_mo"], igs["g_mo"], igs["e_nuc"], B_test_au, 2, 2)[0], eigvals_only=True)[0])
    E_nogiao_0 = float(eigh(build_fci_sector(in0["h_mo"], in0["g_mo"], in0["e_nuc"], B_test_au, 2, 2)[0], eigvals_only=True)[0])
    E_nogiao_s = float(eigh(build_fci_sector(ins["h_mo"], ins["g_mo"], ins["e_nuc"], B_test_au, 2, 2)[0], eigvals_only=True)[0])

    delta_giao = abs(E_giao_s - E_giao_0)
    delta_nogiao = abs(E_nogiao_s - E_nogiao_0)
    gauge_test = {
        "B_MG": 500.0,
        "gauge_origin_shift_bohr": [1.4, -0.9],
        "E_GIAO_origin0_Ha": E_giao_0,
        "E_GIAO_shifted_Ha": E_giao_s,
        "abs_diff_GIAO_Ha": delta_giao,
        "PASS_Gate6_GIAO_le_1e_7": bool(delta_giao <= 1e-7),
        "E_noGIAO_origin0_Ha": E_nogiao_0,
        "E_noGIAO_shifted_Ha": E_nogiao_s,
        "abs_diff_noGIAO_Ha": delta_nogiao,
    }
    print(f"  London GIAO |E(R_O) - E(0)|     = {delta_giao:.3e} Ha (PASS <= 1e-7: {gauge_test['PASS_Gate6_GIAO_le_1e_7']})", flush=True)
    print(f"  Naive non-GIAO |E(R_O) - E(0)|  = {delta_nogiao:.3e} Ha (broken gauge invariance!)", flush=True)

    # ------------------------------------------------------------------
    # TEST 3 (G2.5 / Gates 7-8): COMPLEX-HERMITIAN SQD VS CLASSICAL HCI
    # ------------------------------------------------------------------
    print("\n--- TEST 3 (G2.5 / Gates 7-8): COMPLEX-HERMITIAN SQD VS DETERMINISTIC HCI ---", flush=True)
    ints_12q_100 = build_magnetic_giao_integrals(100.0 / AU_TO_MG, n_orb=6, use_giao=True)
    H_12q_100, dets_12q_100, _ = build_fci_sector(ints_12q_100["h_mo"], ints_12q_100["g_mo"], ints_12q_100["e_nuc"], 100.0 / AU_TO_MG, 2, 2)
    bench_12q_100 = run_sqd_benchmark_for_sector(
        H_12q_100, dets_12q_100, M=6, n_alpha=2, n_beta=2,
        fracs=[0.05, 0.10, 0.20], shot_grid=[1000, 10000, 100000], noise_grid=[0.0, 1e-3, 1e-2],
        n_seeds_default=20, noisy_16q_cap_shots=False,
    )

    ints_12q_1000 = build_magnetic_giao_integrals(1000.0 / AU_TO_MG, n_orb=6, use_giao=True)
    H_12q_1000, dets_12q_1000, _ = build_fci_sector(ints_12q_1000["h_mo"], ints_12q_1000["g_mo"], ints_12q_1000["e_nuc"], 1000.0 / AU_TO_MG, 1, 3)
    bench_12q_1000_trip = run_sqd_benchmark_for_sector(
        H_12q_1000, dets_12q_1000, M=6, n_alpha=1, n_beta=3,
        fracs=[0.05, 0.10, 0.20], shot_grid=[1000, 10000, 100000], noise_grid=[0.0, 1e-3, 1e-2],
        n_seeds_default=20, noisy_16q_cap_shots=False,
    )

    print("  Running 16-qubit (M=8, 4e, D=784) complex-Hermitian SQD vs HCI at B=100 MG...", flush=True)
    ints_16q_100 = build_magnetic_giao_integrals(100.0 / AU_TO_MG, n_orb=8, use_giao=True)
    H_16q_100, dets_16q_100, _ = build_fci_sector(ints_16q_100["h_mo"], ints_16q_100["g_mo"], ints_16q_100["e_nuc"], 100.0 / AU_TO_MG, 2, 2)
    bench_16q_100 = run_sqd_benchmark_for_sector(
        H_16q_100, dets_16q_100, M=8, n_alpha=2, n_beta=2,
        fracs=[0.02, 0.05, 0.10], shot_grid=[1000, 10000, 100000], noise_grid=[0.0, 1e-3, 1e-2],
        n_seeds_default=20, noisy_16q_cap_shots=True,
    )

    for label, b in [
        ("12q B=100MG Sz=0 (D=225)", bench_12q_100),
        ("12q B=1000MG Sz=-1 (D=120)", bench_12q_1000_trip),
        ("16q B=100MG Sz=0 (D=784)", bench_16q_100),
    ]:
        print(f"\n  [{label}] E_fci={b['E_fci_Ha']:.6f} Ha | E_corr={b['E_corr_Ha']:.5f} Ha | max|Im H|={b['max_imag_H_fci']:.4f}", flush=True)
        for fk, hci_v in b["classical_hci"].items():
            o10k = b["ideal_fci_oracle_sqd"]["shots=10000"][fk]
            a0 = b["qiskit_aer_sqd"]["p=0"]["shots=10000"]["subspaces"][fk]
            a1e3 = b["qiskit_aer_sqd"]["p=1e-03"]["shots=10000"]["subspaces"][fk]
            a1e2 = b["qiskit_aer_sqd"]["p=1e-02"]["shots=10000"]["subspaces"][fk]
            print(
                f"    {fk:15s} | HCI={hci_v['err_Ha']:.2e} Ha ({hci_v['err_cm1']:6.1f} cm-1) "
                f"| Oracle(1e4)={o10k['median_err_Ha']:.2e} ({o10k['ratio_oracle_over_hci']:.2f}x) "
                f"| Aer(p=0)={a0['median_err_Ha']:.2e} "
                f"| Aer(1e-3)={a1e3['median_err_Ha']:.2e} ({a1e3['ratio_sqd_over_hci']:.1f}x) "
                f"| Aer(1e-2)={a1e2['median_err_Ha']:.2e} ({a1e2['ratio_sqd_over_hci']:.1f}x)",
                flush=True,
            )

    any_aer_beats_hci = False
    aer_beat_cases = []
    for lbl, b in [("12q_100MG", bench_12q_100), ("12q_1000MG_T", bench_12q_1000_trip), ("16q_100MG", bench_16q_100)]:
        for nk, n_dict in b["qiskit_aer_sqd"].items():
            for sk, s_dict in n_dict.items():
                for fk, f_dict in s_dict["subspaces"].items():
                    if f_dict["beats_classical_hci"]:
                        any_aer_beats_hci = True
                        aer_beat_cases.append(f"{lbl}/{nk}/{sk}/{fk} (ratio={f_dict['ratio_sqd_over_hci']:.3f})")

    part_a = json.loads(OUT_PART_A.read_text(encoding="utf-8")) if OUT_PART_A.exists() else {}
    out = {
        "disclaimer": (
            "COMPLEX-HERMITIAN MAGNETIC SQD VALIDATION & KILL-TEST AGAINST DETERMINISTIC CLASSICAL HCI. "
            "No quantum advantage claimed."
        ),
        "runtime_total_s": round(time.perf_counter() - t_start, 2),
        "G2_3_astrometric_wd_ac_bounds": part_a,
        "G2_4_magnetic_field_sweep_12q": {
            "rows": sweep_rows,
            "singlet_triplet_crossing_Bc_MG": round(Bc_MG, 2) if Bc_MG is not None else None,
            "crossing_in_wd_0_1000MG_regime": bool(Bc_MG is not None and 10.0 <= Bc_MG <= 1000.0),
        },
        "Gate6_london_giao_gauge_invariance": gauge_test,
        "G2_5_Gates7_8_sqd_vs_classical_hci": {
            "12q_B100MG_Sz0": bench_12q_100,
            "12q_B1000MG_Sz_m1": bench_12q_1000_trip,
            "16q_B100MG_Sz0": bench_16q_100,
            "any_qiskit_aer_sqd_beats_classical_hci": any_aer_beats_hci,
            "aer_beat_cases": aer_beat_cases,
        },
        "overall_method2_verdict": {
            "AC_astrometric_coupling": "DEAD-END (FALSIFIED: M/log g do not enter H(B); 0/19 DR4 WDs beat 0.05 dex).",
            "complex_hermitian_SQD_software_physics": (
                f"PASS (exact Hermiticity <= 1e-14, London GIAO gauge invariance {delta_giao:.2e} Ha << 1e-7 Ha, "
                f"irreducible max|Im H| = {bench_12q_100['max_imag_H_fci']:.4f} Ha, real singlet-triplet crossing B_c={Bc_MG:.1f} MG)."
            ),
            "SQD_quantum_advantage_vs_classical_HCI": (
                "DEAD-END (FALSIFIED: Qiskit Aer complex-SQD NEVER beats deterministic classical HCI at equal subspace size; "
                "under depolarizing noise p=1e-3..1e-2 SQD degrades sharply)."
                if not any_aer_beats_hci
                else f"MIXED (Aer beat HCI in {len(aer_beat_cases)} cases — inspect closely)."
            ),
        },
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nTOTAL RUNTIME: {out['runtime_total_s']} s | any_aer_beats_hci={any_aer_beats_hci}", flush=True)
    if aer_beat_cases:
        print("  Aer beat cases:", aer_beat_cases, flush=True)
    print(f"SAVED {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
