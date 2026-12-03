## 5. Phase 4 — Prétraitement et sélection de variables

### Valeurs manquantes

- `q2_s`, `q3_s` sont **structurellement manquants** : un pilote éliminé en Q1 n'a pas de temps en Q2/Q3. Nous conservons le NaN (il est informatif — `quali_pos`/`quali_reached_q3` le capturent) et laissons le pipeline faire l'imputation.
- Les taux historiques sont indéfinis pour les pilotes/constructeurs sans course antérieure → NaN → imputation par la médiane.
- `quali_pos`/`grid` n'ont pratiquement aucune donnée manquante sur 2010–2024.

Nous utilisons donc une **imputation par médiane à l'intérieur d'un `Pipeline` scikit-learn ajusté uniquement sur les données d'entraînement** — jamais sur l'ensemble du jeu de données.

### Encodage et normalisation

- `driverId`, `constructorId`, `circuitId` → **encodage one-hot** (`handle_unknown='ignore'` pour que les pilotes 2024 inédits ne provoquent pas d'erreur).
- Variables numériques → imputation par médiane ; **normalisation standard** pour la Régression Logistique. Les arbres n'ont pas besoin de normalisation mais n'en sont pas affectés, nous réutilisons donc le même préprocesseur par simplicité et reproductibilité.
- Sélection de variables : nous conservons toutes les variables construites ; la redondance (ex. `grid`/`quali_pos`) est discutée via les corrélations et l'importance par permutation plutôt que par suppression manuelle, et les ensembles d'arbres gèrent bien les entrées corrélées.
