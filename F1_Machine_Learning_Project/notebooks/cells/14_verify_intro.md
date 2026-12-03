## 3.3 Vérification du jeu de données

Avant toute modélisation, nous vérifions de manière programmatique les exigences critiques :

1. une ligne par pilote et par course ;
2. définition de la cible ;
3. **≥ 15 variables explicatives avant encodage** ;
4. cohérence chronologique des variables (ex. `drv_races_before` égale au nombre de courses antérieures du pilote) ;
5. absence de fuite — aucune colonne de variable n'est dérivée du résultat de la course courante.
