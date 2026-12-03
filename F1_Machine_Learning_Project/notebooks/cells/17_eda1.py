print("Shape:", df.shape)
print("Races:", df.raceId.nunique(), "| Seasons:", df.year.nunique(),
      "| Drivers:", df.driverId.nunique(), "| Constructors:", df.constructorId.nunique(),
      "| Circuits:", df.circuitId.nunique())

overview = (df.groupby("year")
              .agg(races=("raceId", "nunique"),
                   driver_races=("podium", "size"),
                   podiums=("podium", "sum"),
                   podium_rate=("podium", "mean"))
              .round(3))
display(overview)

fig, axes = plt.subplots(1, 2, figsize=(13, 4))
sns.countplot(data=df, x="podium", ax=axes[0])
axes[0].set_title("Distribution de la cible : podium vs non-podium (2010–2024)")
axes[0].set_xlabel("podium"); axes[0].set_ylabel("courses de pilote")
overview["podium_rate"].plot(marker="o", ax=axes[1])
axes[1].set_title("Taux de podium par saison"); axes[1].set_xlabel("saison")
axes[1].set_ylabel("part des courses de pilote terminées sur le podium")
plt.tight_layout(); plt.savefig(FIG_DIR / "eda_target.png", bbox_inches="tight"); plt.show()

print("\nDescriptive statistics — numeric features:")
display(df[NUMERIC_FEATURES].describe().T.round(3))
