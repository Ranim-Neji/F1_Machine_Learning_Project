# Préparation à la soutenance orale — Projet de machine learning

**Prédiction et analyse de la performance en course de Formule 1 par apprentissage automatique supervisé (2010–2024)**

---

## A. Présentation du projet (version 30 secondes)

> « Nous prédisons si un pilote F1 terminera sur le podium en n'utilisant que des informations disponibles **avant** la course. À partir de la base relationnelle F1 originale (14 tables CSV brutes, 1950–2024), nous avons construit une ligne par pilote et par Grand Prix pour 2010–2024 — 6 436 observations — avec 41 variables numériques + 3 catégorielles, dont des statistiques historiques expandantes par pilote et constructeur n'utilisant que des courses *antérieures* à la course courante. Nous avons découpé les données chronologiquement (entraînement 2010–2021, validation 2022–2023, test 2024), entraîné une Régression Logistique, un Arbre de Décision et une Forêt Aléatoire, et les avons évalués une seule fois sur la saison 2024 intouchée. La Forêt Aléatoire a été sélectionnée sur le F1 de validation et s'est aussi avérée la meilleure sur le test intouché (F1 = 0,66, ROC-AUC = 0,92). L'importance par permutation montre que **la position en qualification est de loin le prédicteur le plus fort**, suivie de l'écart au pole et de la grille ; l'historique pilote et constructeur ajoute un signal, mais l'essentiel est déjà capté par la qualification. »

Si on vous demande « pourquoi l'accuracy n'est pas la métrique principale ? » : les podiums ne représentent que ~14 % des observations, donc un modèle prédisant « pas de podium » pour tous obtiendrait quand même ~85 % d'accuracy. Précision/rappel/F1 et ROC-AUC mesurent ce qui compte vraiment.

---

## B. Explications du code — quoi, pourquoi, et ce qui se passe sans

### B.1 Configuration et acquisition des données (`03_setup.py`)

- **Quoi :** imports, chemins du projet, `ensure_raw_data()` qui télécharge le ZIP Kaggle si les CSV sont absents.
- **Pourquoi :** reproductibilité — le notebook s'exécute sur une machine neuve / Colab sans téléchargement manuel. L'en-tête `User-Agent: kaggle-api` est exigé par l'endpoint Kaggle.
- **Sans ça :** le notebook planterait sur `FileNotFoundError` pour quiconque n'a pas le dossier de données.

### B.2 Audit des données brutes (`05_audit.py`, `07_audit_detail.py`)

- **Quoi :** charge chaque CSV *sans* nettoyage — avec `na_values=[r"\N"]` pour que le marqueur de manquant littéral d'Ergast soit compté comme manquant — calcule lignes/colonnes/types/manquants/doublons/plages, sauvegarde `raw_data_audit.xlsx`. Les fichiers bruts ne sont jamais modifiés.
- **Pourquoi :** on ne peut pas prétraiter des données qu'on n'a pas comprises. L'audit a révélé par ex. que `position` contient le littéral `\N` pour les non-arrivées, que `q2`/`q3` sont structurellement manquants, et que le jeu de données couvre secrètement 2024.
- **Sans ça :** on pourrait fusionner des tables incompatibles ou traiter `\N` comme une vraie valeur.

### B.3 Contrôles d'intégrité (`09_integrity.py`)

- **Quoi :** vérifie les clés étrangères (`results.driverId → drivers.driverId`, etc.) et compte les orphelins.
- **Pourquoi :** des lignes orphelines silencieuses créeraient des variables NaN ou de mauvaises jointures ensuite.
- **Résultat :** 0 orphelin sur toutes les relations vérifiées → les jointures sont sûres.

### B.4 Construction de la table de base (`11_build.py`)

- **Quoi :** joint `results` avec `races` (2010–2024) en inner join, puis left-join drivers, constructors, circuits, status ; parse les dates ; convertit `position` en numérique ; définit `podium`, `win`, `dnf` ; fusionne qualifying et construit `quali_gap_pole`, `grid_quali_diff`, `quali_reached_q3`.
- **Pourquoi :** une unité d'observation cohérente ; cible et variables pré-course.
- **Détail clé :** `podium` utilise `positionOrder <= 3` (classification officielle), vérifié identique aux positions d'arrivée 1–3 sur cette période.

