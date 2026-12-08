# Round-1 Council Brief from the Claude Opus seat (DDRA)

**Status:** I have not run any queries. Every number below comes from your findings or from my own order-of-magnitude arithmetic, and I mark the arithmetic as such. The thresholds should be pre-registered before anyone queries the data.

---

## 0. Three problems that change the story

1. **Finding #1 uses the wrong base rate, and the "bug" is partly real physics.**
   - Gaia RVS measures almost no white-dwarf RVs, so `rv_spect = NaN` given "WD" is close to certain. That means 7/7 NaN is expected. The `p = 6.8e-4` figure assumes the all-star NaN rate and should not be used.
   - With `v_r` unknown, perspective acceleration is a real effect. It is always collinear with proper motion (PM). `rv_astrom` exists to measure exactly that.
   - The actual defect is narrower: flagging `accel_tan_snr > 2` as a companion signal without first subtracting perspective acceleration at `v_r = rv_astrom`.
   - A deeper trap: for WDs, a spectroscopic RV includes a gravitational redshift of about 30–60 km/s. Subtracting perspective acceleration using that RV creates a fake acceleration. My estimate for van Maanen: about 0.057 mas/yr², roughly 9σ.
   - This turns into H1 below, which I think is the best result on the table.

2. **Finding #2's "no correlation" result is underpowered.**
   - With N = 64, r = 0.038 has a 95% interval of about ±0.25, so it cannot rule out a perspective term buried in noise.
   - The typical size of that term is v_t²/d ≈ (30 km/s)²/10 pc ≈ **+0.09 m/s/yr**. That is the same order as your median of +0.145 m/s/yr.

3. **The PAIR_M1 heavy secondaries in Finding #5 are tail-selected.**
   - The 68 systems were picked from the extreme tail of a much larger catalogue.
   - The flagship was then chosen after looking at its vector checks.
   - Any significance has to be calibrated against the parent population, not quoted per object.

---

## 1. Red-team of findings (a)–(d)

### (a) `484349582303865088` and the 68 PAIR_M1 systems with m2 > 3 M☉

**Sharpest failure mode: PSF blending.** At 0.427″ with ΔG = 2.74 (flux ratio ≈ 12.5), the fainter star's measured position is pulled along the separation vector by an amount that changes with scan angle and over time. A blending error therefore lies along the pair axis **by construction**.

So the "four antiparallel central-force checks" can't tell gravity from blending, because both predict alignment with the separation vector. `blended_transits = 66` and `tuwe2 = 1.46` point the same way.

**Physical prior:**
- G2 = 11.53 at 70.5 pc gives M_G ≈ 7.3, roughly a K7–M0 dwarf of about 0.6 M☉.
- So m2 = 7.2 M☉ means a dark object of about 6.5 M☉ in a hierarchical system within about 30 AU.
- 68 such systems within 300 pc is plausibly one to two orders of magnitude above population-synthesis expectations. Gaia BH1, the nearest known black hole, is at about 480 pc.

**Decisive tests:**
1. **Repulsive-configuration decoy (primary test).** Count resolved pairs whose accelerations look like a central force but point the wrong way: `cos(a1,dr) < −0.9` and `cos(a2,dr) > +0.9`. Gravity never produces this; blending can produce either sign.
   - Statistic: R(s) = N_attractive / N_repulsive in separation bins <0.6″, 0.6–1.5″ and >2″.
   - **Kill:** R(<0.6″) is within 2σ of 1, or the fraction with m2 > 3 falls monotonically with separation. Test that trend with Spearman ρ, permuting over pairs.
2. **Kepler closure.** Compute Γ_K = |a1 − a2| · s² / [G(m1 + m2)].
   - Projection requires Γ_K ≤ 1, with a known distribution for isotropic orbits.
   - Check that the ratio |a1|/|a2| matches m2/m1 from photometry.
   - Blending predicts |a2| far above its expected value with |a1| near zero.
   - Reference scale (my arithmetic): at 30.1 AU and 70.5 pc, 9.05 M☉ gives |a_rel| ≈ 5.6 mas/yr². A 2.5 M☉ system gives about 1.55 mas/yr².
3. **Blending regression.** Regress `m2` on `blended_transits / n_transits`, ΔG and s across all 68 systems plus a control sample of PAIR_M1 systems with m2 < 1.5. A significant slope on the blending fraction kills the population as astrophysical.

### (b) van Maanen's Star: 1.331 vs 0.022 mas/yr²

**Sharpest failure mode: parameter degeneracy, not a contradiction.**
- Both solutions are fitted to the same 66-month epoch data.
- A real acceleration of 1.33 mas/yr² would leave about ±5 mas of quadratic residual at the ends of the window. NSD could not then reach χ²_ν = 1.14.
- So the NSS solution's acceleration is almost certainly being cancelled by its own jerk, its PM offsets and the e = 0.685 orbit. The 1.33 is a reparametrisation, not a measurement.

