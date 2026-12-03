df = base.copy()

# ---------- driver historical features (past races only) --------------------
gd = df.groupby("driverId", sort=False)
df["drv_races_before"]   = gd.cumcount()                                   # completed races
df["drv_points_before"]  = gd["points"].cumsum() - df["points"]            # pts before race
df["drv_podiums_before"] = gd["podium"].cumsum() - df["podium"]
df["drv_wins_before"]    = gd["win"].cumsum() - df["win"]
df["drv_dnf_before"]     = gd["dnf"].cumsum() - df["dnf"]

# mean finishing position over *classified* finishes before this race
df["_fp"] = df["finish_pos"].fillna(0.0)
df["_fc"] = df["finish_pos"].notna().astype(int)
df["drv_avg_finish"] = ((gd["_fp"].cumsum() - df["_fp"]) /
                        (gd["_fc"].cumsum() - df["_fc"])).replace([np.inf, -np.inf], np.nan)
df["drv_podium_rate"] = (df["drv_podiums_before"] / df["drv_races_before"].clip(lower=1)
                        ).where(df["drv_races_before"] > 0)
df["drv_win_rate"]    = (df["drv_wins_before"]    / df["drv_races_before"].clip(lower=1)
                        ).where(df["drv_races_before"] > 0)
df["drv_dnf_rate"]    = (df["drv_dnf_before"]     / df["drv_races_before"].clip(lower=1)
                        ).where(df["drv_races_before"] > 0)
df["drv_points_avg"]  = (df["drv_points_before"]  / df["drv_races_before"].clip(lower=1)
                        ).where(df["drv_races_before"] > 0)

# recent form: mean finish over the driver's previous 5 races (classified only)
df["drv_form5"] = (df.groupby("driverId", sort=False)["finish_pos"]
                     .transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean()))

# ---------- driver x circuit familiarity ------------------------------------
gdc = df.groupby(["driverId", "circuitId"], sort=False)
df["drv_circ_races_before"] = gdc.cumcount()
df["drv_circ_podiums"] = gdc["podium"].cumsum() - df["podium"]
df["drv_circ_wins"]    = gdc["win"].cumsum()    - df["win"]

# ---------- season-to-date driver totals (earlier races this season) --------
# NOTE: these are GRAND PRIX points only (results.csv). Sprint points
# (sprint_results.csv, Saturday before the GP) are NOT included — see docs.
gs = df.groupby(["driverId", "year"], sort=False)
df["drv_season_gp_points"] = gs["points"].cumsum() - df["points"]
df["drv_season_races"]  = gs.cumcount()

# ---------- constructor historical features ---------------------------------
# IMPORTANT: a constructor fields TWO drivers per race. Computing expanding
# statistics on driver-race rows would let a driver's "history" include the
# teammate's result from the SAME race -> leakage. We therefore first build
# ONE ROW PER CONSTRUCTOR PER RACE, compute expanding stats there (shifted by
# one constructor race), and merge back: both drivers of a team then receive
# identical pre-race constructor features.
cr = (df.groupby(["constructorId", "raceId"], sort=False)
        .agg(race_date=("race_date", "first"),
             year=("year", "first"),
             circuitId=("circuitId", "first"),
             con_race_points=("points", "sum"),        # team points this race
             con_race_podiums=("podium", "sum"),       # car podiums (0-2)
             con_race_wins=("win", "max"),             # race win (0/1)
             con_race_dnf=("dnf", "sum"),              # unclassified cars
             con_race_cars=("driverId", "size"),
             con_race_fin_sum=("finish_pos", lambda s: float(np.nansum(s))),
             con_race_fin_n=("finish_pos", lambda s: int(s.notna().sum())))
        .reset_index())
cr = cr.sort_values(["race_date", "raceId"]).reset_index(drop=True)
cr["con_race_avg_finish"] = (cr["con_race_fin_sum"]
                             / cr["con_race_fin_n"].replace(0, np.nan))
# fraction of constructor races with AT LEAST ONE car on the podium (0..1)
cr["con_race_podium_flag"] = (cr["con_race_podiums"] > 0).astype(int)

