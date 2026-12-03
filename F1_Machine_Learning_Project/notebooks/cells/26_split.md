## 6. Phase 5 — Découpage chronologique entraînement / validation / test

Une répartition aléatoire laisserait fuir l'information future (ex. une course de 2015 pourrait être prédite à l'aide de motifs appris sur 2023). Nous simulons plutôt un déploiement réel :

| Découpage | Saisons | Lignes | Rôle |
|---|---|---|---|
| Entraînement | 2010–2021 | ~4 300 | ajuster modèles et prétraitement |
| Validation | 2022–2023 | ~1 000 | sélection légère d'hyperparamètres uniquement |
| Test | 2024 | ~500 | **évaluation finale, intouchée** |

Tout le prétraitement (imputation, normalisation, encodage) se trouve à l'intérieur d'objets `Pipeline`/`ColumnTransformer` qui sont ajustés (`fit`) **uniquement sur le sous-ensemble d'entraînement**.
