drv_stats = (df.groupby(["driverId", "driverRef", "surname"])
               .agg(races=("podium", "size"), podiums=("podium", "sum"),
                    podium_rate=("podium", "mean"), wins=("win", "sum"))
               .reset_index()
               .sort_values("podiums", ascending=False))
top_drv = drv_stats.head(15)

con_stats = (df.groupby(["constructorId", "constructor"])
               .agg(races=("podium", "size"), podiums=("podium", "sum"),
                    podium_rate=("podium", "mean"), wins=("win", "sum"))
               .reset_index()
               .sort_values("podiums", ascending=False))

fig, axes = plt.subplots(1, 2, figsize=(15, 5))
sns.barplot(data=top_drv, x="podiums", y="surname", ax=axes[0], color="steelblue")
axes[0].set_title("15 meilleurs pilotes par arrivées sur le podium (2010–2024)")
axes[0].set_xlabel("arrivées sur le podium"); axes[0].set_ylabel("")
sns.barplot(data=con_stats, x="podiums", y="constructor", ax=axes[1], color="seagreen")
axes[1].set_title("Arrivées sur le podium par constructeur")
axes[1].set_xlabel("arrivées sur le podium"); axes[1].set_ylabel("")
plt.tight_layout(); plt.savefig(FIG_DIR / "eda_podium_entities.png", bbox_inches="tight"); plt.show()

print("Top drivers:\n", top_drv[["surname", "races", "podiums", "wins"]].head(10).to_string(index=False))
print("\nConstructors:\n", con_stats[["constructor", "races", "podiums", "wins"]].to_string(index=False))