### B.5 Variables sans fuite (`13_features.py`)

- **Quoi :** statistiques expandantes par pilote, par paire (pilote, circuit), par saison écoulée, plus les rangs de saison précédente — toutes calculées en `cumsum(courant) − courant` ou `cumcount()` sur données triées chronologiquement.
- **Les variables constructeur sont calculées au niveau course-constructeur :** comme une équipe engage deux pilotes, on agrège d'abord les résultats de chaque constructeur en **une ligne par constructeur et par course** (points d'équipe = somme des deux voitures), on calcule les statistiques expandantes là, puis on refusionne — donc l'historique constructeur d'un pilote ne peut jamais contenir le résultat coéquipier de la même course. Un test de vérification prouve que les deux pilotes d'une équipe reçoivent des variables constructeur identiques sur les 3 217 courses-constructeur multi-voitures.
- **Position de saison précédente :** lue directement dans les **classements officiels finaux** (`driver_standings.csv` / `constructor_standings.csv`) à la dernière course de chaque saison, puis reportée à l'année suivante — pas de recalcul par points. Vérifié : correspondance 100 % avec les classements officiels 2023.
- **Pourquoi :** c'est *le* cœur méthodologique. Si on calculait « l'arrivée moyenne du pilote » sur tout le jeu, une course de 2010 « connaîtrait » les résultats 2024 du pilote → fuite de données → scores gonflés et irréalistes.
- **Sans le décalage `− courant` :** chaque variable contiendrait le résultat de la course elle-même → le modèle tricherait.
- **Contrôle ponctuel dans le notebook :** les `drv_season_gp_points` d'Hamilton valent 0 avant sa première course 2024 et progressent course par course — preuve que la course courante est exclue.
- **Points de saison :** `drv_season_gp_points`/`con_season_gp_points` ne comptent que les points des Grands Prix ; les points de sprint (`sprint_results.csv`, courses 2021+) sont explicitement exclus et documentés.

### B.6 Vérification (`15_verify.py`)

- **Quoi :** assert unicité de (raceId, driverId), cohérence de la cible (exactement 3 podiums par course), ≥15 variables, cohérence chronologique de `drv_races_before`, cohérence coéquipiers constructeur, recalcul indépendant de l'historique constructeur, contrôles ponctuels des rangs de saison précédente, puis sauvegarde du CSV traité.
- **Pourquoi :** garde-fous automatisés contre les bugs silencieux — mieux que l'inspection visuelle.

### B.7 EDA (`17`–`23`)

- **Quoi :** tables de vue d'ensemble, taux de podium par saison, meilleurs pilotes/constructeurs, boxplots grille/qualification, graphique des manquants, carte de chaleur des corrélations, corrélations variable–cible, analyses par quintiles.
- **Pourquoi :** l'EDA guide la sélection de variables et l'interprétation ; elle a *révélé* que la qualification domine et que les manquants Q2/Q3 sont structurels.

### B.8 Prétraitement (`25_preprocess.py`)

- **Quoi :** `ColumnTransformer` — imputation médiane + normalisation standard pour les numériques ; encodage one-hot pour `driverId/constructorId/circuitId` (`handle_unknown='ignore'`).
- **Pourquoi :** les arbres n'ont pas besoin de normalisation mais la LR si ; le one-hot est la façon honnête de représenter les identités ; `handle_unknown` évite les plantages pour les pilotes débutant en 2024.
- **Critique :** le transformateur est ajusté à l'intérieur du `Pipeline` de chaque modèle sur les **données d'entraînement uniquement** — les données de test n'influencent jamais les médianes d'imputation, les moyennes d'échelle ou les catégories d'encodage.

### B.9 Découpage chronologique (`27_split.py`)

