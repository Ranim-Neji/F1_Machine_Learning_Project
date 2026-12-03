rows = []
preds, probs = {}, {}
for name, pipe in models.items():
    p = pipe.predict(X_test)
    pr = pipe.predict_proba(X_test)[:, 1]
    preds[name], probs[name] = p, pr
    rows.append({
        "model": name,
        "accuracy":  accuracy_score(y_test, p),
        "precision": precision_score(y_test, p, zero_division=0),
        "recall":    recall_score(y_test, p, zero_division=0),
        "f1":        f1_score(y_test, p, zero_division=0),
        "roc_auc":   roc_auc_score(y_test, pr),
    })

results_df = pd.DataFrame(rows).set_index("model").round(4)
display(results_df)
results_df.to_csv(REP_DIR / "model_comparison.csv")

fig, axes = plt.subplots(1, 2, figsize=(14, 4.6))
results_df[["precision", "recall", "f1"]].plot(kind="bar", ax=axes[0])
axes[0].set_title("Précision / Rappel / F1 sur le jeu de test 2024")
axes[0].set_ylabel("score"); axes[0].set_ylim(0, 1)
axes[0].tick_params(axis="x", rotation=0)
results_df["roc_auc"].plot(kind="bar", ax=axes[1], color="seagreen")
axes[1].set_title("ROC-AUC sur le jeu de test 2024"); axes[1].set_ylim(0, 1)
axes[1].tick_params(axis="x", rotation=0)
plt.tight_layout(); plt.savefig(FIG_DIR / "eval_metrics.png", bbox_inches="tight"); plt.show()

# confusion matrices
fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
for ax, (name, p) in zip(axes, preds.items()):
    ConfusionMatrixDisplay.from_predictions(y_test, p, ax=ax, colorbar=False)
    ax.set_title(name)
plt.tight_layout(); plt.savefig(FIG_DIR / "eval_confusion.png", bbox_inches="tight"); plt.show()

# ROC curves
fig, ax = plt.subplots(figsize=(6, 5))
for name, pr in probs.items():
    RocCurveDisplay.from_predictions(y_test, pr, name=name, ax=ax)
ax.plot([0, 1], [0, 1], "k--", lw=1); ax.set_title("Courbes ROC — jeu de test 2024")
plt.tight_layout(); plt.savefig(FIG_DIR / "eval_roc.png", bbox_inches="tight"); plt.show()
