## 2. Phase 1 — Acquisition et audit des données brutes

### 2.1 Sources de données et provenance

| Source | Rôle | Couverture utilisée | Accès |
|---|---|---|---|
| **Kaggle — Formula 1 World Championship (1950–2020)** de Rohan Rao | Principale (miroir CSV relationnel de la base F1 Ergast/Jolpica) | 1950–2024 (nous avons vérifié que les saisons au-delà de la plage du titre sont présentes dans cette version) | ZIP public du jeu de données, sans authentification |
| Jolpica-F1 / API Ergast (`api.jolpi.ca/ergast`) | Étudiée comme source d'extension | Inutile — la version Kaggle couvre déjà 2021–2024 | — |

> **Note de vérification.** Bien que le jeu de données s'intitule « 1950–2020 », la version téléchargée (build de janvier 2025) contient des courses et résultats jusqu'à la saison **2024**. Nous l'avons vérifié par programme (voir l'inventaire ci-dessous) au lieu de supposer la couverture. La source d'extension n'était donc **pas nécessaire** ; cela est documenté plutôt qu'ignoré silencieusement.

Les fichiers sont les **tables relationnelles originales** — et non une matrice de caractéristiques pré-jointe — de sorte que tout le nettoyage et l'ingénierie des variables sont un travail authentique sur des données brutes.
