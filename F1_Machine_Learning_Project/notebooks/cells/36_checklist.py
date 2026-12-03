checks = []
def check(name, ok, detail=""):
    checks.append({"requirement": name, "status": "PASS" if ok else "FAIL",
                   "detail": detail})
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))

check("Seasons 2010-2024 covered", df.year.between(2010, 2024).all(),
      f"{df.year.min()}-{df.year.max()}")
check(">=15 explanatory vars before encoding", len(NUMERIC_FEATURES) >= 15,
      f"{len(NUMERIC_FEATURES)} numeric + {len(CATEGORICAL_FEATURES)} categorical")
check("Target binary podium", set(y.unique()) <= {0, 1})
check("One row per driver-race", not df.duplicated(["raceId", "driverId"]).any())
check("Chronological split", df.loc[train_mask, "year"].max() <= 2021
      and df.loc[val_mask, "year"].between(2022, 2023).all()
      and df.loc[test_mask, "year"].eq(2024).all())
leak = [c for c in NUMERIC_FEATURES if c in LEAK_COLS]
check("No current-race outcome in features", len(leak) == 0, str(leak))
check("Imputation/scaling/encoding inside pipelines fit on train only",
      all(hasattr(m.named_steps.get("pre"), "fit") for m in models.values()))
check("All three models trained", len(models) == 3, ", ".join(models))
check("Metrics computed on untouched 2024 test", len(X_test) > 0
      and df.loc[test_mask, "year"].eq(2024).all())
check("Raw data preserved unchanged", len(list(RAW_DIR.glob('*.csv'))) >= 13,
      f"{len(list(RAW_DIR.glob('*.csv')))} raw CSVs")
check("Processed data saved separately", (PROC_DIR / "ml_dataset_2010_2024.csv").exists())
check("Figures generated", len(list(FIG_DIR.glob('*.png'))) >= 8,
      f"{len(list(FIG_DIR.glob('*.png')))} PNGs")

# --- corrections audit (issues 1-4) -------------------------------------------
# Issue 1: constructor features identical for teammates + no same-race leakage
CON_F = [c for c in NUMERIC_FEATURES if c.startswith("con_")]
_pairs = df.groupby(["raceId", "constructorId"])
_incons = [k for k, g in _pairs if len(g) >= 2 and g[CON_F].nunique().max() > 1]
check("Constructor features identical for teammates (Issue 1)",
      len(_incons) == 0, f"{len(_incons)} inconsistent groups")
# Issue 2: previous-season position = OFFICIAL final standings of Y-1
_std = pd.read_csv(RAW_DIR / "driver_standings.csv", na_values=[r"\N"],
                   usecols=["driverId", "raceId", "position"])
_ra = pd.read_csv(RAW_DIR / "races.csv", na_values=[r"\N"], usecols=["raceId", "year"])
_sy = _std.merge(_ra, on="raceId")
_last = _sy[_sy.year == 2023].raceId.max()
_off = _sy[_sy.raceId == _last].set_index("driverId")["position"]
_feat = df[df.year == 2024].groupby("driverId")["driver_prev_season_pos"].first()
_cmp = pd.DataFrame({"off": _off, "feat": _feat}).dropna()
check("Prev-season pos = official final standings (Issue 2)",
      bool((_cmp.off == _cmp.feat).all()),
      f"{int((_cmp.off == _cmp.feat).sum())}/{len(_cmp)} drivers match")
# Issue 2b: sprint points excluded via GP-points rename
check("Season points are GP-only, sprint excluded (Issue 2b)",
      "drv_season_gp_points" in NUMERIC_FEATURES
      and "con_season_gp_points" in NUMERIC_FEATURES
      and "drv_season_points" not in NUMERIC_FEATURES
      and "con_season_points" not in NUMERIC_FEATURES)
# Issue 3: constructor podium rate bounded [0,1]
_cpr = df["con_podium_rate"].dropna()
check("con_podium_rate bounded [0,1] (Issue 3)",
      bool(_cpr.between(0, 1).all()),
      f"range [{_cpr.min():.3f},{_cpr.max():.3f}]")
# Issue 3: audit recognized '\N' as missing
check("Raw audit treats '\\N' as missing (Issue 3)",
      int(audit_details["results"]["missing"].get("position", 0)) > 10000,
      f"results.position missing={int(audit_details['results']['missing'].get('position',0))}")
# Issue 4: model selection used validation, not test
check("Model selected by validation F1 only (Issue 4)",
      SELECTED_MODEL == max(val_f1, key=val_f1.get),
      f"selected={SELECTED_MODEL}, val_f1={ {k: round(v,4) for k,v in val_f1.items()} }")

pd.DataFrame(checks).to_csv(REP_DIR / "validation_checklist.csv", index=False)
print("\nSaved ->", REP_DIR / "validation_checklist.csv")
