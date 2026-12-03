train_mask = df["year"].between(2010, 2021)
val_mask   = df["year"].between(2022, 2023)
test_mask  = df["year"] == 2024

X_train, y_train = X[train_mask], y[train_mask]
X_val,   y_val   = X[val_mask],   y[val_mask]
X_test,  y_test  = X[test_mask],  y[test_mask]

for nm, m in [("train", train_mask), ("val", val_mask), ("test", test_mask)]:
    sub = df[m]
    print(f"{nm:5s}: {sub.year.min()}–{sub.year.max()}  rows={len(sub):5d}  "
          f"podium_rate={sub.podium.mean():.3f}  races={sub.raceId.nunique()}")

assert X_train["year"].max() if "year" in X_train else True  # year not a feature; guard anyway
assert df.loc[train_mask, "year"].max() <= 2021
assert df.loc[val_mask, "year"].min() >= 2022 and df.loc[val_mask, "year"].max() <= 2023
assert df.loc[test_mask, "year"].min() == 2024
print("\nPASS  chronological separation verified")
