import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

# Check exact 5p vs Orbital astrometric parameters on Gaia-ASOI-02222 + 2 zero-flux-ratio dark gems + AllWISE/2MASS SEDs!
sids = [1711005951573009792, 2820326936759269760, 3529448096281322368]
o = dl.tap_in_chunks("gaiadr4.nss_two_body_orbit", ["source_id", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "semi_major_axis", "period", "eccentricity", "inclination", "significance", "gof"], sids)
a = dl.tap_in_chunks("gaiadr4.all_source_astrometry", ["source_id", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe", "astrometric_excess_noise"], sids)
m = o.merge(a, on="source_id", suffixes=("_orb", "_5p"))
m["dpmra"] = m["pmra_orb"] - m["pmra_5p"]
m["dpmdec"] = m["pmdec_orb"] - m["pmdec_5p"]
m["dplx_uas"] = (m["parallax_orb"] - m["parallax_5p"]) * 1000.0
print("=== 5p vs ORBITAL ASTROMETRIC SHIFT ON 3 CROWN JEWELS ===")
print(m[["source_id", "dplx_uas", "dpmra", "dpmdec", "ruwe", "astrometric_excess_noise", "semi_major_axis", "period", "eccentricity", "significance", "gof"]].to_string())
# Also check exact Gaia DR4 nss_masses for Gaia-ASOI-02222 and the 2 dark gems
mm = dl.tap_in_chunks("gaiadr4.nss_masses", ["source_id", "combination_method", "m1", "m2", "m2_lower", "m2_upper", "fluxratio", "fluxratio_upper", "exoplanet_candidate_hrd_proba", "flag"], sids)
print("\n=== NssMasses ===")
print(mm.to_string())
