best_name = SELECTED_MODEL   # chosen on VALIDATION F1 only — test set untouched for selection
best_pipe = models[best_name]
print("Selected model (validation-based):", best_name)

# ---- permutation importance on raw features --------------------------------
pi = permutation_importance(best_pipe, X_test, y_test, n_repeats=10,
                            random_state=42, scoring="f1", n_jobs=-1)
pi_df = (pd.DataFrame({"feature": X_test.columns,
                       "importance": pi.importances_mean,
                       "std": pi.importances_std})
           .sort_values("importance", ascending=False))
display(pi_df.head(20))

plt.figure(figsize=(9, 7))
top = pi_df.head(18).iloc[::-1]
plt.barh(top["feature"], top["importance"], color="steelblue")
plt.title(f"Importance par permutation — {best_name} (baisse de F1 test si mélangé)")
plt.xlabel("baisse moyenne de F1"); plt.tight_layout()
plt.savefig(FIG_DIR / "interp_permutation.png", bbox_inches="tight"); plt.show()

# ---- logistic regression coefficients ---------------------------------------
lr_clf = models["Logistic Regression"].named_steps["clf"]
pre = models["Logistic Regression"].named_steps["pre"]
num_names = NUMERIC_FEATURES
coefs = pd.Series(lr_clf.coef_[0][:len(num_names)], index=num_names).sort_values()
plt.figure(figsize=(8, 6))
coefs.iloc[::-1].plot(kind="barh")
plt.title("Coefficients de la Régression Logistique — variables numériques (standardisées)")
plt.xlabel("coefficient (log-odds)"); plt.tight_layout()
plt.savefig(FIG_DIR / "interp_lr_coefs.png", bbox_inches="tight"); plt.show()
print("\nTop positive coefficients:\n", coefs.tail(8).round(3).to_string())
print("\nTop negative coefficients:\n", coefs.head(8).round(3).to_string())