- **Quoi :** entraînement 2010–2021 / validation 2022–2023 / test 2024, avec assertions.
- **Pourquoi :** simule la prédiction de courses *futures* — le scénario de déploiement réel. Un découpage aléatoire mélangerait les époques et laisserait fuir les motifs temporels.

### B.10 Modèles (`29_models.py`)

- **Quoi :** LR (`class_weight='balanced'`, max_iter=3000) ; DT avec `max_depth` choisi sur le F1 de validation uniquement ; RF (200 arbres, profondeur choisie sur validation, `balanced_subsample`). `clone(preprocessor)` donne à chaque pipeline une copie ajustée indépendante.
- **Pourquoi :** trois familles de modèles différentes = la comparaison requise ; la validation sert *uniquement* à la recherche de profondeur **et au choix du modèle gagnant** — le test n'est jamais utilisé pour la sélection ni le réglage.

### B.11 Évaluation (`31_eval.py`)

- **Quoi :** accuracy/précision/rappel/F1/ROC-AUC, matrices de confusion, courbes ROC — tout sur le test 2024 intouché.
- **Pourquoi :** une évaluation à métrique unique serait malhonnête sous déséquilibre.

### B.12 Interprétabilité (`33_interp.py`)

- **Quoi :** `permutation_importance` (10 répétitions, score F1) sur les noms de variables bruts + coefficients de la LR sur variables standardisées.
- **Pourquoi :** indique *quels facteurs pré-course* pilotent les prédictions — la deuxième question de recherche.

---

## C. Concepts de machine learning — explications en un paragraphe

- **Apprentissage supervisé :** apprendre une correspondance X→y à partir d'exemples étiquetés.
- **Classification / cible binaire :** prédire l'une de deux classes (podium / pas podium).
- **Variables et cible :** entrées vs l'étiquette (`podium`).
- **Entraînement/test :** ajuster sur l'entraînement, mesurer sur un test inédit — estime la performance réelle.
- **Surapprentissage :** mémoriser le bruit d'entraînement → bon score train, mauvais test. Notre recherche de profondeur DT sur la *validation* (pas le test) s'en protège ; les ensembles RF le réduisent.
- **Sous-apprentissage :** modèle trop simple → mauvais sur les deux. Un DT de profondeur 12 est un compromis biais/variance.
- **Fuite de données :** toute information dans les variables qui ne serait pas disponible au moment de la prédiction. Nos statistiques expandantes décalées sont la défense ; `lap_times`, `pit_stops`, `fastestLap`, `status`, `points`, `position` sont *entièrement exclus* des variables.
- **Imputation :** remplacer les valeurs manquantes — nous utilisons la médiane d'entraînement dans le pipeline.
- **Encodage :** convertir les catégories en nombres — one-hot pour les IDs.
- **Normalisation :** standardiser les plages numériques — nécessaire pour que les coefficients/la pénalité de la LR soient comparables.
- **Sélection de variables :** retirer les entrées redondantes/inutiles ; nous conservons les variables construites et laissons l'analyse d'importance + les ensembles gérer la corrélation, et nous *discutons* la multicolinéarité (`grid` vs `quali_pos`).
- **Régression Logistique :** modélise les log-odds comme fonction linéaire ; signe du coefficient = direction, magnitude (sur variables normalisées) ≈ force.
- **Arbre de Décision :** partitions gloutonnes récursives (ex. « quali_pos ≤ 3 ? ») jusqu'à des feuilles pures ; tendance au surapprentissage → nous plafonnons la profondeur.
- **Forêt Aléatoire :** bagging + sous-ensembles aléatoires de variables → arbres décorrélés votant ensemble ; variance plus faible, généralement le meilleur compromis biais/variance.
- **Matrice de confusion :** comptes TP/FP/FN/TN — la base de toutes les métriques.
- **Accuracy :** (TP+TN)/N — gonflée par la classe majoritaire ici.
- **Précision :** TP/(TP+FP) — « quand on dit podium, à quelle fréquence a-t-on raison ? »
- **Rappel :** TP/(TP+FN) — « des vrais podiums, combien détectés ? »
- **F1 :** 2PR/(P+R) — équilibre les deux.
- **ROC-AUC :** probabilité qu'un cas podium aléatoire score plus haut qu'un non-podium aléatoire ; 0,5 = aléatoire.
- **Déséquilibre des classes :** ~14 % de positifs → nous utilisons des poids de classes et F1/ROC-AUC plutôt que la seule accuracy.

