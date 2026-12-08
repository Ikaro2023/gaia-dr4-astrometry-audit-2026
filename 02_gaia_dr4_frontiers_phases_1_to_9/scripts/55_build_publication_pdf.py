"""Step 55 (updated for Nine-Phase Closure): Render clean, publication-grade two-column academic PDF of the complete 9-phase Gaia DR4 Frontiers manuscript via headless Chrome/Edge."""
import base64, os, shutil, subprocess

BASE = r"C:\Users\OFFICE3\.gemini\antigravity\scratch\gaia_dr4_frontiers_20261207"
MAN = os.path.join(BASE, "manuscript")
FIG = os.path.join(BASE, "figures")
ART = r"C:\Users\OFFICE3\.gemini\antigravity\brain\0ff9f9f4-542b-4c4a-8f61-02dd7f282100"


def b64_img(fname):
    p = os.path.join(FIG, fname)
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode("ascii")


img_p6_1 = b64_img("fig_p6_1_v3_7th_holdout_and_followup.png")
img_p7_1 = b64_img("fig_p7_1_v4_lpvveto_qualified.png")
img_p8_1 = b64_img("fig_p8_1_zp_v4_multihemisphere_qualified.png")
img_p9_1 = b64_img("fig_p9_1_zp_v5_blind_discovery.png")

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Pre-Registered Astrometric Frontiers in Gaia DR4 (Nine-Phase Study)</title>
<style>
  @page {{ size: A4; margin: 15mm 13.5mm 15mm 13.5mm; }}
  body {{ font-family: "Georgia", "Times New Roman", serif; font-size: 9.0pt; line-height: 1.35; color: #111; margin: 0; }}
  .title-block {{ text-align: center; border-bottom: 1.4pt solid #1e293b; padding-bottom: 7pt; margin-bottom: 9pt; }}
  h1 {{ font-size: 14.0pt; line-height: 1.22; margin: 0 0 4pt 0; color: #0f172a; }}
  .authors {{ font-size: 9.2pt; font-style: italic; color: #334155; margin-bottom: 3pt; }}
  .meta {{ font-size: 7.8pt; font-family: "Consolas", monospace; color: #475569; }}
  .abstract {{ background: #f8fafc; border-left: 2.5pt solid #1d4ed8; padding: 6.5pt 9.5pt; margin: 0 0 10pt 0; font-size: 8.4pt; text-align: justify; }}
  .abstract strong {{ color: #0f172a; }}
  .twocol {{ column-count: 2; column-gap: 13pt; text-align: justify; }}
  h2 {{ font-size: 10.3pt; color: #0f172a; border-bottom: 0.6pt solid #cbd5e1; padding-bottom: 2pt; margin: 9pt 0 4.5pt 0; break-after: avoid; }}
  h3 {{ font-size: 9.2pt; color: #1e293b; margin: 6.5pt 0 2.5pt 0; break-after: avoid; }}
  p {{ margin: 0 0 5pt 0; }}
  ul, ol {{ margin: 2pt 0 5.5pt 0; padding-left: 13pt; }}
  li {{ margin-bottom: 2pt; }}
  code {{ font-family: "Consolas", monospace; font-size: 7.8pt; background: #f1f5f9; padding: 0.5pt 2pt; border-radius: 2pt; }}
  .eq {{ text-align: center; font-style: italic; margin: 4.5pt 0; padding: 3pt; background: #fcfcfd; border: 0.4pt solid #e2e8f0; font-size: 8.2pt; break-inside: avoid; }}
  .wide {{ margin: 8pt 0; break-inside: avoid; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 7.2pt; margin: 3.5pt 0 5pt 0; }}
  th {{ background: #0f172a; color: #fff; padding: 3pt 3.5pt; text-align: left; font-weight: bold; }}
  td {{ border-bottom: 0.5pt solid #cbd5e1; padding: 2.6pt 3.5pt; }}
  tr.hl {{ background: #ecfdf5; font-weight: bold; }}
  tr.warn {{ background: #fff7ed; }}
  .figbox {{ margin: 7pt 0; text-align: center; break-inside: avoid; }}
  .figbox img {{ max-height: 112mm; width: auto; max-width: 100%; border: 0.5pt solid #cbd5e1; }}
  .cap {{ font-size: 7.7pt; color: #334155; text-align: justify; margin-top: 2.5pt; line-height: 1.26; }}
  .caveat {{ background: #fffbeb; border-left: 2.2pt solid #d97706; padding: 4.5pt 6.5pt; font-size: 7.85pt; margin: 4.5pt 0; break-inside: avoid; }}
  .refs {{ font-size: 7.6pt; line-height: 1.26; }}
  .refs p {{ padding-left: 11pt; text-indent: -11pt; margin-bottom: 2pt; }}
</style>
</head>
<body>

<div class="title-block">
  <h1>Pre-Registered Astrometric Frontiers in <i>Gaia</i> DR4: A Qualified LPV-Vetoed Eccentric Epoch Trigger, Multi-Hemisphere Parallax Zero-Point Diagnostics, AGB Convection, and Wide-Binary Dynamics</h1>
  <div class="authors">Gaia DR4 Frontiers Program — Cryptographically Pre-Registered &amp; Nine-Times Dual-Audited Study</div>
  <div class="meta">December 7, 2026 &nbsp;|&nbsp; Locks: f9fe21c..5f5151b &nbsp;|&nbsp; P9 Commit: 6b3a408 (21/21 Git-blob SHA-256) &nbsp;|&nbsp; DDRA Head: seq 135 (verified, 0 overrides)</div>
</div>

<div class="abstract">
  <strong>Abstract.</strong> We present a nine-phase, cryptographically pre-registered, and nine-times independently dual-audited investigation of four astrometric frontiers in <i>Gaia</i> Data Release&nbsp;4 (DR4): (1) a blind, <code>astrometric_excess_noise</code>-free eccentric Thiele–Innes epoch-orbit trigger (<code>v1</code>–<code>v4</code>); (2) external calibration and systematic diagnostics of the bright-star <i>Gaia</i> DR4 parallax zero-point (<code>ZP-v1</code>–<code>ZP-v5</code>); (3) raw along-scan (AL) epoch astrometry of pulsating Mira/AGB stars versus unfiltered brightness-matched controls; and (4) wide-binary internal dynamics testing Newton+triples against QUMOND. Following seven prior holdouts (2,901 blacklisted stars) and Phase-6 external follow-up showing that 11/17 (64.7%) blind <code>v3</code> triggers across 1,379 stars were long-period variables/Miras/AGB stars (while 3/17 were non-LPV binaries including SIMBAD <code>SB*</code> BD&minus;13&nbsp;103 at RUWE&nbsp;=&nbsp;1.154, <i>P</i>&nbsp;=&nbsp;134.3&nbsp;d, &Delta;BIC&nbsp;=&nbsp;88.8), our standalone locked <code>v4</code> trigger (<code>PHASE7_V4_STANDALONE_LOCK.json</code>, commit <code>2058e87</code>, 0-byte post-lock diff) adds a uniform catalogue <code>LPV</code> veto and balanced 150&nbsp;Mid&nbsp;+&nbsp;150&nbsp;Clean null hosts on an eighth disjoint holdout (<i>N</i>&nbsp;=&nbsp;543 blind stars across 12/12 HEALPix pixels, 52,861 git-archived transits). All five clauses pass and reproduce byte-identically offline (1,228&times;30 trials, 543&times;10 calibrations, 18/18 SHA-256 hashes): blind trigger rate 7/543&nbsp;=&nbsp;1.29% (<i>u</i><sub>95</sub>&nbsp;=&nbsp;2.64%; narrow sub-bands [11.0,12.5) 1/130 <i>u</i><sub>95</sub>&nbsp;=&nbsp;4.23%, [12.5,16.0] 2/144 <i>u</i><sub>95</sub>&nbsp;=&nbsp;4.92%), balanced nulls 2/300&nbsp;=&nbsp;0.67% (<i>q</i><sub>99</sub>&nbsp;=&nbsp;+14.46&nbsp;&lt;&nbsp;16.0), injection power 167/169&nbsp;=&nbsp;98.8% (94.0% exact &lt;5% period), and 51/51&nbsp;=&nbsp;100% known NSS recovery (98.0% exact period). Unanimously approved by Claude Opus and OpenAI Codex (<code>gpt-6.1-sol</code>), <code>gaia_dr4_aenfree_eccentric_epoch_search_v4</code> is formally promoted to <b>QUALIFIED (<code>V4_INDEPENDENT_REPLICATED</code>)</b> in the DDRA ledger (<code>seq&nbsp;123</code>) solely as a calibrated blind trigger. On the bright-star parallax zero-point frontier, Phases&nbsp;6–9 test all-sky blue wide binaries (<i>N</i>&nbsp;=&nbsp;1,243), 15 multi-hemisphere globular clusters, 12 LMC and 8 SMC outer fields, 56,284 12-pixel <i>Gaia</i> DR4 QSO candidates (+1.03&plusmn;0.57&nbsp;&mu;as after subtracting <code>tentative_parallax_bias</code>, &chi;<sup>2</sup>/dof&nbsp;=&nbsp;0.99), and Stassun&nbsp;&amp;&nbsp;Torres (2016) detached EBs (+3.58&plusmn;9.61&nbsp;&mu;as clipped; +5.95&plusmn;11.76&nbsp;&mu;as unclipped). Crucially, blind zero-overlap Phase-9 replication (<code>ZP-v5</code>, 0 overlap with 127,495 prior stars, 21/21 Git-blob SHA-256 and 810/810 scalars verified offline) honestly failed locked gate <code>Z2</code> on the new-GC dwarf-MS minus new-LMC blue-MS contrast (&minus;6.10&plusmn;2.29&nbsp;&mu;as, &minus;2.66&sigma;; post-hoc P8+P9 IVW &minus;3.47&plusmn;1.11&nbsp;&mu;as, nominal 3.13&sigma;). Honoring zero overrides across all nine phases (<code>seq&nbsp;83–135</code>, <code>issues: []</code>), all zero-point chains (<code>ZP-v1</code>–<code>ZP-v5</code>) remain strictly <b>PROVISIONAL</b>.
</div>

<div class="twocol">
<h2>1. Introduction &amp; Nine-Phase Cryptographic Governance</h2>
<p><i>Gaia</i> Data Release&nbsp;4 (DR4) unlocks time-resolved along-scan (AL) epoch astrometry and expanded non-single-star (NSS) catalogs (Halbwachs et&nbsp;al. 2023), enabling sub-RUWE companion searches, external parallax zero-point diagnostics beyond Lindegren et&nbsp;al. (2021), direct tomography of AGB convective photocenters (Chiavassa et&nbsp;al. 2018), and wide-binary gravity tests (Chae 2023; Banik et&nbsp;al. 2024). Across nine sequential phases, three binding governance rules were enforced without exception:</p>
<ol>
  <li><b>Pre-Execution Git Locking:</b> Every confirmatory script was SHA-256 hashed and committed to <code>git</code> prior to blind data execution, enforcing a 0-byte post-lock diff on all frozen assets.</li>
  <li><b>Disjointness &amp; Bit-Exact Offline Replay:</b> Each holdout blacklisted all prior <code>source_id</code>s and archived raw Parquets under git (achieving 21/21 strict-LF working-tree == Git-blob SHA-256 parity in Phase&nbsp;9 at commit <code>6b3a408</code>).</li>
  <li><b>Strictly Blind Dual Auditing &amp; Zero Overrides:</b> Claude Opus (read-only file inspection) and OpenAI Codex (<code>gpt-6.1-sol</code>, read-only sandbox + shell replay) audited every phase blindly. Zero governance rules were ever overridden across <code>seq&nbsp;83–135</code>, and 13 invalidated methods sit permanently in the DDRA firewall (<code>DEAD-34</code>–<code>DEAD-46</code>).</li>
</ol>

<h2>2. Program 2: Eccentric Epoch Trigger (v1–v4)</h2>
<h3>2.1 Unified ASA Schema &amp; Iterative Lineage</h3>
<p>Raw AL centroids are collapsed per transit without catalog <code>astrometric_excess_noise</code> (AEN) in the frozen engine <code>p3_epoch_engine.py</code> (SHA-256 <code>42f12af7...e7e2</code>). Formal errors are inflated by <i>k</i><sub>sys</sub>&nbsp;=&nbsp;1.33, verified via odd–even, time-bisected, and scan-direction split-half parallax dispersions, and scored by &Delta;BIC<sub>ecc</sub> across <i>P</i>&nbsp;&isin;&nbsp;[10,&nbsp;400]&nbsp;d and <i>e</i>&nbsp;&isin;&nbsp;{{0,&nbsp;0.25,&nbsp;0.50,&nbsp;0.70}}.</p>
<p>A pivotal DR4 schema discovery showed that <code>gaiadr4.gaia_source</code> leaves <code>ipd_gof_harmonic_amplitude</code> and <code>ruwe</code> <code>NULL</code> whenever <code>astrometry_origin != 'all_source_astrometry'</code> (all NSS orbits), whereas <code>gaiadr4.all_source_astrometry</code> provides non-NULL values for 100% of sources. Pre-registered Phase-6 V6 follow-up of all 17 blind <code>v3</code> triggers across 1,379 stars (holdouts 5–7, Fig.&nbsp;2) revealed <b>11/17 (64.7%) LPV/Mira/AGB stars</b> (including V*&nbsp;DL&nbsp;Del, V*&nbsp;V&nbsp;Oct, IRC&nbsp;+30441), <b>3/17 (17.6%)</b> non-LPV spectroscopic binaries (led by SIMBAD <code>SB*</code> BD&minus;13&nbsp;103 at RUWE<sub>ASA</sub>&nbsp;=&nbsp;1.154, <code>rv_gof</code>&nbsp;=&nbsp;27.14, blind <i>P</i>&nbsp;=&nbsp;134.3&nbsp;d, &Delta;BIC&nbsp;=&nbsp;88.8), 1/17 180&nbsp;d alias, and only 2/1,379 (0.15%) unexplained.</p>

<h3>2.2 Standalone v4 Eighth Holdout &amp; QUALIFIED Promotion</h3>
<p>Locked independently in <code>PHASE7_V4_STANDALONE_LOCK.json</code> (commit <code>2058e87</code>), <code>v4</code> enforces a uniform catalogue <code>LPV</code> veto (75 LPVs removed, 0 IPD-clean NSS lost) and balanced 150&nbsp;Mid&nbsp;+&nbsp;150&nbsp;Clean null hosts across 36 new shards (<code>pool[14:17]</code>, 0 overlap with 2,901 prior stars):</p>
<div class="eq">G &isin; [8.5, 16.0], &nbsp; IPD<sub>HA</sub> &lt; 0.15, &nbsp; IPD<sub>MP</sub> &le; 2, &nbsp; class &ne; LPV, &nbsp; RUWE<sub>ASA</sub> &lt; 1.20 (blind), &nbsp; &Delta;BIC<sub>ecc</sub> &gt; 16.0</div>
<p>All five clauses passed (Fig.&nbsp;1, Table&nbsp;1) and reproduced byte-identically offline in Codex's audit (1,228&times;30 trials, 543&times;10 calibrations, 18/18 SHA-256 hashes, git commit <code>0e7f82d</code>). The LPV veto eliminated the [11.0,12.5) spike (1/130, <i>u</i><sub>95</sub>&nbsp;=&nbsp;4.23%), balanced nulls gave 2/300&nbsp;=&nbsp;0.67% (<i>q</i><sub>99</sub>&nbsp;=&nbsp;+14.46&nbsp;&lt;&nbsp;16.0), injection power hit 167/169&nbsp;=&nbsp;98.8% (<i>P</i><sub>ex</sub>&nbsp;=&nbsp;94.0%), and known NSS recovery reached 51/51&nbsp;=&nbsp;100% (50/51&nbsp;=&nbsp;98.0% exact &lt;5% period).</p>
<div class="caveat"><b>Mandatory Claim Boundary (Unanimous QUALIFIED, DDRA <code>seq&nbsp;123</code>):</b> <code>v4</code> is promoted to <code>V4_INDEPENDENT_REPLICATED</code> <i>solely as a calibrated blind eccentric-epoch trigger</i> within its locked envelope. In the 8th holdout only 1/7 triggers has positive RV support (HD&nbsp;137556B, <code>rv_gof</code>=6.80; <code>1214265599078756224</code> has <code>NaN</code> <code>rv_gof</code> and an ordinary 5.75&nbsp;km/s faint-star error), 1/7 is a 91.3&nbsp;d alias, and 3/4 unexplained triggers have optical neighbours within 2.3&Prime;–2.6&Prime;. V5 validation is dominated by RUWE&ge;1.2 NSS orbits (<i>N</i>=1 sub-RUWE in the 8th holdout; 17/17 across holdouts 5–8), catalogue LPV exclusion does not guarantee zero uncatalogued LPVs, and the 8-holdout adaptive lineage is disclosed.</div>
</div>

<div class="wide">
<table>
  <thead>
    <tr><th>Run (Commit)</th><th>Envelope</th><th>Thr</th><th><i>N</i><sub>blind</sub></th><th>V1 &sigma;<sub>z</sub></th><th>V2 Blind All-P (<i>u</i><sub>95</sub>)</th><th>V3 Nulls (<i>q</i><sub>99</sub>)</th><th>V4 Inj Power</th><th>V5 NSS (<i>P</i><sub>ex</sub>)</th><th>DDRA Status</th></tr>
  </thead>
  <tbody>
    <tr><td>v1 (<code>8a0d1aa</code>)</td><td>G 5–16, no IPD</td><td>10</td><td>295</td><td>PASS</td><td>9/295 = 3.05% (5.70%)</td><td>5/300 (10.4)</td><td>—</td><td>—</td><td>FAIL (V2)</td></tr>
    <tr><td>v2 (<code>3fbdf2e</code>)</td><td>G 5–16, <code>gs</code> IPD</td><td>10</td><td>302</td><td>PASS</td><td>2/302 = 0.66% (2.38%)</td><td>—</td><td>—</td><td>0/22 in-env</td><td>PROVISIONAL</td></tr>
    <tr><td>v2.1 (<code>97b8589</code>)</td><td>G 5–16, ASA IPD</td><td>10</td><td>372</td><td>PASS</td><td>10/372 = 2.69% (4.88%)</td><td>8/300 (12.5)</td><td>280/282 (99.3%)</td><td>54/54 (92.6%)</td><td>FAIL (V2,V3)</td></tr>
    <tr><td>v3 5th (<code>5a4696d</code>)</td><td>G 8.5–16, ASA</td><td>16</td><td>418</td><td>PASS</td><td>1/418 = 0.24% (1.34%)</td><td>4/300 (16.1)</td><td>163/167 (97.6%)</td><td>41/41 (95.1%)</td><td>PASS 5/5</td></tr>
    <tr><td>v3 6th (<code>97664b1</code>)</td><td>G 8.5–16, ASA</td><td>16</td><td>403</td><td>PASS</td><td>8/403 = 1.99% (sub FAIL)</td><td>2/300 (14.1)</td><td>174/180 (96.7%)</td><td>51/51 (96.1%)</td><td>FAIL (V2 sub)</td></tr>
    <tr><td>v3 7th (<code>6d0e670</code>)</td><td>G 8.5–16, ASA</td><td>16</td><td>558</td><td>PASS</td><td>8/558 = 1.43% (2.80%)</td><td>6/300 (18.2)</td><td>174/178 (97.8%)</td><td>69/69 (87.0%)</td><td>PROVISIONAL*</td></tr>
    <tr class="hl"><td>v4 8th (<code>2058e87</code>)</td><td>+ LPV Veto, Bal.</td><td>16</td><td>543</td><td>PASS</td><td>7/543 = 1.29% (2.64%)</td><td>2/300 (14.5)</td><td>167/169 (98.8%)</td><td>51/51 (98.0%)</td><td>QUALIFIED (V4)</td></tr>
  </tbody>
</table>
<div class="cap"><b>Table 1.</b> Complete eight-holdout pre-registered lineage of the AEN-free eccentric epoch trigger (<code>v1</code>–<code>v4</code>). Standalone <code>v4</code> 8th achieved unanimous <b>QUALIFIED (<code>V4_INDEPENDENT_REPLICATED</code>)</b> promotion at DDRA <code>seq&nbsp;123</code>.</div>
</div>

<div class="figbox">
  <img src="{img_p7_1}" alt="Phase-7 v4 8th holdout">
  <div class="cap"><b>Figure 1.</b> Phase-7 standalone <code>gaia_dr4_aenfree_eccentric_epoch_search_v4</code> eighth disjoint holdout (<i>N</i>&nbsp;=&nbsp;543 non-LPV blind stars, 12/12 pixels, 0-byte post-lock diff, all five clauses passed and byte-identically replayed offline).</div>
</div>

<div class="figbox">
  <img src="{img_p6_1}" alt="Phase-6 v3 7th holdout and V6 follow-up">
  <div class="cap"><b>Figure 2.</b> Phase-6 seventh holdout of <code>v3</code> (<i>N</i>&nbsp;=&nbsp;558) and pre-registered V6 external follow-up of all 17 blind triggers across 1,379 stars (holdouts 5–7), exposing 11/17 (64.7%) LPV/Mira/AGB photocenter wobbles and motivating <code>v4</code>'s catalogue LPV veto.</div>
</div>

<div class="twocol" style="break-before: page;">
<h2>3. Program 1: Bright-Star ZP Diagnostics (ZP-v1–v5)</h2>
<h3>3.1 Blue WBs, DR4 Code 95 &amp; Phase-7/8 Population Audits</h3>
<p>Phase&nbsp;4 exposed a 30.7&nbsp;&mu;as discrepancy between red M-dwarf linear extrapolation (Chain&nbsp;A: +41.12&plusmn;12.14&nbsp;&mu;as) and direct bridge mean (Chain&nbsp;B: +10.44&plusmn;8.80&nbsp;&mu;as) anchored to 1,396 Milliquas quasars (Flesch 2023). Phase&nbsp;6 measured all-sky El-Badry+2021 blue wide binaries (<i>N</i>&nbsp;=&nbsp;1,243 in BP&minus;RP<sub>2</sub>&nbsp;&isin;&nbsp;[0.15,1.15], &Delta;&varpi;&nbsp;=&nbsp;&minus;4.77&plusmn;3.17&nbsp;&mu;as, &chi;<sup>2</sup>/dof&nbsp;=&nbsp;1.00; 92.6% WDs), disfavoring Chain&nbsp;A (&minus;2.31&sigma;) and agreeing with Stassun&nbsp;&amp;&nbsp;Torres (2016) clean detached EBs (3.5-MAD <i>N</i>=45: +3.58&plusmn;9.61&nbsp;&mu;as; unclipped <i>N</i>=54: +5.95&plusmn;11.76&nbsp;&mu;as).</p>
<p>Phase&nbsp;7 (<code>ZP-v3</code>, <code>seq&nbsp;125</code>) established universal DR4 <code>astrometric_params</code>=95 (2,378/2,378 WBs, 24,440/24,440 LMC stars), but stayed <code>PROVISIONAL</code> after both auditors showed 82.7% of LMC [0.15,1.15] weight came from [0.9,1.15] red-clump/RGB stars. Phase&nbsp;8 (<code>ZP-v4</code>, <code>seq&nbsp;131</code>, Fig.&nbsp;3, 802/802 scalar replay verified) added 7 multi-hemisphere GCs (<i>N</i><sub>faint</sub>=46,304, &minus;1.25&plusmn;0.90&nbsp;&mu;as, N&minus;S +0.09&sigma;), 6 matched-aperture LMC fields (+1.42&plusmn;0.89&nbsp;&mu;as), and 4 SMC fields (+0.32&plusmn;1.91&nbsp;&mu;as), showing that the strong &delta;&nu;<sub>eff</sub> slopes (+7.95&sigma;, +7.07&sigma;, +3.12&sigma;) align with approximate formal 6-parameter <code>parallax_pseudocolour_corr</code> covariance (+0.25&sigma;, &minus;1.05&sigma;, +0.12&sigma; residual; Blue WBs +2.50&sigma;). Unanimous blind audit kept <code>ZP-v4</code> <b>PROVISIONAL</b>: Codex proved 78.4% (6,744/8,601) of SMC [0.15,0.90] stars sit in the blue-shifted metal-poor SMC red clump (med BP&minus;RP=0.854, <i>M</i><sub>G</sub>=+0.16), and Claude Opus flagged reused LMC centres and a 7.4–9.7&nbsp;&mu;as gap between Northern-skewed Milliquas QSOs (<i>N</i>=3 at &delta;&lt;&minus;45&deg;) + bridges versus LMC/SMC geometric EBs.</p>

<h3>3.2 Phase-9 Blind ZP-v5: 12-Pixel DR4 QSOs &amp; Honest Z2 Failure</h3>
<p>Phase&nbsp;9 (<code>scripts/60</code>, lock <code>5f5151b</code>, commit <code>6b3a408</code>, 0-byte lock diff, 21/21 Git-blob SHA-256 &amp; 810/810 scalars verified offline by Codex, Fig.&nbsp;4) executed a strictly disjoint blind replication (<b>0 overlap</b> with 127,495 prior P7+P8 stars) on 8 brand-new GCs (Harris 2010 extinction-aware <i>M</i><sub>G,0</sub>&gt;+3.8 dwarf MS, <i>N</i>=15,491), 6 new rotated LMC fields (<i>r</i><sub>ring</sub>=4.8&deg;, dereddened [0.05,0.55], <i>N</i>=13,693), 4 new rotated 2-stratum SMC fields (separating pure blue upper MS <i>N</i>=913 from evolved metal-poor RC/RGB <i>N</i>=45,007), and 56,284 12-pixel <i>Gaia</i> DR4 <code>qso_candidates</code>:</p>
<ul>
  <li><b>12-Pixel Selected DR4-QSO Residual:</b> Clipped per-pixel <i>N</i>=1,936–8,174 (sum 56,361; pooled 56,284) yields <b>+1.03&plusmn;0.57&nbsp;&mu;as</b> IVW (+1.14&plusmn;0.68&nbsp;&mu;as EQ, &chi;<sup>2</sup>/dof=0.99, <i>G</i>-slope &minus;0.27&plusmn;0.68&nbsp;&mu;as/mag), ~2.4&sigma; above Northern Milliquas (&minus;6.59&plusmn;3.10&nbsp;&mu;as; 98 shared IDs).</li>
  <li><b>Local Magellanic Closure (Z3, Z4 PASS):</b> Local 12&deg; DR4 QSOs (+0.52&plusmn;1.80 LMC; +2.28&plusmn;1.62 SMC) close against blind Mid RGB minus Pietrzy&#324;ski+2019 / Graczyk+2020 EBs without adding the 5.85&nbsp;&mu;as empirical allowance: LMC gap +0.31&plusmn;2.21&nbsp;&mu;as (+0.14&sigma;, cov-corr 0.140&sigma;) and SMC gap +3.69&plusmn;3.98&nbsp;&mu;as (+0.93&sigma;, 0.939&sigma;). Aggregate Mid tight-PM shifts are &minus;0.02, &minus;0.13, +0.12&nbsp;&mu;as (M71 alone +1.96&nbsp;&mu;as; faint tier not ablated).</li>
  <li><b>Honest Z2 Falsification (PROVISIONAL, <code>seq&nbsp;135</code>):</b> Brand-new 8-GC dwarf MS (&minus;3.19&plusmn;2.00&nbsp;&mu;as, &chi;<sup>2</sup>/dof=2.38) minus new-LMC blue MS (+2.91&plusmn;1.12&nbsp;&mu;as, &chi;<sup>2</sup>/dof=0.63) gives <b>&minus;6.10&plusmn;2.29&nbsp;&mu;as (&minus;2.66&sigma;)</b>, failing locked |<i>z</i>|&lt;2.5 (<code>ALL_5_GATES_PASS</code>=<code>False</code>; joint &chi;<sup>2</sup>/dof=3.66). Fixed IVW combination with Phase&nbsp;8 (&minus;2.67&plusmn;1.26) gives <b>&minus;3.47&plusmn;1.11&nbsp;&mu;as (nominal 3.13&sigma;)</b>—an unexplained inter-bridge tension, not an isolated chromatic bias.</li>
</ul>
<div class="caveat"><b>Mandatory ZP-v5 Caveats (Unanimous <code>PROVISIONAL</code>, DDRA <code>seq&nbsp;135</code>):</b> <code>ZP-v5</code> failed gate Z2 (&minus;2.66&sigma;) and is strictly <code>PROVISIONAL</code>; no ZP-v5 chain value is a qualified zero-point. The primary chain (+0.61&plusmn;6.24&nbsp;&mu;as) combines Z2-rejected bridges (&chi;<sup>2</sup>/dof=3.66); the four variants span +0.61 to +14.16&nbsp;&mu;as (chain-choice systematic exceeds measurement error). DR4 QSOs lack spectroscopic purity validation (residual stars bias positive) and the 2.4&sigma; offset vs.&nbsp;Milliquas is unattributed. Local closure shares Mid stars (&approx;Faint&minus;QSO&minus;EB), uses overlapping 12&deg; patches, omits LMC inclination, SMC depth, and Graczyk+2020's &plusmn;0.81&nbsp;kpc systematic EB error (&plusmn;0.24&nbsp;&mu;as total). Tight-PM tests Mid only. The 5.85&nbsp;&mu;as term is an inherited empirical 10-pixel allowance (not a universal ESA floor). All SH0ES <i>H</i><sub>0</sub> values are fixed-ZP sensitivity figures only, and the adaptive v1&rarr;v5 history is disclosed.</div>
</div>

<div class="wide">
<table>
  <thead>
    <tr><th>ZP-v5 Chain Variant (All PROVISIONAL)</th><th><i>G</i><sub>eff</sub></th><th><i>z</i><sub>QSO</sub> (&mu;as)</th><th>Bridge &Delta;&varpi;</th><th>zp<sub>off</sub> (meas / tot w/ 5.85)</th><th>vs EB 3.5-MAD</th><th>vs EB Uncl.</th><th>vs VLBI <i>e</i>&lt;0.1</th><th>SH0ES <i>H</i><sub>0</sub> sens.*</th></tr>
  </thead>
  <tbody>
    <tr class="warn"><td>12-Pix DR4-QSO + Blind Pure-MS (Z2-rejected)</td><td>18.78</td><td>+0.92&plusmn;0.61</td><td>+1.31&plusmn;1.79</td><td>+0.61 &plusmn; 2.16 / &plusmn;6.24</td><td>&minus;0.26&sigma;</td><td>&minus;0.40&sigma;</td><td>&minus;1.73&sigma;</td><td>74.07 &plusmn; 1.37</td></tr>
    <tr><td>12-Pix DR4-QSO + Clean Blue-WB</td><td>18.11</td><td>+1.10&plusmn;0.63</td><td>&minus;4.74&plusmn;3.17</td><td>+6.47 &plusmn; 3.40 / &plusmn;6.76</td><td>+0.25&sigma;</td><td>+0.04&sigma;</td><td>&minus;1.43&sigma;</td><td>74.97 &plusmn; 1.45</td></tr>
    <tr><td>Milliquas-QSO + Blind Pure-MS</td><td>18.78</td><td>&minus;6.16&plusmn;3.97</td><td>+1.31&plusmn;1.79</td><td>+7.68 &plusmn; 4.48 / &plusmn;7.37</td><td>+0.34&sigma;</td><td>+0.12&sigma;</td><td>&minus;1.36&sigma;</td><td>75.15 &plusmn; 1.52</td></tr>
    <tr><td>Milliquas-QSO + Clean Blue-WB</td><td>18.11</td><td>&minus;6.59&plusmn;3.10</td><td>&minus;4.74&plusmn;3.17</td><td>+14.16 &plusmn; 4.56 / &plusmn;7.42</td><td>+0.87&sigma;</td><td>+0.59&sigma;</td><td>&minus;1.05&sigma;</td><td>76.16 &plusmn; 1.56</td></tr>
  </tbody>
</table>
<div class="cap"><b>Table 2.</b> Self-contained Phase-9 <code>ZP-v5</code> chain variants (half-open <code>bright_wb_2d</code>=&minus;2.83&plusmn;1.05&nbsp;&mu;as). *Fixed-ZP SH0ES <i>H</i><sub>0</sub> sensitivity figures only (never standalone <i>H</i><sub>0</sub> measurements). Variants span +0.61 to +14.16&nbsp;&mu;as; all remain strictly <code>PROVISIONAL</code>.</div>
</div>

<div class="figbox">
  <img src="{img_p8_1}" alt="Phase-8 ZP-v4 multi-hemisphere and 6p covariance">
  <div class="cap"><b>Figure 3.</b> Phase-8 <code>ZP-v4</code> (<code>PROVISIONAL</code>, DDRA <code>seq&nbsp;131</code>): 7-GC, 6-LMC, and 4-SMC differential bridges and approximate formal 6-parameter <code>parallax_pseudocolour_corr</code> covariance diagnostic across 76,029 non-WD stars (+0.25&sigma;, &minus;1.05&sigma;, +0.12&sigma; residuals vs.&nbsp;+2.50&sigma; on All-Sky Blue WBs).</div>
</div>

<div class="figbox">
  <img src="{img_p9_1}" alt="Phase-9 ZP-v5 blind discovery">
  <div class="cap"><b>Figure 4.</b> Phase-9 blind zero-overlap <code>ZP-v5</code> (<code>PROVISIONAL</code>, DDRA <code>seq&nbsp;135</code>, 21/21 Git-blob hashes &amp; 810/810 scalars verified): (A) 12-pixel selected DR4 QSO residual (+1.03&plusmn;0.57&nbsp;&mu;as, clipped per-pixel <i>N</i>=1,936–8,174) vs.&nbsp;Northern Milliquas; (B) local Magellanic closure without the 5.85&nbsp;&mu;as empirical allowance; (C) honest <code>Z2</code> failure (&minus;6.10&plusmn;2.29&nbsp;&mu;as, &minus;2.66&sigma;; audit-verified fixed IVW P8+P9 contrast &minus;3.47&plusmn;1.11&nbsp;&mu;as, nominal 3.13&sigma;, refining the frozen pre-audit panel annotation); and (D) four <code>ZP-v5</code> chain variants vs.&nbsp;external benchmarks.</div>
</div>

<div class="twocol">
<h2>4. Programs 3 &amp; 4 and Negative-Results Firewall</h2>
<p><b>Program 3 (Raw-Epoch Mira Convection):</b> Across 18 bright Miras (median <i>G</i>=6.88, 1,582 transits) vs.&nbsp;61 unfiltered (zero RUWE cut) brightness-matched controls across 11/12 pixels, exact total 5-parameter M0 RMS yields 0.683&nbsp;mas vs.&nbsp;0.0532&nbsp;mas for 1-to-1 &langle;<i>G</i>&rangle;-matched controls: a <b>12.83&times; excess</b> (Wilcoxon <i>p</i>=7.90&times;10<sup>&minus;4</sup>, MW <i>p</i>=7.31&times;10<sup>&minus;10</sup>; <i>C</i><sub>sky</sub> null <i>p</i>=0.222; gate test constrains <i>G</i>~7.5 only).</p>
<p><b>Program 4 (Wide Binaries):</b> Exact symmetric, uncapped 30&nbsp;kAU/<i>d</i><sub>pc</sub> dual-centered <i>G</i>&lt;21 isolation on full-sky <i>d</i>&lt;150&nbsp;pc El-Badry+2021 pairs (183 wide vs.&nbsp;183 control) gives velocity-excess ratio <b>1.195&plusmn;0.122</b> (95% CI [1.017,1.479], Fisher <i>p</i>=0.186); forward-selection physical-triple profile likelihoods (<i>N</i>=1,532) give &Delta;ln&nbsp;<i>L</i>=+0.39 (<i>p</i><sub>Newton</sub>=0.060, <i>p</i><sub>QUMOND</sub>=0.179) &rarr; <b>INCONCLUSIVE</b>.</p>
<p><b>Negative Results (<code>DEAD-34</code>–<code>DEAD-46</code>):</b> Permanently logged dead-ends include AEN-inflated epoch search, unvetted scan-law aliases (1.85&times;–2.86&times; enrichment vs.&nbsp;20.4% baseline on 2,030 spectroscopic/eclipsing binaries), unpropagated J2000 cone matching, asymmetric wide-binary isolation, <code>pair_m1</code> holdout (<code>DEAD-42</code>), <code>gaia_source</code> NULL IPD on NSS (<code>DEAD-45</code>), and gated bright <i>G</i>&lt;8.5 epoch searches at thr=10 (<code>DEAD-46</code>).</p>
</div>

<div class="twocol refs">
<h2>References</h2>
<p>Banik, I., Pittordis, C., Sutherland, W., et al. 2024, MNRAS, 527, 4573.</p>
<p>Chae, K.-H. 2023, ApJ, 952, 128.</p>
<p>Chiavassa, A., Pasquato, E., Jorissen, A., et al. 2011, A&amp;A, 528, A120.</p>
<p>Chiavassa, A., Freytag, B., &amp; Schultheis, M. 2018, A&amp;A, 617, L1.</p>
<p>El-Badry, K., Rix, H.-W., &amp; Heintz, T. M. 2021, MNRAS, 506, 2269.</p>
<p>Flesch, E. W. 2023, OJAp, 6, 49 (Milliquas v8).</p>
<p>Graczyk, D., Pietrzy&#324;ski, G., Thompson, I. B., et al. 2020, ApJ, 904, 13.</p>
<p>Groenewegen, M. A. T. 2021, A&amp;A, 654, A20.</p>
<p>Halbwachs, J.-L., Pourbaix, D., Arenou, F., et al. 2023, A&amp;A, 674, A9.</p>
<p>Harris, W. E. 2010, arXiv:1012.3224 (2010 Edition).</p>
<p>Holl, B., Fabricius, C., Portell, J., et al. 2023, A&amp;A, 674, A25.</p>
<p>Lindegren, L., Bastian, U., Biermann, M., et al. 2021, A&amp;A, 649, A4.</p>
<p>Pietrzy&#324;ski, G., Graczyk, D., Gallenne, A., et al. 2019, Nature, 567, 200.</p>
<p>Riess, A. G., Casertano, S., Yuan, W., et al. 2021, ApJL, 908, L6.</p>
<p>Riess, A. G., Yuan, W., Macri, L. M., et al. 2022, ApJL, 934, L7.</p>
<p>Stassun, K. G., &amp; Torres, G. 2016, ApJL, 831, L6.</p>
</div>
</body>
</html>
"""

html_path = os.path.join(MAN, "gaia_dr4_frontiers_20261207_print.html")
pdf_path = os.path.join(MAN, "gaia_dr4_frontiers_20261207.pdf")
open(html_path, "w", encoding="utf-8").write(html)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
browser = chrome if os.path.exists(chrome) else edge
url = "file:///" + html_path.replace("\\", "/")
cmd = [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", url]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
if r.returncode != 0 or not os.path.exists(pdf_path):
    raise RuntimeError(f"PDF build failed: rc={r.returncode}, stderr={r.stderr}")
shutil.copy2(pdf_path, os.path.join(ART, "gaia_dr4_frontiers_20261207.pdf"))
print(f"Built refreshed 9-phase publication PDF -> {pdf_path} ({os.path.getsize(pdf_path)/1024:.1f} KB) & copied to artifact dir!")
