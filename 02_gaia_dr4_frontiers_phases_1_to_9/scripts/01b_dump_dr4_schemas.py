import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import dr4_lib as dl

tables = [
    "gaiadr4.gaia_source",
    "gaiadr4.all_source_astrometry",
    "gaiadr4.all_source_rvs",
    "gaiadr4.all_source_photometry",
    "gaiadr4.nss_acceleration_astro",
    "gaiadr4.nss_masses",
    "gaiadr4.nss_two_body_orbit",
    "gaiadr4.nss_resolved_pair",
    "gaiadr4.nss_vim_fl",
    "gaiadr4.nss_multiplicity",
    "gaiadr4.nss_multiple_orbits",
    "gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0",
    "gaiadr4.bh_two_body_orbit",
    "gaiadr4.gaia_exoplanet_candidates",
    "gaiadr4.vari_compact_companion",
    "gaiadr4.vari_cepheid",
    "gaiadr4.vari_long_period_variable",
    "gaiadr4.vari_rotation_modulation",
    "gaiadr4.vari_flaring_star",
    "gaiadr4.gaia_gap",
    "gaiadr4.bright_source_astrometry",
    "gaiadr4.ap_xp",
    "gaiadr4.ap_rvs",
]
t_list = ",".join(f"'{t}'" for t in tables)
df = dl.tap_df(f"SELECT table_name, column_name, datatype, description FROM tap_schema.columns WHERE table_name IN ({t_list}) ORDER BY table_name, column_name", timeout=60)
schemas = {}
for t, grp in df.groupby("table_name"):
    schemas[t] = [{"name": r["column_name"], "type": r["datatype"], "desc": str(r["description"])[:120]} for _, r in grp.iterrows()]
    print(f"\n=== {t} ({len(grp)} cols) ===")
    print(", ".join(grp["column_name"].tolist()))

with open(os.path.join(dl.DATA_DIR, "dr4_schemas.json"), "w", encoding="utf-8") as fp:
    json.dump(schemas, fp, indent=2)
print("\nSaved data/dr4_schemas.json!")
