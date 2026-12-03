# Rapport d'audit académique — Projet de prédiction du podium F1

**Date d'audit :** 2026-12-03 · **Auditeur :** ré-inspection indépendante du notebook, des données traitées, du code de variables, des pipelines et des rapports.
**Méthode :** chaque affirmation ci-dessous a été revérifiée sur `data/raw/kaggle/*.csv`, `data/processed/ml_dataset_2010_2024.csv`, les sorties du notebook exécuté et `reports/*.csv|xlsx|md`. Rien n'est accepté au motif que le notebook « s'est exécuté ».

Classification : **PASS** = vérifié correct · **WARNING** = fonctionne mais avec une réserve à corriger ou divulguer · **FAIL** = incorrect/invalide.

---

## 1. Vérification du jeu de données final

| Élément | Valeur | Statut |
|---|---|---|
| Observations | **6 436** | PASS |
| Courses | **305** | PASS |
| Pilotes | **80** | PASS |
| Constructeurs | **23** | PASS |
| Circuits | **35** | PASS |
| Saisons | 2010–2024, les 15 présentes | PASS |
| Variables explicatives avant encodage | **41 numériques + 3 IDs catégorielles = 44 entrées** | PASS (≥15 requis) |
| Cible | `podium` = `positionOrder ≤ 3` ; 915 positifs (**14,22 %**), 5 521 négatifs (85,78 %) | PASS |
| Valeurs manquantes dans le cadre de variables brut | 12 063 cellules, concentrées dans `q3_s` (3 495), `driver/constructor_prev_season_pos` (1 453 / 998), taux d'historique des débutants (~80 chacune) | PASS (structurel, imputé dans le pipeline) |
| Valeurs manquantes après prétraitement | **0** — `SimpleImputer(median)` dans les pipelines ajustés sur l'entraînement garantit une matrice complète | PASS |
| Podiums par course | exactement 3 dans les 305 courses | PASS |
| Unicité pilote×course | assertée, 0 doublon | PASS |

Lignes par saison (cohérence avec les calendriers réels) : 2010:456, 2011:456, 2012:480, 2013:418, 2014:407, 2015:378, 2016:462, 2017:400, 2018:420, 2019:420, 2020:340, 2021:440, 2022:440, 2023:440, 2024:479 — cohérent avec les courses annulées/ajoutées (ex. COVID 2020, attrition 2015–16).

**Exigence ≥15 variables : SATISFAITE** — 44 entrées avant encodage, toutes listées dans `reports/data_dictionary.md` et affichées par la cellule de vérification du notebook.

---

## 2. Audit des fuites variable par variable

Méthode vérifiée : `df` est trié par `(race_date, raceId)` ; chaque variable d'historique est `cumsum(x) − x` ou `cumcount()` dans un groupe, c.-à-d. uniquement des courses strictement antérieures. Recalcul indépendant depuis les CSV bruts pour 44 courses de pilote (pilotes 1 et 4, les 22 courses de 2024) : **tout correspondait exactement** (courses, podiums, points de saison, arrivée moyenne).

