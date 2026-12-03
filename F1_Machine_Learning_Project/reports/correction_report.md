# Rapport de correction — Correctifs de l'audit académique

**Date :** 2026-12-03 · **Périmètre :** les quatre problèmes méthodologiques identifiés lors de la revue.
**Méthode :** cellules modifiées sur place (`notebooks/cells/`), notebook ré-assemblé et **ré-exécuté de bout en bout** (36 cellules, 0 erreur). Tous les éléments ci-dessous proviennent de sorties réelles.

---

## Problème 1 — Fuite des variables historiques constructeur — **PASS (corrigé)**

**Problème confirmé :** auparavant `groupby("constructorId").cumsum()` s'exécutait sur des lignes *pilote-course*, donc l'historique constructeur d'un pilote pouvait inclure le résultat de sa coéquipière dans la même course.

**Correctif** (`13_features.py`) :
- Nouvelle table intermédiaire `cr` : **une ligne par constructeur et par course** — `con_race_points` (deux voitures additionnées), `con_race_podiums`, `con_race_wins`, `con_race_dnf`, `con_race_cars`, sommes des arrivées classées.
- Toutes les statistiques expandantes (`con_races_before`, `con_points_before`, `con_podiums_before`, `con_wins_before`, `con_dnf_before`, `con_avg_finish`, taux, `con_form5` sur les **5 courses d'équipe** précédentes, `con_circ_wins`, `con_season_gp_points`) calculées sur `cr` avec `cumsum − courant` / `cumcount`, puis fusionnées sur `(constructorId, raceId)`.
- `con_podium_rate` = part des courses d'équipe antérieures avec ≥1 voiture sur le podium — bornée [0,1].
- `driver_prev_season_pos`/`constructor_prev_season_pos` = position finale **officielle** lue dans `driver_standings.csv`/`constructor_standings.csv` à la dernière course de chaque saison, reportée à l'année suivante.
- `drv_season_points`/`con_season_points` renommés `*_gp_points` (points de GP uniquement ; points de sprint exclus — `sprint_results.csv` partage le `raceId` du GP).

**Preuves (cellule 14 du notebook exécuté) :**
- *Cohérence coéquipiers :* les **3 217** groupes course-constructeur avec ≥2 voitures → **0 groupe** avec des variables `con_*` différentes. PASS.
- *Recalcul indépendant* (chemin de code différent, depuis les lignes pilote-course) : McLaren (`constructorId=1`) @ Grand Prix de Miami 2024-05-05 → `con_points_before` variable=2955 vs manuel=2955 OK ; `con_races_before` 286=286 OK. PASS.
- `con_podium_rate` ∈ [0.000, 1.000]. PASS.
- Classements officiels : correspondance **100 % (21/21 pilotes)** entre la position officielle finale 2023 et la variable `driver_prev_season_pos` en 2024. PASS.
- Aucun résultat d'équipe de la course courante ne peut entrer : les statistiques sont décalées d'une *course d'équipe* sur la table agrégée.

## Problème 2 — Classements de championnat de la saison précédente — **PASS (corrigé)**

**Problème confirmé :** l'ancien code classait les saisons de chaque entité *par rapport à sa propre historique* — sans signification.

**Correctif :** positions finales lues directement dans `driver_standings.csv`/`constructor_standings.csv` (round maximal de chaque saison) puis reportées à l'année suivante ; NaN si pas d'entrée la saison précédente (débutants/revenants — 17,5 % des lignes, 2010 utilise les vrais classements 2009).

## Problème 3 — Audit des valeurs manquantes brutes — **PASS (corrigé)**

**Correctif :** `pd.read_csv(..., na_values=[r"\N"])` dans la cellule d'audit ; CSV bruts intacts.

**Preuve :** la checklist rapporte `results.position missing = 10 953` (était 0 avant — `\N` était compté comme valeur). `reports/raw_data_audit.xlsx` régénéré : la feuille `missing_values` liste désormais chaque colonne contenant `\N`/NaN.

## Problème 4 — Sélection du modèle / intégrité du jeu de test — **PASS (corrigé)**

**Problème confirmé :** la cellule d'interprétabilité utilisait `results_df["f1"].idxmax()` — la performance sur le test choisissait le gagnant.

**Correctif :** après entraînement, `val_f1` est calculé pour les trois finalistes ; `SELECTED_MODEL = argmax(val_f1)` ; la cellule d'interprétation utilise `SELECTED_MODEL`. Les métriques de test sont toujours rapportées pour les trois modèles mais ne jouent aucun rôle dans la sélection. Les profondeurs d'arbres sont aussi choisies sur le F1 de validation.

**Preuve (cellule 28) :**
```
Validation F1 (selection criterion):
  Logistic Regression    0.6094
  Decision Tree          0.6195
  Random Forest          0.6646
-> SELECTED MODEL (by validation only): Random Forest
```
La checklist assert `SELECTED_MODEL == argmax(val_f1)`. PASS.

## Résultats après ré-exécution (trois modèles, test 2024 intouché)

| Modèle | Acc | Préc | Rapp | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Régression Logistique | 0.8205 | 0.4514 | 0.9028 | 0.6019 | 0.8971 |
| Arbre de Décision (p=12, sélectionné sur val) | 0.8539 | 0.5093 | 0.7639 | 0.6111 | 0.8776 |
| **Forêt Aléatoire (p=20, sélectionnée sur val)** | **0.8664** | **0.5339** | 0.8750 | **0.6632** | **0.9245** |

Notes : le modèle sélectionné sur la validation coïncide aussi avec le meilleur sur le test — la sélection n'a pas été influencée par les résultats du test. Figures, audit xlsx, CSV traité et checklist régénérés. Conclusion, dictionnaire des données, rapport de projet, README et document de soutenance mis à jour.

## WARNING restants (non bloquants, documentés)

- `grid == 0` sur 85 lignes (marqueur Ergast « pas de grille ») — conservé comme valeur distincte ; jamais podium.
- 24 courses de pilote sans session de qualification → imputées par médiane.
- Temps `q1_s/q2_s/q3_s` absolus non normalisés par circuit (seul `quali_gap_pole` l'est).
- `driver/constructor_prev_season_pos` ~17,5 % de NaN (débutants/revenants ; 2010 = classements 2009 réels) → imputation médiane.
- Une seule saison de test → incertitude des métriques ; l'accuracy reste proche de la baseline triviale — F1/AUC sont les métriques pertinentes.
- Carrière pré-2010 exclue → les variables d'expérience sont relatives à l'ère d'étude.
- Points de sprint exclus des variables saisonnières (fallback documenté).

## Statut de la checklist

`reports/validation_checklist.csv` : **18/18 PASS** (12 originaux + 6 contrôles de correction).
Exécution du notebook : **36/36 cellules, 0 erreur** sur le kernel 64 bits `f1py`.
