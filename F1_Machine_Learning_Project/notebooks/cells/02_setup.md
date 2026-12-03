## 1. Configuration, chemins et acquisition des données

Nous importons les bibliothèques et définissons la structure du projet. `BASE_DIR` est le répertoire depuis lequel le notebook est exécuté — **exécutez-le depuis la racine du projet**. Si les fichiers CSV bruts ne sont pas présents, `ensure_raw_data()` télécharge le ZIP public du jeu de données Kaggle et l'extrait dans `data/raw/kaggle/` (aucun identifiant requis — vérifié lors de ce projet).
