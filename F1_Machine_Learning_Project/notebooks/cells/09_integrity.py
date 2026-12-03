import pandas as pd

# Read tables with Ergast's '\N' null marker treated as NaN
na = [r"\N"]
races   = pd.read_csv(RAW_DIR / "races.csv",   na_values=na, low_memory=False)
results = pd.read_csv(RAW_DIR / "results.csv", na_values=na, low_memory=False)
qual    = pd.read_csv(RAW_DIR / "qualifying.csv", na_values=na, low_memory=False)
drivers = pd.read_csv(RAW_DIR / "drivers.csv", na_values=na, low_memory=False)
consts  = pd.read_csv(RAW_DIR / "constructors.csv", na_values=na, low_memory=False)
circuits= pd.read_csv(RAW_DIR / "circuits.csv",na_values=na, low_memory=False)
status  = pd.read_csv(RAW_DIR / "status.csv",  na_values=na, low_memory=False)

years = races.set_index("raceId")["year"]
res   = results.copy(); res["year"] = res["raceId"].map(years)
res14 = res[(res.year >= 2010) & (res.year <= 2024)]

checks = []
def fk(name, child_ids, parent_ids):
    child_ids = pd.Series(child_ids).dropna().unique()
    parent_ids = set(pd.Series(parent_ids).dropna().unique())
    orphans = sorted(set(child_ids) - parent_ids)
    checks.append({"relationship": name,
                   "child_rows": int(len(child_ids)),
                   "orphan_keys": len(orphans),
                   "examples": orphans[:5]})
    return orphans

fk("results.raceId      -> races.raceId",      res14.raceId,      races.raceId)
fk("results.driverId    -> drivers.driverId",  res14.driverId,    drivers.driverId)
fk("results.constructorId->constructors.id",   res14.constructorId, consts.constructorId)
fk("results.statusId    -> status.statusId",   res14.statusId,    status.statusId)
fk("qualifying.raceId   -> races.raceId",      qual.raceId,       races.raceId)
fk("qualifying.driverId -> drivers.driverId",  qual.driverId,     drivers.driverId)
fk("races.circuitId     -> circuits.circuitId",races.circuitId,   circuits.circuitId)

fk_df = pd.DataFrame(checks)
display(fk_df)
print("\nInterpretation: orphan_keys = 0 means every foreign key resolves.")
