X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES].copy()
y = df["podium"].astype(int)

numeric_pipe = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler",  StandardScaler()),
])
preprocessor = ColumnTransformer([
    ("num", numeric_pipe, NUMERIC_FEATURES),
    ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
])

# quick sanity: fit on a small slice to verify the transformer works
preprocessor.fit(X.iloc[:500], y.iloc[:500])
Xt = preprocessor.transform(X.iloc[:3])
print("Transformed shape (3 rows):", Xt.shape)
print("Pipeline OK — imputer/scaler/one-hot all functional")