---

## D. Questions possibles du professeur (avec réponses)

**Jeu de données**

1. *Pourquoi ce jeu de données ?* C'est la base relationnelle F1 publique de référence avec plus de 70 ans de résultats, qualifications, arrêts aux stands et classements sous forme relationnelle propre — idéale pour démontrer le workflow ML complet sur données brutes.
2. *Pourquoi pas un jeu de données ML prêt à l'emploi (ex. un features.csv) ?* Le sujet exige ≥15 variables explicatives construites à partir de données brutes ; utiliser une matrice pré-jointe masquerait exactement le travail évalué (jointures, ingénierie de variables, contrôle des fuites).
3. *Le jeu de données dit 1950–2020 mais vous avez utilisé 2024 — pourquoi ?* Nous avons vérifié par programme que ce build de janvier 2025 contient courses/résultats jusqu'en 2024 (1125 courses, année max 2024). Le titre est obsolète ; la couverture a été vérifiée, pas supposée. Nous avons aussi étudié f1db/Jolpica comme extension requise mais elle n'était pas nécessaire — documenté dans le manifeste.
4. *Combien d'observations et pourquoi l'unité pilote×course ?* 6 436 lignes = 305 courses × ~20 voitures. Une course produit ~20 prédictions simultanées, ce qui est la granularité naturelle pour « ce pilote sera-t-il sur le podium ? ».
5. *Des données que vous n'avez PAS utilisées ?* lap_times, pit_stops, instantanés driver/constructor_standings, constructor_results, sprint_results — surtout parce qu'il s'agit d'informations post-course (fuite) ou redondantes avec nos variables. Nous documentons ce choix.

**Variables / ingénierie**

