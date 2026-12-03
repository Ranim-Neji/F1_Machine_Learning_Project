from sklearn.metrics import f1_score
from sklearn.base import clone

def fresh_pre():
    return clone(preprocessor)   # independent copy fitted per pipeline

def score_val(pipe, Xv, yv):
    p = pipe.predict(Xv)
    return f1_score(yv, p, zero_division=0)

models = {}

# ---- 1. Logistic Regression -------------------------------------------------
lr = Pipeline([("pre", fresh_pre()),
               ("clf", LogisticRegression(max_iter=3000, class_weight="balanced",
                                          random_state=42))])
lr.fit(X_train, y_train)
models["Logistic Regression"] = lr

# ---- 2. Decision Tree (depth tuned on validation) ---------------------------
best_dt, best_f1 = None, -1
for depth in [3, 5, 8, 12, None]:
    dt = Pipeline([("pre", fresh_pre()),
                   ("clf", DecisionTreeClassifier(max_depth=depth,
                                                 min_samples_leaf=20,
                                                 class_weight="balanced",
                                                 random_state=42))])
    dt.fit(X_train, y_train)
    f1 = score_val(dt, X_val, y_val)
    print(f"DT max_depth={depth}: val F1={f1:.4f}")
    if f1 > best_f1:
        best_f1, best_dt = f1, dt
models["Decision Tree"] = best_dt
print(f"-> selected max_depth={best_dt.named_steps['clf'].max_depth} "
      f"(val F1={best_f1:.4f})")

# ---- 3. Random Forest --------------------------------------------------------
best_rf, best_f1r = None, -1
for depth in [8, 12, 20]:
    rf = Pipeline([("pre", fresh_pre()),
                   ("clf", RandomForestClassifier(n_estimators=400, max_depth=depth,
                                                  min_samples_leaf=5,
                                                  class_weight="balanced_subsample",
                                                  n_jobs=-1, random_state=42))])
    rf.fit(X_train, y_train)
    f1 = score_val(rf, X_val, y_val)
    print(f"RF max_depth={depth}: val F1={f1:.4f}")
    if f1 > best_f1r:
        best_f1r, best_rf = f1, rf
models["Random Forest"] = best_rf
print(f"-> selected max_depth={best_rf.named_steps['clf'].max_depth} "
      f"(val F1={best_f1r:.4f})")

print("\nAll models trained on", len(X_train), "rows; validation on",
      len(X_val), "rows.")

# ---- model selection uses VALIDATION performance ONLY ------------------------
# The 2024 test set is reserved for the final, untouched report. Choosing the
# "best" model by test F1 would be a (mild) form of test-set leakage.
val_f1 = {name: f1_score(y_val, pipe.predict(X_val), zero_division=0)
          for name, pipe in models.items()}
print("\nValidation F1 (selection criterion):")
for n, v in val_f1.items():
    print(f"  {n:22s} {v:.4f}")
SELECTED_MODEL = max(val_f1, key=val_f1.get)
print(f"-> SELECTED MODEL (by validation only): {SELECTED_MODEL}")
