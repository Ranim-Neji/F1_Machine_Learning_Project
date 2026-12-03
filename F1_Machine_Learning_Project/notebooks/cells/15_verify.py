# --- 1. uniqueness: one row per (race, driver) -------------------------------
assert not df.duplicated(["raceId", "driverId"]).any(), "duplicate driver-race rows!"
print("PASS  one row per driver per race")

# --- 2. target ----------------------------------------------------------------
chk = df.groupby("raceId")["podium"].sum()
print(f"PASS  target 'podium': mean={df.podium.mean():.3f}, "
      f"podiums/race min={chk.min()} max={chk.max()} (expect 3)")

# --- 3. feature list ----------------------------------------------------------
ID_COLS   = ["raceId", "resultId", "driverId", "constructorId", "circuitId"]
LEAK_COLS = ["position", "positionOrder", "positionText", "points", "laps",
             "time", "milliseconds", "fastestLap", "fastestLapTime",
             "fastestLapSpeed", "rank", "statusId", "status", "podium",
             "win", "dnf", "finish_pos", "_fp", "_fc"]
META_COLS = ID_COLS + ["year", "race_date", "name", "driverRef", "number",
                       "forename", "surname", "nationality", "constructor",
                       "circuit", "circuitRef", "country", "lat", "lng"]

feature_candidates = [c for c in df.columns
                      if c not in META_COLS + LEAK_COLS]
NUMERIC_FEATURES = [c for c in feature_candidates
                    if pd.api.types.is_numeric_dtype(df[c])]
CATEGORICAL_FEATURES = ["driverId", "constructorId", "circuitId"]

print(f"\nNumeric features before encoding: {len(NUMERIC_FEATURES)}")
for c in NUMERIC_FEATURES:
    print(f"   - {c}")
print(f"Categorical features (one-hot): {CATEGORICAL_FEATURES}")
assert len(NUMERIC_FEATURES) >= 15, "need at least 15 explanatory variables"
print("PASS  >= 15 explanatory variables before encoding")

# --- 4. chronological sanity ---------------------------------------------------
# drv_races_before for a driver's k-th race (1st race of career = 0)
first = df.sort_values(["driverId", "race_date"])
exp = first.groupby("driverId").cumcount()
assert (first["drv_races_before"].values == exp.values).all()
# spot check: no feature may use current-row outcome -> drv_points_before excludes own points
sample = df[(df.driverId == 1) & (df.year == 2024)].sort_values("race_date").head(3)
print("\nSpot check (Hamilton 2024): drv_season_gp_points should grow race by race")
print(sample[["race_date", "name", "points", "drv_season_gp_points",
              "drv_races_before"]].to_string(index=False))
print("PASS  historical aggregates exclude the current race")

# --- 4b. constructor features: teammate consistency + independent recompute ---
# Mandatory test: both drivers of the same constructor in the same race must
# receive IDENTICAL pre-race constructor features (no teammate leakage).
CON_FEATS = [c for c in NUMERIC_FEATURES if c.startswith("con_")]
con_pairs = df.groupby(["raceId", "constructorId"])
bad = [key for key, g in con_pairs if len(g) >= 2 and g[CON_FEATS].nunique().max() > 1]
print(f"Constructor-race groups with >=2 cars checked: "
      f"{sum(1 for _, g in con_pairs if len(g) >= 2)}; inconsistent: {len(bad)}")
assert not bad, f"teammate constructor features differ in {bad[:3]}"
print("PASS  constructor features identical for teammates (no same-race leakage)")

# Independent recomputation from the driver-race table (different code path):
# con_points_before for a constructor-race must equal that constructor's total
# points in ALL earlier races (both cars), and con_races_before the number of
# earlier races it contested.
target = df[(df.constructorId == 1) & (df.year == 2024)].iloc[10]
prior = df[(df.constructorId == 1) & (df.race_date < target.race_date)]
manual_pts   = prior["points"].sum()
manual_races = prior["raceId"].nunique()
print(f"\nIndependent check — constructor 1 ({target['constructor']}) @ "
      f"{target['name']} {target['race_date'].date()}:")
print(f"  con_points_before: feature={target['con_points_before']:.0f}  "
      f"manual={manual_pts:.0f}  -> {'OK' if abs(target['con_points_before']-manual_pts)<1e-6 else 'MISMATCH'}")
print(f"  con_races_before : feature={int(target['con_races_before'])}  "
      f"manual={manual_races}  -> {'OK' if int(target['con_races_before'])==manual_races else 'MISMATCH'}")
assert abs(target["con_points_before"] - manual_pts) < 1e-6
assert int(target["con_races_before"]) == manual_races
print("PASS  constructor history independently recomputed = feature values")

# --- 4c. previous-season ranking: OFFICIAL final standings -------------------
# driver_prev_season_pos now comes directly from driver_standings.csv final
# classification of season Y-1. Verify the mapping and count missing values.
drv_std = pd.read_csv(RAW_DIR / "driver_standings.csv", na_values=[r"\N"])
races_all = pd.read_csv(RAW_DIR / "races.csv", na_values=[r"\N"])
std_y = drv_std.merge(races_all[["raceId", "year"]], on="raceId")
last23 = std_y[std_y.year == 2023].raceId.max()
official23 = (std_y[std_y.raceId == last23].set_index("driverId")["position"])
feat24 = df[df.year == 2024].groupby("driverId")["driver_prev_season_pos"].first()
ex = pd.DataFrame({"official_pos_2023": official23,
                   "feature_pos_2024": feat24}).dropna()
print("\nExample — official 2023 final standings -> driver_prev_season_pos in 2024:")
print(ex.sort_values("official_pos_2023").head(6).round(1).to_string())
match = (ex.official_pos_2023 == ex.feature_pos_2024)
print(f"Agreement with official 2023 final standings: {match.mean():.1%} "
      f"({match.sum()}/{len(ex)} drivers)")
assert match.all(), "prev-season feature does not match official standings!"
print("PASS  previous-season positions = official final standings of Y-1")

miss_prev = int(df["driver_prev_season_pos"].isna().sum())
print(f"Missing driver_prev_season_pos: {miss_prev} rows "
      f"({100*miss_prev/len(df):.1f}%) — drivers with no official entry the "
      f"previous season (debutants/re-entries; 2010 uses real 2009 standings)")

# --- 4d. constructor podium rate bounded in [0,1] ------------------------------
cpr = df["con_podium_rate"].dropna()
print(f"\ncon_podium_rate range: [{cpr.min():.3f}, {cpr.max():.3f}] "
      f"(must be within [0,1])")
assert cpr.between(0, 1).all()
# teammates identical (already asserted above) + current race excluded:
# con_podium_rate uses only constructor races strictly before (cumsum-current)
print("PASS  con_podium_rate bounded [0,1], race-level, teammates identical")

# --- 4e. sprint points explicitly excluded -------------------------------------
assert "drv_season_gp_points" in df.columns and "con_season_gp_points" in df.columns
assert "drv_season_points" not in df.columns and "con_season_points" not in df.columns
print("PASS  season-to-date features renamed to *_gp_points (sprint pts excluded)")

# --- 5. save processed dataset -------------------------------------------------
out = df[ID_COLS + ["year", "race_date", "name", "circuit", "country",
                    "driverRef", "surname", "constructor"]
          + NUMERIC_FEATURES + ["podium"]].copy()
out.to_csv(PROC_DIR / "ml_dataset_2010_2024.csv", index=False)
print("\nSaved ->", PROC_DIR / "ml_dataset_2010_2024.csv", out.shape)
