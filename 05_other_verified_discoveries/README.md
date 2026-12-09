# Selected Other Verified Works (Human–LLM Research Competence Study)

**Author:** Robert Kadlec (Masaryk University, Brno, Czech Republic; ORCID `0009-0003-9245-8130`)

This subfolder collects standalone compiled manuscripts from three additional domains explored within the same human-vs.-LLM research methodology (pre-registered checks, machine-checked Lean 4 proofs, live hardware experiments, and independent multi-model audits).

---

## 1. Cosmology & Modified Gravity (`cosmology_and_modified_gravity/`)

| File | Title & Main Result | Live Archive / DOI |
| :--- | :--- | :--- |
| [`01_Minimal_R2_Scalaron_Dark_Matter_v1.0.1.pdf`](cosmology_and_modified_gravity/01_Minimal_R2_Scalaron_Dark_Matter_v1.0.1.pdf) | *Revisiting Minimal $R^2$ Scalaron Dark Matter*: updated signed Eöt-Wash/HUST fifth-force bounds, continuum-lattice electroweak excitation, and early-universe obstacles. | Zenodo `10.5281/zenodo.24887689` / `24877094` |
| [`02_NonMinimal_R2_Higgs_Scalaron_Dark_Matter_v1.0.0.pdf`](cosmology_and_modified_gravity/02_NonMinimal_R2_Higgs_Scalaron_Dark_Matter_v1.0.0.pdf) | *Physical Couplings, Experimental Bounds, and Lattice Thermal Production of Non-Minimally Coupled $R^2$–Higgs Scalaron Dark Matter*. | Zenodo `10.5281/zenodo.24887554` |
| [`03_DESI_DR2_Scalar_Tensor_Reconstructions_v1.1.0.pdf`](cosmology_and_modified_gravity/03_DESI_DR2_Scalar_Tensor_Reconstructions_v1.1.0.pdf) | *Dynamical Realizability, Calibration Degeneracy, Local-Gravity Curvature Classification, and Early-Universe Consistency of DESI DR2 Scalar–Tensor Reconstructions*: identifies the $\kappa \approx 1.082$ conformal-compensation branch ($\Delta\chi^2_{\mathrm{bg}} = -11.19$ on DESI DR2 + DES-Dovekie, $20\times$ wider LLR window). | Zenodo `10.5281/zenodo.24945516` · Hexagon `2612.00713` |
| [`04_Luminal_Horndeski_Vainshtein_AntiCompensation_v1.0.0.pdf`](cosmology_and_modified_gravity/04_Luminal_Horndeski_Vainshtein_AntiCompensation_v1.0.0.pdf) | *Conditional Vainshtein Anti-Compensation, Bounded de Sitter Completion, and 4D Relativistic Perturbations of Luminal Horndeski Gravity*: proves screening strictly worsens local $|\mathrm{d}^2\ln G/\mathrm{d}N^2|_0$ across $0 < \kappa < 2$ and solves 4D covariant scalar-fluid perturbations. | Preprint package (`v1.0.0`) |

---

## 2. Quantum Information, Lean 4 Verification & Live QPU Experiments (`quantum_information_and_hardware/`)