| # | Variable | Source | Calcul | Disponible pré-course ? | Risque de fuite |
|---|---|---|---|---|---|
| 1 | `grid` | results.grid | colonne directe | Oui (fixée avant la course) | Aucun — **mais voir W1 : 85 lignes ont grid=0** |
| 2 | `round` | races.round | colonne directe | Oui | Aucun |
| 3 | `circuit_alt` | circuits.alt | colonne directe | Oui (statique) | Aucun |
| 4 | `quali_pos` | qualifying.position | colonne directe | Oui | Aucun — 24 lignes manquantes → imputées (W2) |
| 5–7 | `q1_s,q2_s,q3_s` | qualifying.q1/q2/q3 | `m:ss.mmm`→secondes | Oui | Aucun — **temps absolus non normalisés par circuit (W3)** |
| 8 | `quali_gap_pole` | q3_s par course | q3 − min(q3) dans la course | Oui | Aucun |
| 9 | `grid_quali_diff` | grid, quali_pos | grid − quali_pos | Oui | Aucun |
| 10 | `quali_reached_q3` | q3_s | indicateur notna | Oui | Aucun |
| 11 | `drv_races_before` | results | cumcount par driverId | Oui | Aucun (vérifié) |
| 12 | `drv_points_before` | results.points | cumsum−courant par pilote | Oui | Aucun (vérifié) |
| 13 | `drv_podiums_before` | podium | cumsum−courant | Oui | Aucun |
| 14 | `drv_wins_before` | finish_pos==1 | cumsum−courant | Oui | Aucun |
| 15 | `drv_dnf_before` | finish_pos NaN | cumsum−courant | Oui | Aucun |
| 16 | `drv_avg_finish` | finish_pos | (Σ pos antérieures)/(nb classées antérieures) | Oui | Aucun — arrivées classées uniquement |
| 17–20 | `drv_podium_rate, drv_win_rate, drv_dnf_rate, drv_points_avg` | ci-dessus | nb antérieur ÷ courses antérieures ; NaN si 0 course | Oui | Aucun |
| 21 | `drv_form5` | finish_pos | `shift(1).rolling(5,min_periods=1).mean()` par pilote — vérifié : ignore les NaN (abandons exclus) | Oui | Aucun |
| 22–31 | `con_*` (mêmes 10 motifs) | results par constructorId | logique expandante identique par constructeur | Oui | Aucun — **mais `con_form5` ≈ ~2,5 dernières courses (2 voitures/course), voir W5** |
| 32 | `drv_circ_races_before` | results | cumcount par (driverId,circuitId) | Oui | Aucun |
| 33 | `drv_circ_podiums` | podium | cumsum−courant par (pilote,circuit) | Oui | Aucun |
| 34 | `drv_circ_wins` | win | cumsum−courant par (pilote,circuit) | Oui | Aucun |
| 35 | `con_circ_wins` | win | cumsum−courant par (constructeur,circuit) | Oui | Aucun |
| 36 | `drv_season_gp_points` | results.points | cumsum−courant par (driverId,year) ; points de GP uniquement, sprint exclu | Oui (courses antérieures cette saison) | Aucun (vérifié : 0 avant l'ouverture de saison) |
| 37 | `drv_season_races` | — | cumcount par (driverId,year) | Oui | Aucun |
| 38 | `con_season_gp_points` | results.points | cumsum−courant par (constructorId,year) ; sprint exclu | Oui | Aucun |
| 39 | `driver_prev_season_pos` | classements officiels `driver_standings` (position finale de l'année−1) reportée à l'année | Oui | Aucun — NaN pour les sans-saison-précédente (W4) |
| 40 | `constructor_prev_season_pos` | idem par constructeur | idem | Oui | Aucun — mêmes réserves |
| 41–43 | `driverId, constructorId, circuitId` | tables de dimension | one-hot, `handle_unknown='ignore'` | Oui | Aucun |

**Audit des colonnes interdites :** `position, positionOrder, positionText, points, laps, time, milliseconds, fastestLap*, rank, statusId, status, podium, win, dnf, finish_pos` figurent tous dans `LEAK_COLS` et sont exclus de `X` ; la cellule checklist assert que l'intersection est vide → **PASS**. `lap_times.csv` et `pit_stops.csv` ne sont chargés que pour l'audit et **n'entrent jamais dans les variables** → correct (information post-course).

**Ordre à l'intérieur d'une saison :** `groupby(..., sort=False)` préserve le tri global par `race_date`, donc cumcount/cumsum suivent la vraie chronologie ; les égalités de `race_date` sont départagées par `raceId`. Vérifié : les points de saison GP de Hamilton = 0 avant sa première course 2024 et progressent course par course. → PASS.

---

## 3. Audit de provenance des sources

| Table(s) | Source | Saisons utilisées | Vérification des identifiants |
|---|---|---|---|
| circuits, constructors, drivers, races, results, qualifying, status (+ lap_times, pit_stops, standings, sprint_results pour l'audit) | **Source unique :** Kaggle « Formula 1 World Championship » de Rohan Rao = miroir relationnel Ergast/Jolpica | **1950–2024, toutes depuis cette source** | n/a — un seul schéma, un seul espace d'IDs |

**Constat clé pour l'exigence d'extension du sujet :** le sujet anticipait Kaggle (→2020) + une extension pour 2021–2024. La vérification montre que ce build (2025-01) **contient déjà 2021–2024** :
- `races.csv` : 2021→22 courses, 2022→22, 2023→22, 2024→24 — conforme aux calendriers F1 réels.
- Les lignes `results.csv` 2010+ par année confirment la couverture ; les driverIds 852–862 sont des débuts post-2020 (ex. rookies 2024) et **tous résolus** dans `drivers.csv` (0 orphelin de clé étrangère sur chaque relation vérifiée).
- f1db / API Jolpica-F1 ont été étudiés et sont **légitimement inutiles** — documenté dans `data_manifest.md` plutôt qu'ignoré silencieusement. → **PASS**, avec la remarque que « vérifier, ne pas supposer » a été satisfait par les comptes de lignes et les recoupements calendaires.

Aucune fusion inter-sources n'a été effectuée : aucun risque de réconciliation d'identifiants. Si le professeur s'attendait à deux sources, la réponse honnête est : la couverture vérifiée de la source principale a rendu l'extension redondante.

---

## 4. Audit de la méthodologie ML

| Contrôle | Constat | Statut |
|---|---|---|
| Découpage chronologique | entraînement 2010–2021 (5 077 lignes, 711 pos), val 2022–2023 (880, 132 pos), test 2024 (479, 72 pos) ; assertions dans le code | PASS |
| Emplacement d'ajustement du prétraitement | `clone(preprocessor)` par pipeline → chaque `fit` sur `X_train` uniquement ; imputer/scaler/encodeur ne voient jamais val/test | PASS |
| Fuite de la cible dans X | colonnes interdites exclues par construction + assertées | PASS |
| Pipeline/ColumnTransformer | usage correct ; numérique→imputation+normalisation, catégoriel→one-hot | PASS |
| Temps de qualification manquants | conservés en NaN (structurel), imputés par médiane ; l'indicateur `quali_reached_q3` préserve l'information | PASS — mais 24 lignes sans aucune session de qualification (W2) |
| Déséquilibre des classes | `class_weight='balanced'` / `'balanced_subsample'` ; F1/ROC-AUC rapportés avec l'accuracy | PASS |
| Redondance grid vs quali_pos | corr = **0,920**, identiques sur 68,9 % des lignes — très redondants, conservés volontairement et discutés | WARNING (W9, mineur) |
| Évaluation équitable | `X_test`/`y_test` identiques, même spécification de préprocesseur, métriques depuis `predict`/`predict_proba` | PASS |
| Seuil | 0,5 par défaut pour tous les modèles — cohérent, non réglé (noté comme extension) | PASS |
| Traitement de `grid == 0` | **85 lignes (1,3 %) portent grid=0** — marqueur Ergast « pas de grille enregistrée »/voie des stands, numériquement *meilleur* que P1 | **WARNING (W1)** |
| Temps de qualification absolus | `q1_s/q2_s/q3_s` sont des temps de session bruts — Monaco ≈1:30 vs Monza ≈1:20 ; seul `quali_gap_pole` est normalisé par circuit | **WARNING (W3)** |
| Sémantique de `con_form5` | rolling(5) sur les lignes constructorId ≈ ~2,5 dernières courses (deux voitures par course), pas « 5 dernières courses » | **WARNING (W5)** |
| Position de saison précédente | désormais lue dans les classements officiels finaux (position à la dernière course de la saison) — plus d'approximation par points | PASS (corrigé) |
| Carrière pré-2010 exclue | `drv_races_before` ne compte que les courses 2010+ (ex. Hamilton affiche 285, carrière réelle 337) — cohérent dans la période d'étude mais l'« expérience » est relative à l'ère | **WARNING (W10)** |

---

## 5. Audit des résultats des modèles (sorties réelles)

Jeu de test : 2024, n=479, 72 podiums (15,0 %). Matrices de confusion = cellules entières exactes cohérentes avec les métriques rapportées (vérifiées arithmétiquement ; graines identiques).

| Modèle | Acc | Préc | Rapp | F1 | ROC-AUC | TN | FP | FN | TP |
|---|---|---|---|---|---|---|---|---|---|
| Régression Logistique | .8205 | .451 | .903 | .602 | .897 | 328 | 79 | 7 | 65 |
| Arbre de Décision (p=12) | .8539 | .509 | .764 | .611 | .878 | 354 | 53 | 17 | 55 |
| **Forêt Aléatoire (p=20)** | **.8664** | **.534** | .875 | **.663** | .925 | 352 | 55 | 9 | 63 |

**Constat interprétatif critique :** le classifieur trivial « toujours prédire non-podium » obtient **407/479 = 0,8497 d'accuracy**. L'accuracy de la RF (0,866) est donc supérieure au trivial mais reste proche ; seuls précision/rappel/F1/AUC différencient réellement les modèles. Le notebook rapporte ces métriques et la conclusion signale explicitement que l'accuracy est peu informative ici.

- FP (podium prédit, n'a pas lieu) : 55 pour la RF — pilotes « surmédiatisés » qui décrochent ; coût = faux espoir.
- FN (vrai podium manqué) : 9 pour la RF — remontées d'outsiders / courses chaotiques imprévisibles.
- Rappel 0,875 vs précision 0,534 : compromis défendable pour ce déséquilibre ; F1=0,663 est honnête, pas gonflé.
- Une seule saison de test → incertitude réelle des métriques (±~0,05 de F1 plausible) ; la validation n'a servi qu'à la recherche de profondeur — acceptable.

---

## 6. Audit de la présentation académique

| Contrôle | Statut |
|---|---|
| Explication Markdown avant chaque section majeure | PASS |
| Chaque graphique a titre/labels ; interprétations dans le texte environnant et la conclusion | PASS |
| Choix expliqués (pourquoi médiane, pourquoi one-hot, pourquoi chronologique) | PASS |
| La conclusion contient les vrais chiffres (modèles, F1, AUC, classement des variables) | PASS |
| `oral_defense_preparation.md` reflète l'implémentation | PASS (chiffres test = 72 podiums ; hyperparamètres = DT p=12, RF p=20) |
| `project_report.md` cohérent | PASS |

---

## 7. Faiblesses méthodologiques (priorisées)

1. **W1 — `grid == 0` (85 lignes) :** sémantiquement « inconnu/voie des stands », numériquement meilleur que la pole. Piste : `grid = grid.replace(0, np.nan)` avant imputation, avec indicateur `grid_missing` éventuel. Aucun podium parmi ces lignes.
2. **W6 — accuracy ≈ baseline :** l'avertissement est désormais explicite dans la conclusion et le rapport.
3. **W3 — temps de qualification absolus :** piste = écarts au plus rapide par session (comme `quali_gap_pole` mais pour Q1/Q2).
4. **W2 — 24 courses de pilote sans qualification :** piste = indicateur `has_quali` plutôt qu'imputation médiane silencieuse.
5. **W5 — `con_form5` :** fenêtre rolling(5) sur lignes constructeur ≈ 2,5 courses ; documenté.
6. **W9 — redondance grid/quali (0,92) :** acceptable pour les arbres ; discuté dans la section sélection.
7. **W10 — carrière pré-2010 exclue :** divulgué ; statistiques d'expérience relatives à la fenêtre d'étude.
8. **Saison de test unique :** reconnu ; métriques de validation rapportées en complément.

## 8. Synthèse des constats

| Domaine | Résultat |
|---|---|
| Jeu de données & comptes | PASS |
| ≥15 variables | PASS (44) |
| Définition de la cible | PASS (top-3 officiel, tous Finished) |
| Contrôle des fuites | PASS (recalculé indépendamment, correspondance exacte) |
| Provenance | PASS (source unique vérifiée ; extension légitimement inutile) |
| Découpage chronologique / isolation des pipelines | PASS |
| Traitement du déséquilibre | PASS |
| Classements officiels saison précédente | PASS (corrigé) |
| Points sprint exclus/documentés | PASS (fallback documenté) |
| `con_podium_rate` borné [0,1] | PASS (corrigé) |
| Qualité grid=0 | WARNING |
| Comparabilité des temps de qualification absolus | WARNING |
| Manque de qualifications (24 lignes) | WARNING |
| Sémantique con_form5 | WARNING |
| Redondance grid/quali | WARNING (mineur) |
| Portée de l'expérience pré-2010 | WARNING (divulgation) |
| Présentation accuracy≈baseline | WARNING (atténué par divulgation) |
| **Éléments FAIL** | **Aucun** — aucun constat ne invalide les résultats ; les warnings sont des questions de qualité/robustesse/divulgation |

**En résumé :** le projet est méthodologiquement sain et sans fuite. Les warnings sont réels mais n'invalident aucune conclusion ; les corrections demandées (classements officiels, points GP, `con_podium_rate`, description des modèles) ont été appliquées et vérifiées.
