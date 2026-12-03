na = [r"\N"]
races    = pd.read_csv(RAW_DIR / "races.csv",      na_values=na, low_memory=False)
results  = pd.read_csv(RAW_DIR / "results.csv",    na_values=na, low_memory=False)
qual     = pd.read_csv(RAW_DIR / "qualifying.csv", na_values=na, low_memory=False)
drivers  = pd.read_csv(RAW_DIR / "drivers.csv",    na_values=na, low_memory=False)
consts   = pd.read_csv(RAW_DIR / "constructors.csv", na_values=na, low_memory=False)
circuits = pd.read_csv(RAW_DIR / "circuits.csv",   na_values=na, low_memory=False)
status   = pd.read_csv(RAW_DIR / "status.csv",     na_values=na, low_memory=False)

# --- races: keep only 2010-2024, parse dates --------------------------------
races["race_date"] = pd.to_datetime(races["date"], errors="coerce")
races14 = races[(races.year >= 2010) & (races.year <= 2024)].copy()

race_cols = ["raceId", "year", "round", "circuitId", "name", "race_date"]
base = (results
        .merge(races14[race_cols], on="raceId", how="inner")
        .merge(drivers[["driverId", "driverRef", "forename", "surname", "nationality"]],
               on="driverId", how="left")
        .merge(consts[["constructorId", "name"]].rename(columns={"name": "constructor"}),
               on="constructorId", how="left")
        .merge(circuits[["circuitId", "circuitRef", "name", "country", "lat", "lng", "alt"]]
               .rename(columns={"name": "circuit", "alt": "circuit_alt"}),
               on="circuitId", how="left")
        .merge(status[["statusId", "status"]], on="statusId", how="left"))

# --- target ------------------------------------------------------------------
base["finish_pos"] = pd.to_numeric(base["position"], errors="coerce")  # NaN = unclassified
base["podium"] = (base["positionOrder"] <= 3).astype(int)             # official top-3
base["win"]    = (base["finish_pos"] == 1).astype(int)
base["dnf"]    = base["finish_pos"].isna().astype(int)               # unclassified / retired
base["points"] = base["points"].fillna(0.0)

# --- qualifying (pre-race information) --------------------------------------
def qtime_to_seconds(s):
    """'m:ss.mmm' -> seconds (float); NaN stays NaN."""
    if pd.isna(s):
        return np.nan
    m, sec = str(s).split(":")
    return int(m) * 60 + float(sec)

q = qual.merge(races14[["raceId", "year"]], on="raceId", how="inner")
q = q[q.year.between(2010, 2024)][["raceId", "driverId", "position",
                                 "q1", "q2", "q3"]].copy()
q = q.rename(columns={"position": "quali_pos"})
for c in ["q1", "q2", "q3"]:
    q[c + "_s"] = q[c].map(qtime_to_seconds)
q = q[["raceId", "driverId", "quali_pos", "q1_s", "q2_s", "q3_s"]]

base = base.merge(q, on=["raceId", "driverId"], how="left")

# gap to pole (per race) and grid-vs-qualifying difference (penalties etc.)
base["quali_gap_pole"] = base["q3_s"] - base.groupby("raceId")["q3_s"].transform("min")
base["grid_quali_diff"] = base["grid"] - base["quali_pos"]
base["quali_reached_q3"] = base["q3_s"].notna().astype(int)

# chronological order is required for all expanding statistics
base = base.sort_values(["race_date", "raceId", "driverId"]).reset_index(drop=True)

print("Base dataset:", base.shape)
print("Races:", base.raceId.nunique(), "| drivers:", base.driverId.nunique(),
      "| constructors:", base.constructorId.nunique(), "| circuits:", base.circuitId.nunique())
print("Seasons:", sorted(base.year.unique()))
print("Podium rate: {:.1%}".format(base.podium.mean()))
base.head()
