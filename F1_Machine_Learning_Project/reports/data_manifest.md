# Manifeste des données — enregistrement de provenance

| Élément | Valeur |
|---|---|
| Jeu de données principal | Formula 1 World Championship (1950–2020) — Rohan Rao, Kaggle |
| URL du jeu de données | https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020 |
| Point de téléchargement utilisé | https://www.kaggle.com/api/v1/datasets/download/rohanrao/formula-1-world-championship-1950-2020 |
| Date d'accès | 2026-12-03 |
| Méthode d'accès | Téléchargement HTTPS anonyme du ZIP public (nécessite un en-tête `User-Agent: kaggle-api/...` ; aucun identifiant, aucun jeton API) |
| Taille de l'archive | ZIP ~6,6 Mo, 14 fichiers CSV |
| Note de version | Build du jeu de données daté 2025-01-29 ; contient les saisons **1950–2024** malgré le titre « 1950–2020 » (vérifié par programme) |
| Source d'extension étudiée | f1db (github.com/f1db/f1db) et API Jolpica-F1/Ergast (api.jolpi.ca/ergast) — **inutile**, la version Kaggle couvre déjà 2021–2024 |
| Transformations | Aucune sur les fichiers bruts — CSV conservés octet par octet dans `data/raw/kaggle/` |
| Données dérivées | `data/processed/ml_dataset_2010_2024.csv` (construit dans le notebook, Phase 2) |

## Inventaire des fichiers bruts

Voir `reports/raw_data_audit.xlsx` (feuille `inventory`) pour les lignes/colonnes/doublons/manquants
de chaque fichier, et `reports/raw_data_audit.xlsx` (feuille `missing_values`) pour les comptes
de valeurs manquantes par colonne.
