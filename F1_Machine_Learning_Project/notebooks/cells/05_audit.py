# Load every raw CSV. Ergast encodes missing values as the literal string
# '\N' -> declare it as NA so missing-value counts are CORRECT (raw files
# themselves are never modified).
raw_files = {p.stem: p for p in RAW_DIR.glob("*.csv")}
audit_rows = []
audit_details = {}

for name, path in sorted(raw_files.items()):
    df = pd.read_csv(path, low_memory=False, na_values=[r"\N"])
    n_rows, n_cols = df.shape
    n_dup = int(df.duplicated().sum())
    miss = df.isna().sum()
    rec = {
        "file": path.name,
        "rows": n_rows,
        "columns": n_cols,
        "duplicate_rows": n_dup,
        "missing_cells": int(miss.sum()),
        "missing_pct": round(100 * miss.sum() / df.size, 2),
    }
    audit_rows.append(rec)
    audit_details[name] = {
        "df": df,
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "head": df.head(),
        "missing": miss,
        "nunique": df.nunique(),
    }

audit_df = pd.DataFrame(audit_rows)
display(audit_df)

# Persist the audit to Excel (one sheet: inventory; one sheet: missing values)
with pd.ExcelWriter(REP_DIR / "raw_data_audit.xlsx", engine="openpyxl") as xl:
    audit_df.to_excel(xl, sheet_name="inventory", index=False)
    miss_long = []
    for name, d in audit_details.items():
        for col, cnt in d["missing"].items():
            if cnt > 0:
                miss_long.append({"file": name + ".csv", "column": col,
                                  "missing": int(cnt),
                                  "pct": round(100 * cnt / len(d["df"]), 2)})
    pd.DataFrame(miss_long).to_excel(xl, sheet_name="missing_values", index=False)
print("Saved audit ->", REP_DIR / "raw_data_audit.xlsx")
