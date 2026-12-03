# Projet d'Apprentissage Automatique Supervisé — Prédiction du podium en Formule 1 (2010–2024)

Prédit si un pilote F1 termine sur le podium en n'utilisant que des informations pré-course.
Construit à partir de la base relationnelle F1 originale — 6 436 observations pilote×course,
41 variables numériques + 3 catégorielles, 3 modèles, évaluation chronologique sur 2024.

## Structure

```
F1_Machine_Learning_Project/
├── data/
│   ├── raw/kaggle/            # 14 CSV originaux (non modifiés)
│   └── processed/             # ml_dataset_2010_2024.csv
├── notebooks/
│   ├── F1_Supervised_Machine_Learning_2010_2024.ipynb   # notebook exécuté
│   └── cells/                 # sources du notebook (fragments *.md / *.py)
├── reports/
│   ├── raw_data_audit.xlsx    # audit des données brutes
│   ├── data_dictionary.md     # documentation des colonnes
│   ├── data_manifest.md       # provenance des sources
│   ├── oral_defense_preparation.md
│   ├── project_report.md
│   ├── model_comparison.csv
│   └── validation_checklist.csv
├── figures/                   # 12 graphiques générés
├── scripts/assemble_notebook.py
├── requirements.txt
└── README.md
```

## Installation

```bash
pip install -r requirements.txt
```

Python 3.10+ (64 bits recommandé — scikit-learn ne publie pas de wheels 32 bits).

## Exécution

### Option A — Google Colab (le plus simple)

1. Téléversez le dossier `F1_Machine_Learning_Project` complet (ou exécutez simplement le notebook —
   la cellule de configuration télécharge automatiquement le jeu de données Kaggle de ~6,6 Mo dans `./data/raw/kaggle/`).
2. Ouvrez `notebooks/F1_Supervised_Machine_Learning_2010_2024.ipynb` et lancez **Run all**.
   Les figures et rapports sont écrits dans `./figures` et `./reports` relativement au runtime.

### Option B — Jupyter local

```bash
cd F1_Machine_Learning_Project
jupyter notebook notebooks/F1_Supervised_Machine_Learning_2010_2024.ipynb
```

Le notebook trouve automatiquement la racine du projet (fonctionne depuis la racine ou `notebooks/`).
Si les CSV bruts manquent, il les télécharge depuis l'endpoint Kaggle public —
aucune clé API requise (la cellule envoie un User-Agent `kaggle-api`, exigé par Kaggle).

### Reconstruire le notebook depuis les sources

Les fragments de cellules sont dans `notebooks/cells/` (`*.md` = markdown, `*.py` = code,
exécutés dans l'ordre alphabétique des noms). Après modification :

```bash
python scripts/assemble_notebook.py
jupyter nbconvert --to notebook --execute --inplace \
  notebooks/F1_Supervised_Machine_Learning_2010_2024.ipynb
```

## Sources de données

- **Principale :** Kaggle — *Formula 1 World Championship (1950–2020)* de Rohan Rao.
  Vérifié : contient les saisons jusqu'à **2024** (le titre est obsolète).
- **Extension étudiée :** f1db / API Jolpica-F1 — non requise.
- Provenance complète : `reports/data_manifest.md`.

## Résultats clés

| Modèle | F1 | ROC-AUC |
|---|---|---|
| Régression Logistique | 0.602 | 0.897 |
| Arbre de Décision | 0.611 | 0.878 |
| Forêt Aléatoire | **0.663** | 0.925 |

Prédicteur principal : **position en qualification**, puis écart au pole et grille.
Détails : `reports/project_report.md`, `reports/oral_defense_preparation.md`.
