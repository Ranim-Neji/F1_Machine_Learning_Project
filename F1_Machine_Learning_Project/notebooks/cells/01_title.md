# Prédiction et analyse de la performance en course de Formule 1 par apprentissage automatique supervisé (2010–2024)

**Projet de cours — Apprentissage automatique supervisé (Licence 3)**

---

## Question de recherche

> **Peut-on prédire si un pilote de Formule 1 terminera sur le podium d'un Grand Prix en n'utilisant que des informations disponibles *avant* le départ de la course ?**

- **Unité d'observation :** un pilote participant à un Grand Prix.
- **Période :** saisons 2010–2024.
- **Cible :** `podium = 1` si le pilote est classé dans les trois premiers, `0` sinon.

## Ce que fait ce notebook

1. **Acquisition et audit des données brutes** — les fichiers CSV relationnels originaux du jeu de données *Formula 1 World Championship (1950–2020+)* de Rohan Rao (Kaggle), dont nous avons vérifié qu'il couvre les saisons jusqu'en 2024.
2. **Exploration de la qualité des données** — valeurs manquantes, doublons, intégrité des clés étrangères, relations entre tables.
3. **Construction d'un jeu de données ML unifié** — une ligne par pilote et par course, avec des **variables historiques sans fuite de données** (uniquement des informations disponibles avant la course).
4. **Analyse exploratoire des données (EDA)** — distributions, corrélations, relations avec la cible.
5. **Prétraitement** — traitement des valeurs manquantes, encodage des variables catégorielles, normalisation, découpage chronologique entraînement/validation/test.
6. **Entraînement et évaluation de trois algorithmes** — Régression Logistique, Arbre de Décision, Forêt Aléatoire.
7. **Interprétation des résultats** — quels facteurs comptent le plus pour la prédiction du podium, et pourquoi.

> **À exécuter depuis la racine du projet** (`F1_Machine_Learning_Project/`). Si les CSV bruts sont absents, la cellule de configuration les télécharge automatiquement depuis l'URL publique du jeu de données Kaggle.
