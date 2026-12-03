## 10. Conclusion

### Ce que nous avons fait

Nous avons construit un jeu de données de prédiction de podium à partir des **tables relationnelles F1 originales** (et non d'une matrice ML toute faite), couvrant **2010–2024**, une ligne par pilote et par Grand Prix (**6 436 observations, 305 courses**), avec **41 variables numériques + 3 catégorielles** — données de session/qualification plus statistiques historiques expandantes sans fuite. Les statistiques constructeur sont calculées au **niveau course-constructeur** (résultats d'équipe agrégés par course avant expansion), les points saisonniers ne comptent que les **points des Grands Prix** (points de sprint exclus et documentés), et les variables de saison précédente utilisent les **classements officiels finaux** de la saison antérieure.

Nous avons entraîné une **Régression Logistique, un Arbre de Décision et une Forêt Aléatoire** selon un découpage chronologique strict (entraînement 2010–2021 = 5 077 lignes, validation 2022–2023 = 880 lignes, test 2024 = 479 lignes), géré le déséquilibre des classes par des poids de classes, et évalué une seule fois sur la saison 2024 intouchée. **Les hyperparamètres *et* le modèle gagnant ont été sélectionnés sur la performance de validation uniquement** — le jeu de test n'a servi qu'au rapport final.

### Résultats

**F1 de validation (sélection du modèle) :** LR 0,609 · DT 0,620 (profondeur 12) · **RF 0,665 (profondeur 20) → Forêt Aléatoire sélectionnée.**

**Jeu de test 2024 intouché :**

| Modèle | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Régression Logistique | 0,821 | 0,451 | 0,903 | 0,602 | 0,897 |
| Arbre de Décision (p=12) | 0,854 | 0,509 | 0,764 | 0,611 | 0,878 |
| **Forêt Aléatoire (p=20)** | **0,866** | **0,534** | 0,875 | **0,663** | **0,925** |

Le modèle choisi par la validation (Forêt Aléatoire) est aussi le meilleur sur le test — la sélection n'a pas été influencée par les résultats du test.

> **Avertissement sur l'accuracy :** prédire toujours « non-podium » donne déjà ~0,85 sur ce jeu de test — l'accuracy est presque sans information sous 15 % de déséquilibre de classes. Précision/rappel/F1/AUC sont les métriques pertinentes : la RF détecte 87,5 % des vrais podiums (63/72) avec ~53 % de précision sur ses prédictions de podium.

### Quels facteurs pilotent la prédiction ?

L'importance par permutation sur le jeu de test est dominée par la **performance pré-course** : `quali_pos`, `grid` et `quali_gap_pole` ; toutes les variables historiques apportent des signaux plus faibles et partagés. En d'autres termes : **la performance en qualification est le prédicteur pré-course le plus fort d'un podium**, la force pilote/constructeur la modulant.

### Limites (évaluation honnête)

- Seulement 479 observations de test (72 événements podium) → les métriques portent une large incertitude.
- L'information pré-course est intrinsèquement limitée : abandons, collisions, pannes et incidents du premier tour sont en partie aléatoires.
- Les identités one-hot pilote/constructeur reflètent l'ère 2010–2024 et peuvent ne pas se transposer à de nouvelles réglementations ou compositions.
- Les temps Q2/Q3 manquants pour les pilotes arrières réduisent l'information là où la prédiction est la plus difficile ; 24 courses de pilote n'ont aucune session de qualification (imputées par médiane).
- 85 lignes portent `grid = 0` (marqueur Ergast « pas de grille enregistrée ») — conservé comme valeur distincte, jamais podium.
- Les points saisonniers excluent les points de sprint (documenté) ; les week-ends sprint ne concernent que ~18 courses sur 305.
- ~17,5 % des lignes n'ont pas de classement de saison précédente (débutants/revenants) → imputation par médiane.
- La période mélange plusieurs ères réglementaires (V8 → hybride), donc les statistiques « historiques » combinent des contextes compétitifs différents.
- L'importance prédictive n'est **pas causale**.

### Pistes d'extension

Historique des temps au tour et des arrêts aux stands (tables déjà présentes dans `data/raw`), gommes, météo, résultats des courses sprint comme variables supplémentaires, modélisation de survie des abandons, calibrage des probabilités, réglage du seuil, et explications de type SHAP.

*Un document détaillé de préparation à la soutenance orale (parcours du code, 40+ Q/R, exercices de modification) est fourni dans `reports/oral_defense_preparation.md`.*
