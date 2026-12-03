fig, axes = plt.subplots(1, 3, figsize=(17, 4.5))

sns.boxplot(data=df, x="podium", y="grid", ax=axes[0])
axes[0].set_title("Grille de départ selon le résultat"); axes[0].set_xlabel("podium")

sns.boxplot(data=df, x="podium", y="quali_pos", ax=axes[1])
axes[1].set_title("Position en qualification selon le résultat"); axes[1].set_xlabel("podium")

# podium rate by grid position (aggregated to reduce noise)
g = (df.groupby("grid")["podium"].agg(["mean", "size"]).reset_index()
       .query("size >= 30"))
sns.lineplot(data=g, x="grid", y="mean", marker="o", ax=axes[2])
axes[2].set_title("Taux de podium vs grille de départ"); axes[2].set_xlabel("position de grille")
axes[2].set_ylabel("taux de podium")
plt.tight_layout(); plt.savefig(FIG_DIR / "eda_grid_quali.png", bbox_inches="tight"); plt.show()

# missing-value visualisation on the modelling frame
miss = df[NUMERIC_FEATURES].isna().mean().sort_values(ascending=False)
miss = miss[miss > 0]
if len(miss):
    plt.figure(figsize=(8, 4))
    sns.barplot(x=miss.values, y=miss.index, color="coral")
    plt.title("Part de valeurs manquantes par variable numérique")
    plt.xlabel("part manquante"); plt.tight_layout()
    plt.savefig(FIG_DIR / "eda_missing.png", bbox_inches="tight"); plt.show()
print(miss.round(3).to_string())
