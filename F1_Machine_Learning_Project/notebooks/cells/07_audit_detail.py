KEY_TABLES = ["races", "results", "qualifying", "circuits", "drivers",
              "constructors", "driver_standings", "constructor_standings",
              "status", "pit_stops", "lap_times", "sprint_results"]

for name in KEY_TABLES:
    d = audit_details[name]
    df = d["df"]
    print("=" * 90)
    print(f"{d and ''}{name}.csv  —  {df.shape[0]} rows x {df.shape[1]} cols")
    print("-" * 90)
    print("Columns :", ", ".join(d["columns"]))
    miss = d["missing"]
    miss_str = ", ".join(f"{c}:{v}" for c, v in miss.items() if v > 0) or "none"
    print("Missing :", miss_str)
    print("Distinct:", {c: int(v) for c, v in d["nunique"].items()})
    num_cols = df.select_dtypes(include=[np.number]).columns
    if len(num_cols):
        rng = df[num_cols].agg(["min", "max"]).T
        print("Ranges  :\n", rng.to_string())
    print("\nFirst rows:")
    print(df.head().to_string(index=False))
    print()
