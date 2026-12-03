## 9. Phase 8 — Interprétabilité : quels facteurs comptent ?

Nous utilisons deux outils complémentaires sur le modèle **sélectionné par la validation** :

1. **Importance par permutation** (sur le jeu de test, notée par F1) : nous mélangeons aléatoirement une colonne d'entrée brute à la fois et mesurons la baisse de performance. Fonctionne sur les noms de colonnes bruts (`driverId`, `grid`, …) donc les résultats sont faciles à expliquer. Le mélange est fait *après* le pipeline, donc sans fuite de données par construction.
2. **Coefficients de la Régression Logistique** : chaque coefficient indique la direction et (sur des entrées standardisées) l'importance relative de la contribution d'une variable aux log-odds.

> Importance prédictive ≠ causalité. Une forte importance de `grid` signifie que la position de grille *prédit* les podiums, pas qu'elle les *cause*.
