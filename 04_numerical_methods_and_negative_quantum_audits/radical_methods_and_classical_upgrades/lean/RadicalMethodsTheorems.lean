/-
  Formal Machine-Checked Lemmas & Finite Certificates for the Gaia DR4 Radical Methods
  (Zero sorry, zero Classical.choice, zero Mathlib, zero custom axioms — pure Lean 4.16.0;
   selected theorems rely only on standard Lean axioms [propext, Quot.sound] or none.)

  Honest Scope of Proved Declarations:
    1. `cycle_gauge_invariance`:
         Exact finite INTEGER matrix identity: if C * B = 0, then C * (A + B * chi) = C * A
         for all integer edge vectors A and node shifts chi. (Does not formalize real GLS.)
    2. `k4_exact_CB_zero`, `k4_unique_single_edge_identifiable`,
       `ring4_exact_CB_zero`, `ring4_counterexample_not_identifiable`:
         Concrete finite-instance certificates for K_4 (noiseless unique integer single-edge
         recovery via nonzero 2x2 minors) and the 4-cycle ring C_4 (indistinguishable distinct
         single-edge corruptions). The general 2k < lambda(G) theorem is NOT formalized here.
    3. `lcu_cauchy_schwarz_alpha_bound`:
         Exact INTEGER-list squared Cauchy-Schwarz inequality (sum |y_i|)^2 <= n * (sum y_i^2).
         The real-valued division/sqrt step alpha = ||y||_1 / ||y||_2 <= sqrt(n) for nonzero
         vectors is NOT formalized here.
    4. `phase_bit_decomposition_additive`:
         Exact integer binary-expansion identity w * evalBits(b) = sumWeightedPowers(w, b).
         Does not formalize complex exponentials, mod-2pi equivalence, or quantum gate synthesis.
    5. `sqd_rayleigh_ritz_lower_bound` & `sqd_nested_subspace_monotone`:
         Abstract order-theoretic monotonicity lemmas whose hypotheses carry the assumed
         global/subspace lower bounds; they do NOT formalize complex-Hermitian matrices,
         linear subspaces, or spectral Rayleigh-Ritz theory.
-/

namespace GaiaDR4RadicalMethods

-- ============================================================================
-- HELPER: Constructive finite sum over Fin n (zero Classical.choice)
-- ============================================================================
def sumFin : (n : Nat) -> (Fin n -> Int) -> Int
  | 0, _ => 0
  | n + 1, f => sumFin n (fun i => f i.castSucc) + f ⟨n, Nat.lt_succ_self n⟩

theorem sumFin_add (n : Nat) (f g : Fin n -> Int) :
    sumFin n (fun i => f i + g i) = sumFin n f + sumFin n g := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [sumFin]
    rw [ih (fun i => f i.castSucc) (fun i => g i.castSucc)]
    omega

theorem sumFin_mul_left (n : Nat) (c : Int) (f : Fin n -> Int) :
    sumFin n (fun i => c * f i) = c * sumFin n f := by
  induction n with
  | zero => simp [sumFin]
  | succ k ih =>
    simp only [sumFin]
    rw [ih (fun i => f i.castSucc), Int.mul_add]

theorem sumFin_mul_right (n : Nat) (f : Fin n -> Int) (c : Int) :
    sumFin n (fun i => f i * c) = sumFin n f * c := by
  induction n with
  | zero => simp [sumFin]
  | succ k ih =>
    simp only [sumFin]
    rw [ih (fun i => f i.castSucc), Int.add_mul]

theorem sumFin_zero (n : Nat) :
    sumFin n (fun _ => 0) = 0 := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [sumFin]
    rw [ih]
    omega

theorem sumFin_congr (n : Nat) (f g : Fin n -> Int) (h : ∀ i, f i = g i) :
    sumFin n f = sumFin n g := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [sumFin]
    rw [ih (fun i => f i.castSucc) (fun i => g i.castSucc) (fun i => h i.castSucc), h]

