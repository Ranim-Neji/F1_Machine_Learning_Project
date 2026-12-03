import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import requests

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, confusion_matrix,
                             ConfusionMatrixDisplay, RocCurveDisplay)
from sklearn.inspection import permutation_importance

sns.set_theme(style="whitegrid", palette="colorblind")
plt.rcParams["figure.dpi"] = 110
pd.set_option("display.max_columns", 100)
pd.set_option("display.width", 160)

# ------------------------------------------------------------------
# Project layout — works both from the project root and from
# notebooks/ (nbconvert executes with cwd = notebook directory)
# ------------------------------------------------------------------
def find_base():
    cands = [Path.cwd(), *Path.cwd().parents]
    # 1) prefer the directory that already contains the raw CSVs
    for p in cands:
        if list((p / "data" / "raw" / "kaggle").glob("*.csv")):
            return p
    # 2) then a directory that looks like the project root
    for p in cands:
        if (p / "notebooks").is_dir() or (p / "data").is_dir():
            return p
    return Path.cwd()

BASE_DIR = find_base()
RAW_DIR  = BASE_DIR / "data" / "raw" / "kaggle"
PROC_DIR = BASE_DIR / "data" / "processed"
FIG_DIR  = BASE_DIR / "figures"
REP_DIR  = BASE_DIR / "reports"
for d in (RAW_DIR, PROC_DIR, FIG_DIR, REP_DIR):
    d.mkdir(parents=True, exist_ok=True)

KAGGLE_ZIP_URL = ("https://www.kaggle.com/api/v1/datasets/download/"
                  "rohanrao/formula-1-world-championship-1950-2020")
EXPECTED_CSVS = ["circuits.csv", "constructors.csv", "drivers.csv",
                 "races.csv", "results.csv", "qualifying.csv",
                 "lap_times.csv", "pit_stops.csv", "driver_standings.csv",
                 "constructor_standings.csv", "constructor_results.csv",
                 "status.csv", "seasons.csv", "sprint_results.csv"]

def ensure_raw_data():
    """Download the Kaggle F1 dataset if the raw CSVs are missing."""
    missing = [c for c in EXPECTED_CSVS if not (RAW_DIR / c).exists()]
    if not missing:
        print(f"Raw data already present in {RAW_DIR} ({len(EXPECTED_CSVS)} files).")
        return
    print(f"Missing {len(missing)} raw files -> downloading Kaggle dataset ...")
    # Kaggle's download endpoint requires an API-like User-Agent
    r = requests.get(KAGGLE_ZIP_URL, timeout=300,
                     headers={"User-Agent": "kaggle-api/v1.7"})
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    z.extractall(RAW_DIR)
    still = [c for c in EXPECTED_CSVS if not (RAW_DIR / c).exists()]
    print("Extracted.", "Still missing:" , still if still else "none")

ensure_raw_data()
print("Project root :", BASE_DIR)
print("Raw dir      :", RAW_DIR)