**Supporting facts:**
- The star sits at ecliptic latitude **β ≈ +0.1°** (my calculation). Scan-angle coverage there is the most anisotropic on the sky.
- The proper motion is about 3″/yr, and the source is a DZ white dwarf with metal lines.
- Physical prior against the orbit: a P = 6.24 d, e = 0.685 brown dwarf around a white dwarf should have been tidally circularised. Its progenitor's AGB envelope (radius of order an AU) would have swallowed an orbit at 0.058 AU.
- Perspective acceleration alone at v_r = −12 km/s is about 0.017 mas/yr² (my calculation). A PM-collinear 1.33 mas/yr² would need v_r ≈ 900 km/s.

**Decisive tests:**
1. **Model-prediction difference (parametrisation-invariant).** Propagate both full models, NSS (orbit + acceleration + jerk) and NSD (7-parameter plus perspective), to the actual epoch-astrometry timestamps. Compute the RMS of the along-scan difference.
   - If RMS ≲ 0.1 mas, the 1.33 is a degenerate reparametrisation and there is nothing to explain.
   - Also compare `pmra`, `pmdec` and `parallax` between the two solutions. Offsets near 1.33 × Δt are the giveaway.
2. **Nested refit on public epoch astrometry.** Fit 5p, 7p, 9p, 7p plus a Keplerian at P = 6.238 d, and the Keplerian with acceleration fixed at 0.022.
   - Require ΔBIC > 10 for the orbit.
   - Compute the window function of the timestamps and test 6.238 d against scan-law aliases: the 6 h spin, the 63 d precession and their beats.
   - **Kill:** the period aliases at FAP < 1% under a scan-angle-preserving residual bootstrap.
3. **Population collinearity test.** Across all `OrbitalAlternativeJerk` solutions, regress |cos(accel, PM)| on μ·ϖ. Rising collinearity with the perspective-sensitivity term indicates a systematic modelling defect.
4. **Spectroscopic check outside Gaia.** The orbit predicts K1 ≈ 2.7 km/s. Archival UVES or HIRES Ca II H&K RVs at about 0.5 km/s precision settle it directly.
5. **Check the literature RV.** Confirm whether the "−12 ± 7 km/s" literature value is the *apparent* spectroscopic RV (which includes gravitational redshift) or a kinematic RV.
   - If it is apparent and it matches `rv_astrom`, then v_gr ≈ 0. That contradicts the roughly 40 km/s expected for a 0.68 M☉ WD at about 10σ.
   - That would point to a problem in NSD itself, not in NSS.

### (c) The 5σ positive `accel_spect` asymmetry

**Sharpest failure modes (two populations, two causes):**
- **Quiet stars:** an uncorrected (or doubly handled) perspective RV acceleration, v_t²/d, which is positive by definition, plus the HARPS June 2015 fibre-upgrade step of order +10 m/s, which depends on spectral type. Over a baseline of about 15 years that step looks like a slope of about +0.5–1 m/s/yr.
- **The seven M dwarfs:** with slopes of 95–474 m/s/yr this can't be HARPS (4.7 km/s per decade). It must be mixed instruments, CCF masks or templates with km/s-level zero points.

**Decisive tests:**
1. **Fixed-slope regression.** Regress `accel_spect` on `persp_accel_rv` and test β = 1 (uncorrected), β = 0 (correct) and β = −1 (double-subtracted). Use inverse-variance weights and lean on high-μ stars such as Barnard's Star, where the term is 4.5 m/s/yr.
2. **2015 split.** Refit each star with per-instrument offsets (HARPS-pre, HARPS-post, HARPS-N, ESPRESSO, CORALIE, SOPHIE).
   - Do the sign test separately for stars observed entirely before or entirely after 2015.
   - **Kill (of the "physics" reading):** the asymmetry disappears within single-instrument, single-era subsets.
3. **Geometric impossibility for the seven M dwarfs.** The tangential acceleration that goes with a radial acceleration a_r is dμ/dt [mas/yr²] = a_r [km/s/yr] × ϖ [mas] / 4.74047.
   - For 474 m/s/yr at ϖ ≈ 100 mas that is about **10 mas/yr²**, roughly 1000 × DR4 precision.
   - A null tangential acceleration requires the companion to lie within ≲ 0.3° of the line of sight. For an isotropic orientation the chance is about 10⁻⁵ per star.
   - Seven such stars, all with positive sign, rules out real companions.
4. **Gaia DR4 RVS check.** G 111-47 at 474 m/s/yr predicts about 2.6 km/s of drift inside the DR4 window. Prediction: `rv_chisq_pvalue < 0.01` and `rv_amplitude_robust ≳ 2.6 km/s`.
   - A flat RVS series confirms that the DACE trends are artifacts.