6. *Combien de variables explicatives avant encodage ?* 41 numériques + 3 IDs catégorielles = 44 entrées (plus l'expansion one-hot). Bien au-dessus des 15 requises.
7. *Expliquez une variable construite.* `drv_podium_rate` = (podiums du pilote dans les courses *avant* celle-ci) / (courses du pilote avant celle-ci). Calculé en `cumsum(podium) − podium` sur `cumcount()`, sur données triées par date — donc la course courante ne peut jamais contribuer.
8. *Qu'est-ce que `quali_gap_pole` ?* Temps Q3 du pilote moins le Q3 le plus rapide de cette session — une mesure du rythme de qualification relatif au plateau, robuste entre circuits.
9. *Que capture `grid_quali_diff` ?* Grille moins position en qualification — les valeurs non nulles signalent des pénalités de grille (changement de moteur, départs voie des stands), c.-à-d. les cas où grille ≠ ordre de qualification.
10. *Pourquoi `circuit_alt` ?* L'altitude affecte les performances moteur/pneus ; c'est une info circuit statique disponible pré-course. (La *longueur* du circuit n'est pas dans les tables source — limite honnête.)
11. *Pourquoi one-hot pour pilote/constructeur/circuit plutôt que target encoding ?* Le one-hot est transparent et sans fuite ; le target encoding exigerait un calcul out-of-fold soigné pour éviter les fuites — bon sujet d'extension.
12. *Pourquoi garder `grid` et `quali_pos` s'ils sont corrélés ?* Ils mesurent des choses différentes (la grille inclut les pénalités) ; les ensembles d'arbres tolèrent la corrélation, et nous en *discutons* via la carte de chaleur plutôt que de supprimer des données silencieusement.

**Fuites**

13. *Définissez la fuite de données.* Utiliser à la prédiction une information qui n'existerait pas en réalité — ex. calculer les « points de saison du pilote » en incluant la course courante.
14. *Comment prouvez-vous qu'il n'y a pas de fuite ?* (a) Les variables ne sont construites que par statistiques expandantes décalées d'une course ; (b) les colonnes interdites (position, points, laps, fastestLap, status…) sont exclues de `X` par construction et assertées dans la cellule de vérification ; (c) le contrôle ponctuel montre que les points de saison = 0 avant la première course d'un pilote dans la saison ; (d) le découpage chronologique fait que les variables de test n'ont de toute façon accès qu'à l'historique ≤2023.
15. *`drv_form5` peut-il fuir ?* C'est `shift(1).rolling(5, min_periods=1)` — le shift garantit que la course courante est exclue ; la fenêtre = 5 courses précédentes uniquement, et les arrivées NaN (non classées) sont ignorées par la moyenne glissante.
15b. *Un constructeur a deux pilotes — l'« historique constructeur » de chacun n'inclut-il pas le résultat coéquipier de la même course ?* Ce serait une fuite, donc les variables constructeur sont calculées sur une table séparée avec **une ligne par constructeur et par course** (points d'équipe = deux voitures additionnées), puis refusionnées. Les deux pilotes reçoivent des variables d'équipe pré-course identiques — vérifié sur les 3 217 courses-constructeur multi-voitures, plus un recalcul indépendant de `con_points_before`/`con_races_before` depuis les résultats bruts.
16. *Et `driver_prev_season_pos` ?* C'est la **position finale officielle au championnat** du pilote la saison précédente, lue directement dans `driver_standings.csv` à la dernière course de cette saison — pas un rang de points recalculé. ~17,5 % de lignes en NaN (débutants/revenants ; 2010 utilise correctement les vrais classements 2009) → imputation médiane. Correspondance vérifiée à 100 % avec les classements officiels 2023.

**Valeurs manquantes / valeurs aberrantes**

17. *Comment traitez-vous les temps Q2/Q3 manquants ?* Ce sont des manquants **structurels** — le pilote a été éliminé à la session précédente. Nous conservons le NaN (l'absence est informative, captée par `quali_pos`/`quali_reached_q3`) et imputons les colonnes de *temps* par la médiane d'entraînement dans le pipeline. Nous ne supprimons PAS ces lignes — ce sont des observations légitimes.
18. *Pourquoi la médiane et pas la moyenne pour l'imputation ?* Robuste aux valeurs aberrantes (ex. un Q1 à 1:30 vs un plateau à 1:26).
19. *Avez-vous supprimé des valeurs aberrantes ?* Non — les valeurs extrêmes (abandons, courses chaotiques) sont de vrais événements sportifs, pas des erreurs. Nous les avons inspectées via les boxplots ; les supprimer biaiserait la tâche (prédire *tous* les résultats, y compris les échecs).
20. *Y a-t-il des doublons ?* L'audit compte les doublons exacts ; pilote×course est unique (asserté). Les participations répétées d'un pilote aux courses sont des observations répétées légitimes, pas des doublons.

**Découpage / prétraitement**

21. *Pourquoi un découpage chronologique plutôt qu'aléatoire ou stratifié ?* Le découpage aléatoire laisse fuir la structure temporelle (une course 2010 « prédite » avec des motifs 2024). Chronologique = prédiction future réaliste. Le stratifié préserverait le ratio de classes mais fuirait quand même le temps.
22. *Pourquoi 2024 seul comme test ?* C'est la saison complète la plus récente — l'extrapolation la plus dure et la plus réaliste ; ~479 lignes suffisent pour une première estimation tout en gardant 12 saisons pour l'entraînement.
23. *Pourquoi la validation est-elle seulement 2022–2023 ?* Assez de courses (~880 lignes) pour une recherche de profondeur peu profonde ; l'utiliser pour la *sélection* (pas juste le rapport) serait du réglage sur le test — nous l'évitons.
24. *Où se fait la normalisation et pourquoi seulement pour la LR ?* Dans `Pipeline` → `ColumnTransformer` → `StandardScaler`, ajusté sur l'entraînement uniquement. Les arbres sont invariants à l'échelle donc nous réutilisons le même préprocesseur par simplicité — sans effet pour eux.
25. *Que fait `handle_unknown='ignore'` ?* Un pilote qui débute en 2024 n'a pas de colonne one-hot issue de l'entraînement → ignorée plutôt que plantage.

**Modèles**

26. *Pourquoi ces trois algorithmes ?* C'est le trio canonique pour la classification binaire tabulaire : linéaire/interprétable (LR), apprenant non linéaire unique (DT), et ensemble (RF) — couvrant le spectre biais–variance requis par le sujet.
27. *Pourquoi `class_weight='balanced'` ?* Sans cela, les modèles peuvent atteindre une haute accuracy en ignorant la minorité de 14 %. Les poids équilibrés rendent les erreurs sur les podiums plus coûteuses.
28. *Comment la profondeur du DT a-t-elle été choisie ?* Recherche sur grille {3,5,8,12,None} notée par **F1 de validation** → profondeur 12 cette fois (F1 val 0,620) ; les arbres plus profonds surapprennent.
29. *Pourquoi la RF bat-elle le DT ?* Le bagging moyenne des centaines d'arbres décorrélés → variance plus faible ; profondeur 20 avec min_samples_leaf=5 garde les arbres honnêtes.
30. *Que signifie un coefficient de Régression Logistique ici ?* Sur variables standardisées, le coefficient ≈ variation des log-odds de podium pour 1 écart-type ; signe = direction. Ex. coefficient `grid` ≈ −0,86 → meilleure grille ⇒ meilleures chances de podium.
31. *Limites du modèle ?* La LR suppose des log-odds linéaires (rate les interactions comme « mauvaise voiture + super pilote ») ; le DT a une grande variance ; la RF est moins interprétable et demande beaucoup d'arbres.

**Évaluation / interprétation**

32. *Pourquoi l'accuracy est-elle trompeuse ici ?* ~86 % des lignes sont non-podium ; toujours prédire « non » donne 0,85 d'accuracy sans aucune compétence.
33. *Interprétez la matrice de confusion en termes F1.* FP = podium prédit, n'a pas eu lieu (pilote surestimé qui décroche / mauvaise course) ; FN = vrai podium manqué (ex. course chaotique, remontée midfield).
34. *La RF a rappel ~0,88 mais précision ~0,53 — c'est bien ou mal ?* Pour cette tâche c'est un compromis raisonnable : on détecte la plupart des podiums mais on signale quelques fausses alertes. « Bien » dépend du coût de chaque erreur — point de discussion valable.
34b. *Comment le « meilleur » modèle a-t-il été choisi — sur le test ?* Non. Les profondeurs ont été réglées sur le F1 de validation, puis le **F1 de validation** des trois finalistes a décidé du gagnant (RF 0,665 > DT 0,620 > LR 0,609). Le test 2024 n'a servi qu'au rapport final. (La RF gagne aussi sur le test — mais cela n'a joué aucun rôle dans le choix.)
35. *Pourquoi ROC-AUC ~0,92 alors que F1 n'est que ~0,66 ?* L'AUC mesure la qualité de *classement* sur tous les seuils ; le F1 utilise le seuil par défaut 0,5 sur un problème déséquilibré — beaucoup de cas limites sont près du seuil. On pourrait régler le seuil (exercice de modification suggéré).
36. *Quelles variables comptent le plus ?* Importance par permutation : `quali_pos` (≈0,11 de baisse de F1), `grid` (≈0,09), `quali_gap_pole` (≈0,04) dominent ; les variables historiques/circuit ajoutent des gains plus faibles ; les one-hot pilote/constructeur contribuent via l'identité. La qualification est le signal pré-course unique le plus fort.
37. *La position de grille est-elle causale ?* Non — c'est un *proxy* : les voitures rapides se qualifient bien ET montent sur le podium. Corrélation ≠ causalité ; on dit « prédictif », pas « causal ».
38. *Pourquoi les variables historiques montrent-elles une faible importance par permutation ?* Leur signal est en grande partie redondant avec la performance en qualification + l'identité pilote/constructeur ; elles sont aussi très corrélées entre elles (points/podiums/victoires), donc l'importance est *partagée*.
39. *Pourriez-vous améliorer le modèle ?* Variables d'historique temps au tour/arrêts aux stands, données pneus/météo, réglage du seuil, calibrage, gradient boosting — toutes des extensions valables que nous listons.

**Limites**

40. *Plus grande limite ?* Petit jeu de test (~479 lignes, 72 podiums) → larges intervalles de confiance ; et l'aléa inhérent des courses plafonne la performance atteignable.
41. *2010–2024 mélange-t-il trop d'ères ?* Oui — les réglementations V8 vs hybride changent radicalement les performances ; une analyse par ère serait une bonne extension.
42. *Et si un pilote change de constructeur en cours de carrière ?* Les variables sont par driverId/constructorId séparément — géré naturellement ; les one-hot d'identité ne captent l'appariement spécifique qu'implicitement.
43. *Pourquoi pas prédire la position d'arrivée (régression) ?* Le sujet demande une classification binaire podium ; la régression sur la position aurait les mêmes problèmes de fuite plus une gestion délicate des abandons.
44. *Le modèle est-il déployable pour les paris/la stratégie ?* C'est un exercice de recherche ; les probabilités ne sont pas calibrées et la période de test est une saison — un déploiement réel exigerait calibrage et validation continue.

---

## E. Exercices pratiques de modification (avec résultats attendus)

1. **Changer la `max_depth` du DT à 8** → F1 de validation baisse (~0,62 vs 0,66 pour la RF) : les arbres plus profonds surapprennent les 5 077 lignes d'entraînement.
2. **Retirer `quali_pos`, `q1_s`, `q2_s`, `q3_s`, `quali_gap_pole`** → le F1 de test chute fortement (importance par permutation ≈ 0,10 pour `quali_pos` seule) ; prouve que la qualification domine.
3. **Retirer toutes les variables d'historique `drv_*`** → légère baisse de F1 ; montre que les statistiques historiques ajoutent une valeur modeste au-delà de l'identité + qualification.
4. **Changer la période de test à 2023** (modifier les masques : val 2022, test 2023) → les métriques bougent de quelques points ; démontre l'instabilité temporelle des estimations.
5. **Baisser le seuil de décision à 0,3** (`predict_proba > 0,3`) → le rappel monte, la précision baisse ; illustre le compromis précision/rappel (le rappel RF est déjà 0,88 → le coût FN est faible, le coût FP monte).
6. **Entraîner la LR sans `StandardScaler`** → les coefficients deviennent incomparables en magnitude et la convergence peut souffrir (avertissements `max_iter`) ; prédictions similaires mais l'interprétation casse.
7. **Remplacer `class_weight='balanced'` par None** → le rappel sur les podiums baisse ; l'accuracy peut même légèrement monter alors que le F1 baisse — le piège classique du déséquilibre.
8. **Ajouter `laps` (distance couverte) comme variable** → **c'est une fuite** (les tours ne sont connus qu'après la course) ; le F1 de test paraîtrait excellent mais le modèle est invalide — illustration parfaite de pourquoi la liste des colonnes interdites compte.
9. **Calculer `drv_avg_finish` en incluant la course courante** (retirer le décalage `− courant`) → métriques de test gonflées = fuite ; la cellule de contrôle ponctuel (points de saison = 0 pré-course) échouerait.
10. **Remplacer l'OneHotEncoder par un encodage ordinal de `driverId`** → ordre arbitraire imposé aux catégories ; attendre des résultats similaires ou pires et une interprétabilité dégradée.
11. **N'utiliser que les données 2019–2024** → moins de lignes (~2 500) mais un échantillon mono-ère plus propre ; attendre des importances de variables légèrement différentes (performances ère hybride).
12. **Ajouter `driver_standings.position` après chaque manche comme variable** → vérifier qu'elle est calculée *avant* la course (c.-à-d. classements après la manche précédente) — une variable pré-course subtile mais légitime ; belle discussion sur « ce qui compte comme pré-course ».
