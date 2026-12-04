# Sujet 1 : quels points d'eau sont en panne ?

IIAA752, Projet IA. Classification à 3 classes (fonctionnel, à réparer, hors service) sur les données *Pump it Up* (Tanzanie). Le modèle retenu est une forêt aléatoire pondérée, embarquée dans un prototype web qui planifie des tournées de maintenance.

## Sommaire

- [Installation](#installation)
- [Démarrage rapide](#démarrage-rapide)
- [L'interface web](#linterface-web)
- [API du serveur](#api-du-serveur)
- [Prédire en ligne de commande](#prédire-en-ligne-de-commande)
- [Données](#données)
- [Refaire l'entraînement](#refaire-lentraînement)
- [Résultats attendus (validation)](#résultats-attendus-validation)
- [Résultat final (test)](#résultat-final-test-mesuré-une-seule-fois)
- [Documentation](#documentation)
- [Arborescence](#arborescence)
- [Règles du projet](#règles-du-projet)

## Installation

Prérequis : Python 3.11 ou plus récent. Sous Windows, depuis la racine du projet :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Sous Linux/macOS : `python -m venv .venv`, `source .venv/bin/activate`, puis `pip install -r requirements.txt`.

## Démarrage rapide

```bash
python app/serveur.py
```

Puis ouvrir http://127.0.0.1:8000 dans un navigateur (arrêt : `Ctrl+C` dans le terminal).

## L'interface web

L'outil utilise le meilleur modèle (forêt aléatoire pondérée) et 2 000 points de la validation (`data/points_demo.csv`). Écrans :

- **Accueil** : à quoi sert l'outil et le modèle en bref.
- **Planifier une tournée** : les points d'un district classés par risque de panne, comparés à une tournée au hasard, exportables en CSV.
- **Évaluer un point d'eau** : l'état estimé d'un point, et son évolution quand on modifie ses caractéristiques.
- **Méthode et limites** : modèle, comparaison des modèles, variables déterminantes, données, limites et glossaire.
- **Guide d'utilisation** : installation, lancement et lecture des résultats.

Le **mode aide** (en haut à droite) affiche des explications sur chaque écran.

Ni les données brutes, ni les notebooks, ni Node.js ne sont nécessaires : l'interface compilée est fournie dans `app/interface/dist`. Pour modifier l'interface, il faut Node.js : dans `app/interface`, `npm install` puis `npm run build`.

## API du serveur

Le serveur FastAPI expose en plus de l'interface :

| Route | Description |
|---|---|
| `GET /api/meta` | régions, districts, options et indicateurs du modèle retenu |
| `GET /api/tournee?region=&district=&visites=5` | liste des points d'un district classés par risque, avec comparaison au hasard |
| `GET /api/tournee.csv?region=&district=&visites=5` | la même liste exportée en CSV (Excel en français) |
| `GET /api/points?region=&district=` | identifiants des points d'un district |
| `GET /api/point/{id}` | caractéristiques d'un point d'eau |
| `POST /api/prediction` | probabilités des trois états pour un point, après modification de caractéristiques |

## Prédire en ligne de commande

```bash
python src/predict.py --exemple data/exemple.json
```

Utilise le modèle retenu (forêt aléatoire pondérée, notebook 04) sur les 27 variables d'un point d'eau de la validation. Pour ce fichier d'exemple, réponse attendue : hors service, probabilité 0,931. Le script signale les valeurs jamais vues à l'entraînement.

## Données

Les données brutes ne sont pas dans Git. Voir `data/README.md` : il faut copier les deux CSV dans `data/raw/`. Elles ne sont nécessaires que pour refaire l'entraînement ; le prototype fonctionne sans.

## Refaire l'entraînement

Il faut les données ci-dessus. Ouvrir chaque notebook avec le Python du `.venv`, puis exécuter toutes les cellules, dans cet ordre :

1. `notebooks/02_livrable2_donnees.ipynb` : nettoyage et découpage dans `data/livrable2/`.
2. `notebooks/03_livrable3_baseline.ipynb` : baselines, modèles dans `outputs/livrable3/`, analyse de 10 erreurs.
3. `notebooks/04_livrable4_modeles.ipynb` : forêt aléatoire et gradient boosting, meilleur modèle dans `outputs/livrable4/`.
4. `notebooks/05_livrable5_test.ipynb` : évaluation unique sur le test, matrices de confusion, erreurs par région, figures du rapport dans `docs/rapport/figures/`.

Puis, pour régénérer les points du prototype :

```bash
python src/points_demo.py
```

Chaque notebook ajoute ses résultats au journal `experiments.csv`.

## Résultats attendus (validation)

| Modèle | Exactitude | Rappel « à réparer » | F1 macro |
|---|---|---|---|
| majoritaire | 0,543 | 0,000 | 0,235 |
| logistique_10var | 0,732 | 0,037 | 0,519 |
| arbre_10var | 0,736 | 0,088 | 0,545 |
| foret | 0,805 | 0,251 | 0,671 |
| **foret_ponderee (retenu)** | **0,774** | **0,576** | **0,685** |
| boosting | 0,804 | 0,313 | 0,687 |
| boosting_pondere | 0,725 | 0,687 | 0,647 |

Modèle retenu : le seul qui atteint le critère de la note de cadrage (exactitude ≥ 0,75 et rappel « à réparer » ≥ 0,40).

## Résultat final (test, mesuré une seule fois)

| Modèle | Exactitude | Rappel « à réparer » | Précision « à réparer » | F1 macro |
|---|---|---|---|---|
| foret_ponderee | 0,773 | 0,572 | 0,359 | 0,684 |

Avec 5 visites par district, la liste du modèle trouve 561 pannes dans 121 districts, contre 288 attendues au hasard (notebook 05).

## Documentation

- `docs/rapport/rapport.pdf` : rapport final (source `rapport.tex`, figures dans `figures/`).
- `docs/cadrage/note_de_cadrage.pdf` : objectifs et critères de réussite.
- `docs/fiche_donnees/fiche_donnees.pdf` : description des données.

## Arborescence

```
data/        README (lien, version), exemple.json, points_demo.csv, livrable2/split.csv (découpage figé)
notebooks/   données, baselines, modèles, évaluation finale sur le test
src/         predict.py (prédiction sur un exemple), points_demo.py (points du prototype)
app/         serveur.py (FastAPI : modèle et API), libelles.py, interface/ (React ; dist/ = version compilée)
docs/        note de cadrage, fiche de données, rapport
outputs/     livrable3/arbre_10var.joblib et livrable4/meilleur_modele.joblib ; le reste n'est pas versionné
experiments.csv   journal : une ligne par essai
```

## Règles du projet

- Graine 42.
- Le jeu de test n'est utilisé qu'une seule fois, en S5.
- Les résultats de chaque notebook sont consignés dans `experiments.csv`.