### (d) 32 VIM Cepheids (AW Per, −177 μas)

**Sharpest failure mode: colour leaking into the astrometry.**
- A Cepheid's BP−RP changes by about 0.3–0.5 mag over its pulsation cycle.
- AGIS chromaticity calibration uses one colour per source. The resulting colour error is correlated with brightness, and the VIM model, which assumes position offset ∝ flux, absorbs it.
- The 4.49σ figure is also suspect: the error on a difference between nested estimators is the Hausman form, σ² = σ²_VIM − σ²_5p, not either σ alone.

**Decisive tests:**
1. **Split-half direction stability.** Fit VIM on the first and second 33 months separately and compute cos(ΔPA) between the two vectors. A real companion gives about 1; a chromatic or scan-projected artifact gives about 0.
2. **Amplitude driver.** Regress |D_VIM| and |Δϖ| on the colour amplitude A(BP−RP) and on the flux contrast predicted from known companions. A significant colour slope is the artifact signature.
3. **External truth.** The VIM position angle and the implied separation ρ = |D|/Δf must match known companions from Kervella+2019 PMa, Gallenne GRAVITY/CHARA, and AW Per's long-period companion.
4. **Payoff test.** Compare PL Wesenheit residual scatter using ϖ_5p versus ϖ_VIM against HST photometric parallaxes.
   - **Kill:** VIM does not reduce excess scatter (F-test) and the PA test fails.

---

## 2. Five testable hypotheses for tonight

### H1. Astrometric gravitational redshifts of white dwarfs: a WD mass–radius relation with no spectral modelling

**Hypothesis.** DR4's 66-month baseline makes `rv_astrom` precise to a few km/s for nearby, high-PM white dwarfs such as van Maanen (±3.4 km/s), Wolf 489, LAWD 37, LAWD 26 and 40 Eri B. The astrometric RV is purely kinematic. So v_gr = v_spec,apparent − v_astrom = 0.636 (M/M☉)(R☉/R) km/s, measured directly.

- This would be the first astrometric measurement of white-dwarf gravitational redshift, a direct test of the degenerate-matter equation of state and core composition.
- It also turns Finding #1 from a bug report into a result.

**Tables and statistic.**
- `NearestStarsDynamics.rv_astrom` (and its error), restricted to WD candidates from `gaia_source`/XP, plus literature apparent RVs (Zuckerman+03, Falcon+10/12, archival UVES).
- Photometric M and R from DR4 parallax plus XP, which gives a predicted v_gr.
- Statistic: weighted slope of v_gr,obs against v_gr,pred.

**Pre-registered kill criteria.**
- Slope consistent with 0, or with 1 ± 0.15 failing.
- Sign test: v_gr > 0 for at most 60% of stars.
- Leave-one-out influence check: no single WD may drive more than 50% of the result.
- Null: randomly reassign spectroscopic RVs among the WDs (5000 shuffles).

**Why Kervella cares.** It uses his own NSD product and the perspective-acceleration formalism he leads, it fixes the corrigendum issue, and it is A&A Letter material.

### H2. Closing the Milky Way Cepheid-anchor loophole for H0 at better than 1%

**Hypothesis.** Undetected companions (VIM, NSS acceleration, PMa) plus the bright-star (G ≈ 5–9) parallax zero-point bias the Gaia anchor of the distance ladder.

- An 8% H0 change needs about a 30 μas parallax-scale error at typical anchor parallaxes of 0.3–0.5 mas.
- DR4 can either exclude this at more than 5σ or detect a 1–2% shift.
- The MW anchor is only one of three (with NGC 4258 and the LMC). The likely strong outcome is closing this route, not resolving the tension.

**Tables and statistic.**
- Cepheid-minus-cluster offset: Δ_zp = ⟨ϖ_Ceph − ϖ_cluster⟩, using `vari_cepheid` × open-cluster members from `gaia_source` (Hunt & Reffert membership).
- Compute it separately for a binary-flagged subset (`nss_vim_fl`, `nss_two_body_orbit`, acceleration solutions, Hipparcos–DR4 PMa > 3σ) and a clean subset.
- Then compute the W_H PL zero-point shift δM.
- LMC cross-check: `LmcSmcMembers` gives the zero-point at faint magnitudes.

**Pre-registered kill criteria.**
- Romano–Wolf FWER across the grid of G bins × binarity flags.
- ICP: the PL zero-point must be invariant across binary versus clean environments.
- Hypothesis dead if |δM| < 0.01 mag and the binary/clean difference is under 2σ.

**Why Kervella cares.** It combines his Cepheid binarity programme (PMa 2019, interferometric companions) with the Hubble tension.

### H3. Wide-binary gravity test with DR4 multiplicity vetoes