theorem sumFin_comm (m n : Nat) (f : Fin m -> Fin n -> Int) :
    sumFin m (fun i => sumFin n (fun j => f i j)) =
    sumFin n (fun j => sumFin m (fun i => f i j)) := by
  induction m with
  | zero =>
    simp only [sumFin]
    symm
    exact sumFin_zero n
  | succ k ih =>
    simp only [sumFin]
    rw [ih (fun i j => f i.castSucc j)]
    rw [← sumFin_add n (fun j => sumFin k (fun i => f i.castSucc j)) (fun j => f ⟨k, Nat.lt_succ_self k⟩ j)]

-- ============================================================================
-- THEOREM 1 (Method #3 AstroQEC): EXACT CYCLE GAUGE INVARIANCE (CB = 0)
-- ============================================================================
theorem cycle_gauge_invariance
    (c m n : Nat)
    (C : Fin c -> Fin m -> Int)
    (B : Fin m -> Fin n -> Int)
    (hExact : ∀ r j, sumFin m (fun e => C r e * B e j) = 0)
    (A : Fin m -> Int)
    (chi : Fin n -> Int) :
    ∀ r, sumFin m (fun e => C r e * (A e + sumFin n (fun j => B e j * chi j))) =
         sumFin m (fun e => C r e * A e) := by
  intro r
  have h1 :
      sumFin m (fun e => C r e * (A e + sumFin n (fun j => B e j * chi j))) =
      sumFin m (fun e => C r e * A e + C r e * sumFin n (fun j => B e j * chi j)) := by
    apply sumFin_congr
    intro e
    exact Int.mul_add (C r e) (A e) _
  rw [h1, sumFin_add]
  have h2 :
      sumFin m (fun e => C r e * sumFin n (fun j => B e j * chi j)) =
      sumFin n (fun j => sumFin m (fun e => C r e * B e j) * chi j) := by
    have h2a :
        sumFin m (fun e => C r e * sumFin n (fun j => B e j * chi j)) =
        sumFin m (fun e => sumFin n (fun j => (C r e * B e j) * chi j)) := by
      apply sumFin_congr
      intro e
      rw [← sumFin_mul_left]
      apply sumFin_congr
      intro j
      exact (Int.mul_assoc (C r e) (B e j) (chi j)).symm
    rw [h2a, sumFin_comm]
    apply sumFin_congr
    intro j
    exact sumFin_mul_right m (fun e => C r e * B e j) (chi j)
  rw [h2]
  have h3 : sumFin n (fun j => sumFin m (fun e => C r e * B e j) * chi j) = 0 := by
    have h3a :
        sumFin n (fun j => sumFin m (fun e => C r e * B e j) * chi j) =
        sumFin n (fun _ => 0) := by
      apply sumFin_congr
      intro j
      rw [hExact r j, Int.zero_mul]
    rw [h3a]
    exact sumFin_zero n
  rw [h3, Int.add_zero]

-- ============================================================================
-- THEOREM 2 (Method #3 AstroQEC): K_4 (lambda=3) UNIQUE 1-EDGE IDENTIFIABILITY
--   AND 4-CYCLE RING C_4 (lambda=2) NON-IDENTIFIABILITY COUNTEREXAMPLE
-- ============================================================================
-- K_4 vertices: 0, 1, 2, 3
-- K_4 edges: e0=(0,1), e1=(0,2), e2=(0,3), e3=(1,2), e4=(1,3), e5=(2,3)
def B_K4 : Fin 6 -> Fin 4 -> Int
  | ⟨0, _⟩, ⟨0, _⟩ => -1 | ⟨0, _⟩, ⟨1, _⟩ =>  1
  | ⟨1, _⟩, ⟨0, _⟩ => -1 | ⟨1, _⟩, ⟨2, _⟩ =>  1
  | ⟨2, _⟩, ⟨0, _⟩ => -1 | ⟨2, _⟩, ⟨3, _⟩ =>  1
  | ⟨3, _⟩, ⟨1, _⟩ => -1 | ⟨3, _⟩, ⟨2, _⟩ =>  1
  | ⟨4, _⟩, ⟨1, _⟩ => -1 | ⟨4, _⟩, ⟨3, _⟩ =>  1
  | ⟨5, _⟩, ⟨2, _⟩ => -1 | ⟨5, _⟩, ⟨3, _⟩ =>  1
  | _, _ => 0

-- 3 fundamental cycles of K_4 (beta_1 = 6 - 4 + 1 = 3):
--   r0: 0->1->2->0  => +e0 +e3 -e1
--   r1: 0->1->3->0  => +e0 +e4 -e2
--   r2: 0->2->3->0  => +e1 +e5 -e2
def C_K4 : Fin 3 -> Fin 6 -> Int
  | ⟨0, _⟩, ⟨0, _⟩ =>  1 | ⟨0, _⟩, ⟨1, _⟩ => -1 | ⟨0, _⟩, ⟨3, _⟩ =>  1
  | ⟨1, _⟩, ⟨0, _⟩ =>  1 | ⟨1, _⟩, ⟨2, _⟩ => -1 | ⟨1, _⟩, ⟨4, _⟩ =>  1
  | ⟨2, _⟩, ⟨1, _⟩ =>  1 | ⟨2, _⟩, ⟨2, _⟩ => -1 | ⟨2, _⟩, ⟨5, _⟩ =>  1
  | _, _ => 0

theorem k4_exact_CB_zero : ∀ (r : Fin 3) (v : Fin 4),
    sumFin 6 (fun e => C_K4 r e * B_K4 e v) = 0 := by
  decide

-- Constructive existential elimination over Fin 3 (zero Mathlib, zero Classical.choice)
theorem k4_no_zero_syndrome_col_disj :
    ∀ (e : Fin 6),
      C_K4 ⟨0, by decide⟩ e ≠ 0 ∨ C_K4 ⟨1, by decide⟩ e ≠ 0 ∨ C_K4 ⟨2, by decide⟩ e ≠ 0 := by
  decide

theorem k4_no_zero_syndrome_col : ∀ (e : Fin 6), ∃ (r : Fin 3), C_K4 r e ≠ 0 := by
  intro e
  rcases k4_no_zero_syndrome_col_disj e with h0 | h1 | h2
  · exact ⟨⟨0, by decide⟩, h0⟩
  · exact ⟨⟨1, by decide⟩, h1⟩
  · exact ⟨⟨2, by decide⟩, h2⟩

-- Every pair of distinct columns of C_K4 has a nonzero 2x2 minor (all 3 row-pairs checked by decide)
theorem k4_pairwise_minor_disj :
    ∀ (e1 e2 : Fin 6), e1 ≠ e2 ->
      (C_K4 ⟨0, by decide⟩ e1 * C_K4 ⟨1, by decide⟩ e2 ≠ C_K4 ⟨1, by decide⟩ e1 * C_K4 ⟨0, by decide⟩ e2) ∨
      (C_K4 ⟨0, by decide⟩ e1 * C_K4 ⟨2, by decide⟩ e2 ≠ C_K4 ⟨2, by decide⟩ e1 * C_K4 ⟨0, by decide⟩ e2) ∨
      (C_K4 ⟨1, by decide⟩ e1 * C_K4 ⟨2, by decide⟩ e2 ≠ C_K4 ⟨2, by decide⟩ e1 * C_K4 ⟨1, by decide⟩ e2) := by
  decide

theorem k4_pairwise_nonproportional_cols :
    ∀ (e1 e2 : Fin 6), e1 ≠ e2 ->
      ∃ (r1 r2 : Fin 3), C_K4 r1 e1 * C_K4 r2 e2 ≠ C_K4 r2 e1 * C_K4 r1 e2 := by
  intro e1 e2 hne
  rcases k4_pairwise_minor_disj e1 e2 hne with h01 | h02 | h12
  · exact ⟨⟨0, by decide⟩, ⟨1, by decide⟩, h01⟩
  · exact ⟨⟨0, by decide⟩, ⟨2, by decide⟩, h02⟩
  · exact ⟨⟨1, by decide⟩, ⟨2, by decide⟩, h12⟩

-- Consequence: K_4 uniquely identifies any single nonzero edge bias (d_eff = 3)!
theorem k4_unique_single_edge_identifiable
    (e1 e2 : Fin 6) (b1 b2 : Int)
    (hb1 : b1 ≠ 0) (hb2 : b2 ≠ 0)
    (hsyn : ∀ r : Fin 3, C_K4 r e1 * b1 = C_K4 r e2 * b2) :
    e1 = e2 ∧ b1 = b2 := by
  have heq : e1 = e2 := by
    by_cases h : e1 = e2
    · exact h
    · exfalso
      obtain ⟨r1, r2, hminor⟩ := k4_pairwise_nonproportional_cols e1 e2 h
      have h1 := hsyn r1
      have h2 := hsyn r2
      have hprod : (C_K4 r1 e1 * C_K4 r2 e2) * (b1 * b2) =
                   (C_K4 r2 e1 * C_K4 r1 e2) * (b1 * b2) := by
        calc
          (C_K4 r1 e1 * C_K4 r2 e2) * (b1 * b2)
            = (C_K4 r1 e1 * b1) * (C_K4 r2 e2 * b2) := by
                rw [Int.mul_assoc, Int.mul_left_comm (C_K4 r2 e2), ← Int.mul_assoc]
          _ = (C_K4 r2 e2 * b2) * (C_K4 r1 e1 * b1) := Int.mul_comm _ _
          _ = (C_K4 r2 e1 * b1) * (C_K4 r1 e2 * b2) := by rw [← h2, h1]
          _ = (C_K4 r2 e1 * C_K4 r1 e2) * (b1 * b2) := by
                rw [Int.mul_assoc, Int.mul_left_comm b1, ← Int.mul_assoc]
      have hbb : b1 * b2 ≠ 0 := Int.mul_ne_zero hb1 hb2
      have hcancel : C_K4 r1 e1 * C_K4 r2 e2 = C_K4 r2 e1 * C_K4 r1 e2 :=
        Int.eq_of_mul_eq_mul_right hbb hprod
      exact hminor hcancel
  refine ⟨heq, ?_⟩
  subst heq
  obtain ⟨r, hr⟩ := k4_no_zero_syndrome_col e1
  exact Int.eq_of_mul_eq_mul_left hr (hsyn r)

-- Counterexample: 4-cycle ring C_4 (lambda = 2, beta_1 = 1)
-- Edges: e0=(0,1), e1=(1,2), e2=(2,3), e3=(3,0)
def B_Ring4 : Fin 4 -> Fin 4 -> Int
  | ⟨0, _⟩, ⟨0, _⟩ => -1 | ⟨0, _⟩, ⟨1, _⟩ =>  1
  | ⟨1, _⟩, ⟨1, _⟩ => -1 | ⟨1, _⟩, ⟨2, _⟩ =>  1
  | ⟨2, _⟩, ⟨2, _⟩ => -1 | ⟨2, _⟩, ⟨3, _⟩ =>  1
  | ⟨3, _⟩, ⟨3, _⟩ => -1 | ⟨3, _⟩, ⟨0, _⟩ =>  1
  | _, _ => 0

def C_Ring4 : Fin 1 -> Fin 4 -> Int
  | ⟨0, _⟩, _ => 1

theorem ring4_exact_CB_zero : ∀ (r : Fin 1) (v : Fin 4),
    sumFin 4 (fun e => C_Ring4 r e * B_Ring4 e v) = 0 := by
  decide

theorem ring4_counterexample_not_identifiable :
    ∃ (e1 e2 : Fin 4) (b1 b2 : Int),
      e1 ≠ e2 ∧ b1 ≠ 0 ∧ b2 ≠ 0 ∧ (∀ r : Fin 1, C_Ring4 r e1 * b1 = C_Ring4 r e2 * b2) := by
  refine ⟨⟨0, by decide⟩, ⟨1, by decide⟩, 1, 1, by decide, by decide, by decide, ?_⟩
  intro r
  match r with
  | ⟨0, _⟩ => rfl

-- ============================================================================
-- THEOREM 3 (Method #1 LCU): EXACT CAUCHY-SCHWARZ ALPHA BOUND
--   (sum |y_i|)^2 <= n * (sum y_i^2)  <=>  alpha = ||y||_1 / ||y||_2 <= sqrt(n)
-- ============================================================================
def sumAbs : List Int -> Int
  | [] => 0
  | x :: xs => Int.natAbs x + sumAbs xs

def sumSq : List Int -> Int
  | [] => 0
  | x :: xs => x * x + sumSq xs

theorem int_sq_nonneg (x : Int) : 0 ≤ x * x := by
  cases Int.le_total 0 x with
  | inl h => exact Int.mul_nonneg h h
  | inr h =>
    have hneg : 0 ≤ -x := by omega
    have hmul : 0 ≤ (-x) * (-x) := Int.mul_nonneg hneg hneg
    rw [Int.neg_mul_neg] at hmul
    exact hmul

theorem two_mul_le_len_sq_add_sumSq (a : Int) (xs : List Int) :
    2 * (a * sumAbs xs) ≤ (xs.length : Int) * (a * a) + sumSq xs := by
  induction xs with
  | nil =>
    simp [sumAbs, sumSq]
  | cons y ys ih =>
    simp only [sumAbs, sumSq, List.length_cons]
    let b : Int := (Int.natAbs y : Int)
    have hsq : 0 ≤ (a - b) * (a - b) := int_sq_nonneg (a - b)
    have habs_sq : b * b = y * y := Int.natAbs_mul_self' y
    have hstep : 2 * (a * b) ≤ a * a + y * y := by
      have hexp : (a - b) * (a - b) = a * a - (a * b + b * a) + b * b := by
        rw [Int.sub_mul, Int.mul_sub, Int.mul_sub]
        omega
      have hc : b * a = a * b := Int.mul_comm b a
      rw [hexp, hc, habs_sq] at hsq
      omega
    have hlen : ((ys.length + 1 : Nat) : Int) * (a * a) = (ys.length : Int) * (a * a) + a * a := by
      have hc : ((ys.length + 1 : Nat) : Int) = (ys.length : Int) + 1 := by omega
      rw [hc, Int.add_mul, Int.one_mul]
    change 2 * (a * (b + sumAbs ys)) ≤ ((ys.length + 1 : Nat) : Int) * (a * a) + (y * y + sumSq ys)
    rw [hlen, Int.mul_add, Int.mul_add]
    omega

theorem lcu_cauchy_schwarz_alpha_bound (xs : List Int) :
    sumAbs xs * sumAbs xs ≤ (xs.length : Int) * sumSq xs := by
  induction xs with
  | nil =>
    simp [sumAbs, sumSq]
  | cons y ys ih =>
    simp only [sumAbs, sumSq, List.length_cons]
    let a : Int := (Int.natAbs y : Int)
    let S : Int := sumAbs ys
    let Q : Int := sumSq ys
    let k : Int := (ys.length : Int)
    have habs_sq : a * a = y * y := Int.natAbs_mul_self' y
    have hcross : 2 * (a * S) ≤ k * (a * a) + Q := two_mul_le_len_sq_add_sumSq a ys
    have hlhs : (a + S) * (a + S) = a * a + 2 * (a * S) + S * S := by
      rw [Int.add_mul, Int.mul_add, Int.mul_add]
      have hc : S * a = a * S := Int.mul_comm S a
      omega
    have hrhs : ((ys.length + 1 : Nat) : Int) * (y * y + Q) =
                k * (y * y) + k * Q + y * y + Q := by
      have hc : ((ys.length + 1 : Nat) : Int) = k + 1 := by omega
      rw [hc, Int.add_mul, Int.one_mul, Int.mul_add]
      omega
    change (a + S) * (a + S) ≤ ((ys.length + 1 : Nat) : Int) * (y * y + Q)
    rw [hlhs, hrhs, ← habs_sq]
    exact by
      have hih : S * S ≤ k * Q := ih
      omega

-- ============================================================================
-- THEOREM 4 (Method #1 Bit-Compiled RZ): EXACT MULTIPLIER-FREE BINARY PHASE
-- ============================================================================
def evalBits : List Bool -> Nat
  | [] => 0
  | false :: bs => 2 * evalBits bs
  | true :: bs => 1 + 2 * evalBits bs

def sumWeightedPowers (w : Int) : List Bool -> Int
  | [] => 0
  | false :: bs => sumWeightedPowers (2 * w) bs
  | true :: bs => w + sumWeightedPowers (2 * w) bs

theorem phase_bit_decomposition_additive (w : Int) (bits : List Bool) :
    w * (evalBits bits : Int) = sumWeightedPowers w bits := by
  induction bits generalizing w with
  | nil =>
    simp [evalBits, sumWeightedPowers]
  | cons b bs ih =>
    cases b with
    | false =>
      simp only [evalBits, sumWeightedPowers]
      have hcast : ((2 * evalBits bs : Nat) : Int) = 2 * (evalBits bs : Int) := by omega
      rw [hcast, ← ih (2 * w)]
      rw [Int.mul_comm 2 w, Int.mul_assoc]
    | true =>
      simp only [evalBits, sumWeightedPowers]
      have hcast : ((1 + 2 * evalBits bs : Nat) : Int) = 1 + 2 * (evalBits bs : Int) := by omega
      rw [hcast, Int.mul_add, Int.mul_one, ← ih (2 * w)]
      rw [Int.mul_comm 2 w, Int.mul_assoc]

-- ============================================================================
-- THEOREM 5 (Method #2 SQD): VARIATIONAL RAYLEIGH-RITZ LOWER BOUND & MONOTONICITY
-- ============================================================================
theorem sqd_rayleigh_ritz_lower_bound
    {V S : Type}
    (Q normSq : V -> Int)
    (E0 : Int)
    (hGlobalLB : ∀ u : V, E0 * normSq u ≤ Q u)
    (embed : S -> V) :
    ∀ v : S, E0 * normSq (embed v) ≤ Q (embed v) := by
  intro v
  exact hGlobalLB (embed v)

theorem sqd_nested_subspace_monotone
    {S1 S2 : Type}
    (E_S1 E_S2 : Int)
    (energy : S2 -> Int)
    (incl : S1 -> S2)
    (hMin2 : ∀ w : S2, E_S2 ≤ energy w)
    (hAch1 : ∃ v : S1, energy (incl v) = E_S1) :
    E_S2 ≤ E_S1 := by
  obtain ⟨v, hv⟩ := hAch1
  rw [← hv]
  exact hMin2 (incl v)

end GaiaDR4RadicalMethods

-- Strict axiom audit for every single theorem (must show ZERO sorry, ZERO Classical.choice!)
#print axioms GaiaDR4RadicalMethods.cycle_gauge_invariance
#print axioms GaiaDR4RadicalMethods.k4_exact_CB_zero
#print axioms GaiaDR4RadicalMethods.k4_unique_single_edge_identifiable
#print axioms GaiaDR4RadicalMethods.ring4_exact_CB_zero
#print axioms GaiaDR4RadicalMethods.ring4_counterexample_not_identifiable
#print axioms GaiaDR4RadicalMethods.lcu_cauchy_schwarz_alpha_bound
#print axioms GaiaDR4RadicalMethods.phase_bit_decomposition_additive
#print axioms GaiaDR4RadicalMethods.sqd_rayleigh_ritz_lower_bound
#print axioms GaiaDR4RadicalMethods.sqd_nested_subspace_monotone
