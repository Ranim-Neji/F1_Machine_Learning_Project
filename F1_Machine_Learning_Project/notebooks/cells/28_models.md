## 7. Phase 6 — Modèles

Nous entraînons trois algorithmes de classification binaire, chacun dans un `Pipeline` complet (imputation → encodage → (normalisation) → estimateur) afin que le prétraitement soit **identique** pour les trois et ajusté uniquement sur l'entraînement :

| Algorithme | Rôle pédagogique | Points clés |
|---|---|---|
| **Logistic Regression** | Modèle linéaire de référence | `class_weight='balanced'`, `max_iter` augmenté, normalisation |
| **Decision Tree** | Interprétabilité, non-linéarités simples | Profondeur choisie par **F1 de validation** sur {3, 5, 8, 12, None} — jamais sur le test |
| **Random Forest** | Ensemble robuste, features non linéaires | Même grille de profondeurs, 200 arbres, `class_weight='balanced'` |

**Séparation des rôles des données (anti-fuite).** Le jeu de **test 2024 n'est jamais utilisé** pour choisir un modèle ni un hyperparamètre : (1) chaque profondeur d'arbre est d'abord notée par F1 sur la **validation** ; (2) le meilleur hyperparamètre par algorithme est retenu ; (3) le **modèle gagnant est choisi par le F1 de validation uniquement** ; (4) le test 2024 sert ensuite uniquement au rapport final. Les trois algorithmes gardent exactement le même pipeline, les mêmes poids de classes et la même fraction de test — la comparaison est équitable.
