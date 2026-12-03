## 8. Phase 7 — Évaluation sur le jeu de test 2024 intouché

Métriques (expliquées pour la soutenance orale) :

- **Accuracy** — part de prédictions correctes ; trompeuse sous déséquilibre des classes.
- **Precision** — parmi les pilotes que nous *prédissons* sur le podium, combien y arrivent réellement.
- **Recall** — parmi les pilotes qui *arrivent réellement* sur le podium, combien nous avons détectés.
- **F1** — moyenne harmonique de la précision et du rappel ; équilibre les deux types d'erreur.
- **ROC-AUC** — probabilité qu'une arrivée sur le podium aléatoire soit classée au-dessus d'un non-podium aléatoire.

En termes F1 : un **faux positif** = prédire un podium qui n'a pas lieu (ex. engouement autour d'un pilote qui décroche) ; un **faux négatif** = manquer un vrai podium (ex. la remontée d'un outsider).