| File | Title & Main Result | Live Archive / DOI |
| :--- | :--- | :--- |
| [`01_QROM_Exact_Collision_Constants_v22.1.0.pdf`](quantum_information_and_hardware/01_QROM_Exact_Collision_Constants_v22.1.0.pdf) | *Explicit Quantum Collision-Finding Constants in the Standard Bitstring XOR-QROM*: proves universal bounds $< 0.342$ and deep-regime bounds $< 0.339$ (256-bit random oracles), fully formalized in Lean 4 (**56 `.lean` files, 57,676 lines, 339 theorems, 0 `sorry`**). | Zenodo `10.5281/zenodo.24871559` · Hexagon `2612.00597` · [GitHub](https://github.com/Ikaro2023/qrom-exact-collision-constants) |
| [`02_Sharp_4CZ_Ceiling_and_5CZ_QEC_Recovery_v2.1.0.pdf`](quantum_information_and_hardware/02_Sharp_4CZ_Ceiling_and_5CZ_QEC_Recovery_v2.1.0.pdf) | *Sharp Four-CZ Fidelity Ceiling $\cos^2(\pi/8)$ and Exact Five-CZ Measurement-Free Three-Qubit Recovery*: complete-graph proof + Lean 4 $\mathbb{Z}[\zeta_{16}]$ certification + experimental surpassing of the noiseless 4-CZ ceiling on live IBM Heron r2 (`ibm_fez`, `ibm_kingston`) and QuTech `Tuna-9` (`>933k` shots). | Zenodo `10.5281/zenodo.24997494` (Concept `10.5281/zenodo.24993253`) |
| [`03_Lean4_BQB_Dimension_Witness_3QPUs_v2.0.0.pdf`](quantum_information_and_hardware/03_Lean4_BQB_Dimension_Witness_3QPUs_v2.0.0.pdf) | *Deterministic Rational-Matrix Lean 4 Certification of the Bowles–Quintino–Brunner Dimension Witness Across Six Superconducting Transmon Qubits and Three Processors*: **96 Lean 4 theorems** (0 `sorry`, 0 Mathlib) & `1.47M` live IBM Heron r2 shots (`p_both <= 2.75e-90` without inter-job stationarity). | Zenodo `10.5281/zenodo.25000155` (Concept `10.5281/zenodo.24993337`) |
| [`04_Fewer_Gates_Worse_Circuit_Tuna9_v1.0.0.pdf`](quantum_information_and_hardware/04_Fewer_Gates_Worse_Circuit_Tuna9_v1.0.0.pdf) | *Fewer Gates, Worse Circuit*: hardware diagnostics of coherent phase accumulation, signed-dwell susceptibility, and protected compilation on QuTech `Tuna-9`. | Preprint package (`v1.0.0`) |

---

## 3. Number Theory, Combinatorics & Multi-Kernel Formal Verification (`number_theory_and_formal_verification/`)

| File | Title & Main Result | Live Archive / Provenance |
| :--- | :--- | :--- |
| [`01_W3_Effective_Irrationality_Ray465_v2.7.1.pdf`](number_theory_and_formal_verification/01_W3_Effective_Irrationality_Ray465_v2.7.1.pdf) | *Effective Irrationality Measure for $W_3 = 2^{-4/3} B(1/3, 1/3)$* ($\mu_{\mathrm{eff}}(W_3) \le 4.72153$ via asymmetric Möbius-balanced ray $(4,6,5)$). | Hexagon `2611.01312v2` |
| [`02_W3_MobiusHankel_MCOM_v2.1.pdf`](number_theory_and_formal_verification/02_W3_MobiusHankel_MCOM_v2.1.pdf) | Möbius–Hankel effective irrationality manuscript for $W_3$ (with FLINT Arb & Lean 4 multi-checker certificates). | Companion `v2.1` |
| [`03_OrbitWindows_Cyclic_Groups_arXiv_v2.1.pdf`](number_theory_and_formal_verification/03_OrbitWindows_Cyclic_Groups_arXiv_v2.1.pdf) | *Shortest Progression Windows for Three Residues in a Cyclic Group*: fixed-order minima, $2L$ extremals, and prime–composite dichotomy. | Hexagon `2611.01310v1` |
| [`04_Zeta5_Effective_Irrationality_v1.1.0.pdf`](number_theory_and_formal_verification/04_Zeta5_Effective_Irrationality_v1.1.0.pdf) | Explicit effective irrationality measures for $\zeta(5)$ via effectivized Hankel determinants (Lean 4 + FLINT Arb). | Suite `v6.2` |
| [`05_Lai_Zeta3Pi4_Effective_v1.1.0.pdf`](number_theory_and_formal_verification/05_Lai_Zeta3Pi4_Effective_v1.1.0.pdf) | Explicit effective irrationality measures for $\zeta(3)/\pi^4$ and $a\zeta(3) + b\pi^4$. | Suite `v6.2` |
| [`06_Catalan_G_Effective_Irrationality_v1.1.0.pdf`](number_theory_and_formal_verification/06_Catalan_G_Effective_Irrationality_v1.1.0.pdf) | Explicit effective irrationality measures ($\mu_{\mathrm{eff}} \le 270$, $c = 1$) for Catalan's constant $G$. | Suite `v6.2` |
| [`07_Lean4_ExternalKernel_Dissociation_v2.5.1.pdf`](number_theory_and_formal_verification/07_Lean4_ExternalKernel_Dissociation_v2.5.1.pdf) | *Lean 4 External-Kernel Dissociation*: multi-checker formal verification engineering across three independent kernel lineages (`leanchecker`, `con-leche`/`con-ron`, `nanoda`). | Companion `cs.LO` report |
