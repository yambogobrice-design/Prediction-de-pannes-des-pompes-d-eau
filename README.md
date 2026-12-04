# Sujet 1 : quels points d'eau sont en panne ?

IIAA752, Projet IA. Classification à 3 classes (fonctionnel, à réparer, hors service) sur les données *Pump it Up* (Tanzanie).

## Installation

Python 3.11 ou plus récent. Sous Windows, depuis la racine du projet :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Lancer le prototype

```bash
streamlit run app/app.py
```

L'application s'ouvre dans le navigateur. Elle utilise le meilleur modèle (forêt aléatoire pondérée) et 2 000 points de la validation (`data/points_demo.csv`). Pages, dans la barre latérale :

- **Prise en main** : à quoi sert l'application, comment la configurer et lire les résultats.
- **Un point d'eau** : on choisit un point, on modifie ses caractéristiques, on voit l'état prédit et ses probabilités.
- **Tournée d'un district** : les points d'un district classés par risque de panne, comparés à une tournée au hasard, exportables en CSV.
- **Documentation** : modèle, scores, variables importantes, données, limites et glossaire.

Le **mode guide** (interrupteur dans la barre latérale) affiche des bulles d'aide sur chaque page. Le thème est réglé dans `.streamlit/config.toml`.

Ni les données brutes ni les notebooks ne sont nécessaires pour cette commande.

## Prédire en ligne de commande

```bash
python src/predict.py --exemple data/exemple.json
```

Utilise l'arbre de décision sur 10 variables (notebook 03). Pour ce fichier d'exemple, réponse attendue : hors service, probabilité 0,998.

## Données

Les données brutes ne sont pas dans Git. Voir `data/README.md` : il faut copier les deux CSV dans `data/raw/`.

## Refaire l'entraînement

Il faut les données ci-dessus. Ouvrir chaque notebook avec le Python du `.venv`, puis exécuter toutes les cellules, dans cet ordre :

1. `notebooks/02_livrable2_donnees.ipynb` : nettoyage et découpage dans `data/livrable2/`.
2. `notebooks/03_livrable3_baseline.ipynb` : baselines, modèles dans `outputs/livrable3/`, analyse de 10 erreurs.
3. `notebooks/04_livrable4_modeles.ipynb` : forêt aléatoire et gradient boosting, meilleur modèle dans `outputs/livrable4/`.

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

## Arborescence

```
data/        README (lien, version), exemple.json, points_demo.csv, livrable2/split.csv (découpage figé)
notebooks/   données, baselines, modèles
src/         predict.py (prédiction sur un exemple), points_demo.py (points du prototype)
app/         app.py (prototype Streamlit), commun.py, vues/ (une page par fichier)
.streamlit/  config.toml (thème du prototype)
docs/        note de cadrage, fiche de données
outputs/     livrable3/arbre_10var.joblib et livrable4/meilleur_modele.joblib ; le reste n'est pas versionné
experiments.csv   journal : une ligne par essai
```

## Règles

- Graine 42.
- Le jeu de test n'est utilisé qu'une seule fois, en S5.
