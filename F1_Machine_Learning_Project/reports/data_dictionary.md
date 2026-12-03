# Dictionnaire des données — Projet de prédiction du podium F1

## Données brutes (`data/raw/kaggle/`)

Source : **Formula 1 World Championship (1950–2020)** de Rohan Rao, Kaggle.
Téléchargé : build de janvier 2025, récupéré le 2026-12-03 via
`https://www.kaggle.com/api/v1/datasets/download/rohanrao/formula-1-world-championship-1950-2020`
Téléchargement public, sans authentification. Fichiers = CSV relationnels de type Ergast **non modifiés**.
Note : malgré le titre, cette version contient des données jusqu'à la saison **2024** (vérifié).

Ergast utilise la chaîne littérale `\N` pour les valeurs manquantes ; nous la convertissons en `NaN` au chargement.

| Fichier | Lignes | Colonnes clés | Notes |
|---|---|---|---|
| circuits.csv | 77 | circuitId, circuitRef, name, location, country, lat, lng, alt | `alt` = altitude (m) |
| constructors.csv | 212 | constructorId, constructorRef, name, nationality, url | |
| drivers.csv | 861 | driverId, driverRef, number, code, forename, surname, dob, nationality | |
| races.csv | 1125 | raceId, year, round, circuitId, name, date, dates fp*/quali/sprint | `date` = date de course |
| results.csv | 26759 | resultId, raceId, driverId, constructorId, grid, position, positionOrder, points, laps, time, milliseconds, fastestLap*, statusId | `position` = position d'arrivée ou `\N` ; `positionOrder` = ordre de classification officiel |
| qualifying.csv | 10494 | qualifyId, raceId, driverId, position, q1, q2, q3 | temps `m:ss.mmm` ; q2/q3 manquants si éliminé avant |
| lap_times.csv | 589081 | raceId, driverId, lap, position, time, milliseconds | **non utilisé comme variable** (info post-course) |
| pit_stops.csv | 11371 | raceId, driverId, stop, lap, time, duration, milliseconds | non utilisé |
| driver_standings.csv | 34863 | raceId, driverId, points, position, wins | classements par manche |
| constructor_standings.csv | 13391 | raceId, constructorId, points, position, wins | |
| constructor_results.csv | 12625 | raceId, constructorId, points, status | |
| status.csv | 139 | statusId, status | Finished, +1 Lap, Engine, etc. |
| seasons.csv | 75 | year, url | |
| sprint_results.csv | 360 | comme results.csv | courses sprint 2021+ ; non utilisé |

## Jeu de données ML traité (`data/processed/ml_dataset_2010_2024.csv`)

Une ligne par **pilote × Grand Prix**, saisons 2010–2024 : **6 436 lignes**.
305 courses, 80 pilotes, 23 constructeurs, 35 circuits. Taux de podium ≈ 14,2 %.

### Identifiants / métadonnées
`raceId, resultId, driverId, constructorId, circuitId, year, race_date, name (GP),
circuit, country, driverRef, surname, constructor`

### Cible
`podium` — 1 si `positionOrder <= 3` (classification officielle top-3), sinon 0.

### Variables explicatives (41 numériques, avant encodage)

**Qualification / grille (pré-course) :**
`grid`, `round`, `quali_pos`, `q1_s`, `q2_s`, `q3_s` (secondes),
`quali_gap_pole` (q3 − q3 le plus rapide de la course), `grid_quali_diff` (grid − quali_pos ;
non nul ⇒ pénalité de grille), `quali_reached_q3`, `circuit_alt` (m).

**Historique pilote (courses strictement antérieures) :**
`drv_races_before`, `drv_points_before`, `drv_podiums_before`, `drv_wins_before`,
`drv_dnf_before`, `drv_avg_finish`, `drv_podium_rate`, `drv_win_rate`,
`drv_dnf_rate`, `drv_points_avg`, `drv_form5` (moyenne des arrivées, 5 dernières courses),
`drv_circ_races_before`, `drv_circ_podiums`, `drv_circ_wins` (sur ce circuit),
`drv_season_gp_points`, `drv_season_races` (courses antérieures cette saison ;
**points de GP uniquement — points de sprint exclus**, voir note ci-dessous),
`driver_prev_season_pos` (**position finale officielle au championnat** de la saison
précédente, lue dans `driver_standings.csv` à la dernière course de cette saison).

**Historique constructeur** — calculé sur une **table au niveau course-constructeur** (une ligne par
constructeur et par Grand Prix ; points d'équipe = somme des deux voitures) de sorte que les variables
d'un pilote ne peuvent jamais inclure le résultat de sa coéquipière dans la même course. Les taux sont
par *course d'équipe* :
`con_races_before`, `con_points_before`, `con_podiums_before`, `con_wins_before`,
`con_dnf_before`, `con_avg_finish`, `con_podium_rate` (**part des courses d'équipe antérieures
avec ≥1 voiture sur le podium, bornée [0,1]**),
`con_win_rate`, `con_dnf_rate`, `con_points_avg` (pts/course d'équipe), `con_form5`
(moyenne de l'arrivée moyenne d'équipe, 5 courses d'équipe précédentes), `con_circ_wins`
(victoires d'équipe sur ce circuit avant), `con_season_gp_points` (points GP d'équipe
plus tôt cette saison, sprint exclu),
`constructor_prev_season_pos` (**position finale officielle d'équipe** de la saison
précédente, depuis `constructor_standings.csv`).

**Catégorielles (encodées one-hot) :** `driverId`, `constructorId`, `circuitId`.

### Contrôle des fuites
Chaque statistique `*_before`/expandante exclut la course courante (`cumsum − courant`
ou `cumcount`), n'utilise que des courses antérieures dans le même ordre chronologique, et
les variables de saison précédente n'utilisent que la saison *terminée* précédente.