**Hypothesis.** Hidden triples inflate the velocity boost at low acceleration. That boost has been read as Newtonian dynamics by some groups and as MOND-like by others (Chae vs. Banik).

- DR4 can veto triples *directly* through NSS solutions, `rv_chisq`, epoch-RVS scatter and Hipparcos–DR4 PMa, instead of modelling the contamination statistically.
- Proper-motion precision improves by about 2.7× over DR3.
- At 200 pc and s = 10 kAU, the orbital Δμ is about 0.39 mas/yr. DR4 measures that well.

**Tables and statistic.**
- Pairs within 250 pc, self-joined in HEALPix chunks.
- Veto both components on: any `nss_*` solution, RUWE > 1.2, `ipd_frac_multi_peak`, `spurious_signal`, or excess in `all_source_rvs`.
- Normalised velocity ṽ = Δv_proj / √(G M_tot / s).
- Statistic: Γ = log₁₀ of the ṽ distribution in the low-acceleration regime (g_N < a₀) relative to a Newtonian control bin (s < 1 kAU), with Monte Carlo projection.

**Pre-registered kill criteria.**
- ICP across distance shells (50–100, 100–150, 150–250 pc), Galactic latitude and [M/H].
- A real gravitational effect cannot depend on distance from the Sun at fixed s and g_N. If invariance is rejected at α = 0.05, the signal is contamination.
- Null: shuffle pairs between members.
- MOND predicts about 1.15–1.2 in velocity, allowing for the external-field effect. Newton is confirmed if the Γ confidence interval excludes it at 5σ.

**Why Kervella cares.** PMa-based companion vetoes are his method, and the result would be Nature/Science-level either way.

### H4. Is the lower mass gap filled? A dark-companion census with decoy-calibrated FDR

**Hypothesis.** Field binaries host dark companions of 2.5–5 M☉, which would discriminate between rapid and delayed supernova engines.

**Tables and statistic.**
- `nss_masses` across ORBITAL, ASTROSPECTROSB1, PAIR, VIMO, plus `vari_compact_companion` and `BhTwoBodyOrbit`.
- For each system, use a two-component XP fit to find M_lum,max, the largest main-sequence companion mass allowed by the photometry.
- Dark-excess score: X = (M_2,dyn − M_lum,max)/σ.

**The decoy idea.** Physics cannot produce X ≪ 0 beyond noise, so the negative tail is a decoy set.
- FDR(t) ≈ N(X < −t)/N(X > t), computed per method, period bin and G bin. This is the target–decoy approach from proteomics.
- Add the "repulsive" decoy from (a) for PAIR systems.

**Pre-registered kill criteria.**
- e-BH at FDR 0.05 on per-candidate likelihood-ratio e-values.
- No candidates in 2.5–5 M☉ surviving decoy-calibrated FDR means the gap is empty in DR4.
- Fit a hierarchical mixture model; the "gap" component must have Bayes factor > 20.

**Why Kervella cares.** The `nss_masses` and PAIR methods match his PMa approach, and it settles the provenance of Finding #5.

### H5. Gaia measuring convection cells: photocentre jitter on AGB stars and red supergiants follows the pressure scale height

**Hypothesis.** 3D radiation-hydrodynamics models predict photocentre jitter σ_c of about 5–11% of the stellar radius (Chiavassa+2018), scaling with the pressure scale height H_p ∝ T_eff R² / M.

- DR4 epoch residuals for roughly 10⁵ LPVs would test the convective-cell scaling law across the HR diagram.
- The same jitter sets the precision floor for the Mira PL route to H0.

**Tables and statistic.**
- `vari_long_period_variable` × epoch-astrometry residual RMS minus the G-dependent instrumental floor, calibrated on non-variable stars of matched G and colour.
- σ_c [AU] = σ_res / ϖ.
- Fit log σ_c = α log(T_eff R²/M) + c. The prediction is α ≈ 1.
- Separate convection from companions with the split-half VIM-direction test: convection is incoherent (⟨cos ΔPA⟩ ≈ 0), a companion is coherent.

**Pre-registered kill criteria.**
- ICP: σ_c in AU must not depend on distance at fixed (T_eff, L). Distance dependence means the instrumental floor leaked through.
- α inconsistent with 1 at 3σ.
- Null: shuffle residuals among stars matched in G and colour.

**Why Kervella cares.** It connects directly to his Betelgeuse and AGB interferometry and his Nov 2026 `vimbinary` VIM+convection framework.

---

**Recommended order for tonight:** the cheap, decisive kills first — the (c3) geometric test, the (b1) model-prediction difference, the (a1) repulsive decoy and the (d1) split-half test. Then H1, which needs about 10 rows plus the literature, then H4 and H2. H3 and H5 are multi-night efforts.
