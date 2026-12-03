## 3. Phase 2 — Construction du jeu de données d'apprentissage automatique

### 3.1 Jointure des tables relationnelles

Chaque observation = **un pilote dans un Grand Prix** (2010–2024). Nous fusionnons :

- `results` → résultat de course, grille, points, statut (définit aussi la cible)
- `races` → saison, manche, date, circuit
- `circuits`, `drivers`, `constructors`, `status` → attributs descriptifs
- `qualifying` → position et temps en qualification (connus *avant* la course)

Les lignes avec des arrivées non classées (`position = \N`, ex. abandons) sont **conservées** : un pilote qui abandonne ne peut pas monter sur le podium, et prédire cela fait partie de la tâche.
