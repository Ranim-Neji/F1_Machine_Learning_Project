# Rapport de projet — Prédiction du podium en Formule 1 (2010–2024)

## 1. Résumé

Projet d'apprentissage automatique supervisé de bout en bout construit **à partir de données relationnelles brutes** : acquisition → audit → construction du jeu de données → EDA → ingénierie de variables sans fuite → prétraitement → découpage chronologique → 3 modèles → évaluation → interprétation.

- **Question :** peut-on prédire une arrivée sur le podium avant la course, et quels facteurs comptent ?
- **Données :** Kaggle « Formula 1 World Championship » de Rohan Rao (miroir Ergast), vérifié comme couvrant **1950–2024**. Sources d'extension (f1db, Jolpica) étudiées — inutiles.
- **Jeu de données :** 6 436 lignes pilote×course, 305 courses, 80 pilotes, 23 constructeurs, 35 circuits ; 41 variables numériques + 3 catégorielles ; cible `podium` (~14,2 % positifs).
- **Découpage :** entraînement 2010–2021 (5 077) / validation 2022–2023 (880) / test 2024 (479), strictement chronologique.
- **Modèles :** Régression Logistique, Arbre de Décision (profondeur réglée sur la validation), Forêt Aléatoire (profondeur réglée sur la validation), tous avec pondération des classes et pipelines sans fuite.
- **Sélection :** hyperparamètres *et* modèle gagnant choisis sur le **F1 de validation uniquement** ; le jeu de test 2024 n'a servi qu'au rapport final.
- **Variables constructeur :** calculées sur une table au niveau course-constructeur (une ligne par équipe et par course) pour que les résultats coéquipiers de la même course ne fuient pas dans l'historique du pilote ; vérifié identique pour tous les coéquipiers.
- **Rangs de saison précédente :** repris directement des **classements officiels finaux** (`driver_standings.csv` / `constructor_standings.csv`, position à la dernière course de chaque saison) reportés à l'année suivante — correspondance vérifiée à 100 % vs classements officiels 2023 ; ~17,5 % de lignes en NaN (débutants/revenants, imputés par médiane).
- **Points saisonniers :** points de Grand Prix uniquement (`*_gp_points`) ; les points de sprint (`sprint_results.csv`) sont explicitement exclus et documentés.
- **`con_podium_rate` :** part des courses d'équipe antérieures avec ≥1 voiture sur le podium — bornée [0,1], identique pour les coéquipiers.

## 2. Résultats

**F1 de validation (critère de sélection) :** LR 0,609 · DT 0,620 (p=12) · **RF 0,665 (p=20) → Forêt Aléatoire sélectionnée.**

**Jeu de test 2024 intouché** (479 lignes, 72 podiums = 15,0 %) :

| Modèle | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Régression Logistique | 0,821 | 0,451 | 0,903 | 0,602 | 0,897 |
| Arbre de Décision (p=12) | 0,854 | 0,509 | 0,764 | 0,611 | 0,878 |
| **Forêt Aléatoire (p=20)** | **0,866** | **0,534** | 0,875 | **0,663** | **0,925** |

**Meilleur modèle : Forêt Aléatoire** — choisie sur la validation, confirmée meilleure sur le test. Rappel élevé (0,875 = 63/72 podiums détectés) avec une précision modérée (0,534). Note : l'accuracy triviale « toujours non-podium » = 0,850 ≈ les 0,866 de la RF — l'accuracy est presque sans information à un taux de base de 15 % ; F1/AUC sont les métriques pertinentes.

Sélection de profondeur en validation : DT profondeur 12 → 0,620 ; RF profondeur 20 → 0,665.

## 3. Interprétation

Importance par permutation (baisse de F1 test quand une variable est mélangée) :

1. `quali_pos` ≈ 0,110 — **dominante**
2. `grid` ≈ 0,085
3. `quali_gap_pole` ≈ 0,044
4. toutes les autres variables ≈ 0–0,003

→ **La performance en qualification est le plus fort prédicteur pré-course de podium.** Les statistiques historiques pilote/constructeur comptent mais sont en grande partie redondantes avec la qualification + l'identité pilote/constructeur. Les coefficients de la LR vont dans le même sens : `grid` (−0,86), `drv_races_before` (−0,70), `drv_avg_finish` (−0,63), `quali_pos` (−0,59) sont les facteurs négatifs (protecteurs) les plus forts ; `con_win_rate`, `drv_podium_rate`, variables de points saisonniers positifs.

Importance prédictive ≠ causalité : grille/qualification reflètent le rythme voiture+pilote *et* permettent les podiums.

## 4. Points forts méthodologiques

- **Contrôle des fuites :** tout l'historique = statistiques expandantes décalées d'une course (`cumsum − courant`, `cumcount`), tri chronologique ; colonnes de résultat interdites exclues par construction ; vérifié par programme + contrôles ponctuels.
- **Données manquantes :** temps Q2/Q3 structurellement absents (pilotes éliminés) → conservés en NaN + indicateurs ; imputation par médiane dans les pipelines ajustés sur l'entraînement.
- **Déséquilibre :** `class_weight='balanced'`/`'balanced_subsample'` ; F1 et ROC-AUC rapportés, pas seulement l'accuracy.
- **Reproductibilité :** `random_state=42` fixe, `n_jobs=-1`, prétraitement par pipelines.

## 5. Limites

- Petit jeu de test (479 lignes, 72 podiums) → différences de métriques incertaines.
- Les résultats de course contiennent un aléa irréductible (abandons, incidents).
- Mélange d'ères (V8→hybride) dans les statistiques « historiques » ; les identités one-hot peuvent ne pas se transposer.
- Les pilotes arrière n'ont pas de temps Q2/Q3 → moins d'information là où la prédiction est la plus difficile.
- Probabilités non calibrées ; une seule saison de test.

## 6. Fichiers

| Chemin | Contenu |
|---|---|
| `notebooks/F1_Supervised_Machine_Learning_2010_2024.ipynb` | Notebook exécuté (toutes les sorties) |
| `notebooks/cells/` | Sources du notebook (fragments markdown + python) |
| `data/raw/kaggle/` | 14 CSV originaux, non modifiés |
| `data/processed/ml_dataset_2010_2024.csv` | Jeu de données ML construit |
| `reports/raw_data_audit.xlsx` | Audit des données brutes (inventaire + valeurs manquantes) |
| `reports/data_dictionary.md` | Documentation au niveau colonne |
| `reports/data_manifest.md` | Provenance des sources |
| `reports/oral_defense_preparation.md` | Q/R de soutenance + exercices |
| `reports/model_comparison.csv` | Tableau des métriques |
| `reports/validation_checklist.csv` | Checklist des exigences |
| `figures/*.png` | 12 graphiques |

## 7. Checklist de validation

Voir `reports/validation_checklist.csv` — **tous les contrôles programmatiques PASS**
(saisons, ≥15 variables, cible binaire, unicité, découpage chronologique,
pas de fuite de résultat, isolation des pipelines, 3 modèles, test intouché,
brut préservé, traité sauvegardé, figures générées).