gc = cr.groupby("constructorId", sort=False)
cr["con_races_before"]   = gc.cumcount()                                    # team races done
cr["con_points_before"]  = gc["con_race_points"].cumsum() - cr["con_race_points"]
cr["con_podiums_before"] = gc["con_race_podiums"].cumsum() - cr["con_race_podiums"]
cr["con_wins_before"]    = gc["con_race_wins"].cumsum() - cr["con_race_wins"]
cr["con_dnf_before"]     = gc["con_race_dnf"].cumsum() - cr["con_race_dnf"]
cr["con_cars_before"]    = gc["con_race_cars"].cumsum() - cr["con_race_cars"]
cr["con_fin_sum_before"] = gc["con_race_fin_sum"].cumsum() - cr["con_race_fin_sum"]
cr["con_fin_n_before"]   = gc["con_race_fin_n"].cumsum() - cr["con_race_fin_n"]
cr["con_podiumflag_before"] = gc["con_race_podium_flag"].cumsum() - cr["con_race_podium_flag"]

cr["con_avg_finish"]  = (cr["con_fin_sum_before"] / cr["con_fin_n_before"]
                         ).replace([np.inf, -np.inf], np.nan)
cr["con_points_avg"]  = (cr["con_points_before"] / cr["con_races_before"].clip(lower=1)
                         ).where(cr["con_races_before"] > 0)   # pts per team race
cr["con_podium_rate"] = (cr["con_podiumflag_before"] / cr["con_races_before"].clip(lower=1)
                         ).where(cr["con_races_before"] > 0)   # share of prior team races with a podium car (0..1)
cr["con_win_rate"]    = (cr["con_wins_before"] / cr["con_races_before"].clip(lower=1)
                         ).where(cr["con_races_before"] > 0)
cr["con_dnf_rate"]    = (cr["con_dnf_before"] / cr["con_cars_before"].clip(lower=1)
                         ).where(cr["con_cars_before"] > 0)
# recent form: mean team average-finish over the previous 5 CONSTRUCTOR races
cr["con_form5"] = (cr.groupby("constructorId", sort=False)["con_race_avg_finish"]
                     .transform(lambda s: s.shift(1).rolling(5, min_periods=1).mean()))

# constructor wins at THIS circuit before the current race (race-level)
gcc = cr.groupby(["constructorId", "circuitId"], sort=False)
cr["con_circ_wins"] = gcc["con_race_wins"].cumsum() - cr["con_race_wins"]

# season-to-date TEAM points: aggregate the race first, then shift
gcs = cr.groupby(["constructorId", "year"], sort=False)
cr["con_season_gp_points"] = gcs["con_race_points"].cumsum() - cr["con_race_points"]  # GP pts only

CON_FEATURES = ["con_races_before", "con_points_before", "con_podiums_before",
                "con_wins_before", "con_dnf_before", "con_avg_finish",
                "con_podium_rate", "con_win_rate", "con_dnf_rate",
                "con_points_avg", "con_form5", "con_circ_wins",
                "con_season_gp_points"]
df = df.merge(cr[["constructorId", "raceId"] + CON_FEATURES],
              on=["constructorId", "raceId"], how="left")

# ---------- previous-season championship position ---------------------------
# CORRECT method: take the OFFICIAL final standings of season Y from
# driver_standings.csv / constructor_standings.csv (position at that season's
# last race), then map season Y's final rank forward to season Y+1.
# Entities without a previous-season entry get NaN (never a fabricated rank).
def _final_standings(std_file, id_col):
    std = pd.read_csv(RAW_DIR / std_file, na_values=[r"\N"],
                      usecols=[id_col, "raceId", "position"])
    ra_all = pd.read_csv(RAW_DIR / "races.csv", na_values=[r"\N"],
                         usecols=["raceId", "year"])
    std = std.merge(ra_all, on="raceId", how="inner")
    # keep only the LAST raceId of each season = official final classification
    final = (std.sort_values("raceId")
                .groupby([id_col, "year"], sort=False).tail(1)
                [[id_col, "year", "position"]]
                .rename(columns={"position": "prev_season_pos", "year": "year_completed"}))
    final["year"] = final["year_completed"] + 1   # standings of Y-1 apply to year Y
    return final[[id_col, "year", "prev_season_pos"]].rename(
        columns={"prev_season_pos": f"{id_col.replace('Id','')}_prev_season_pos"})

d_prev = _final_standings("driver_standings.csv", "driverId")
c_prev = _final_standings("constructor_standings.csv", "constructorId")
df = df.merge(d_prev,  on=["driverId", "year"],       how="left")
df = df.merge(c_prev,  on=["constructorId", "year"],  how="left")

# cleanup of helper columns
df = df.drop(columns=["_fp", "_fc"])

df.head()
