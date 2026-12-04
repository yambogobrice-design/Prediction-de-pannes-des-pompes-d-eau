"""Crée data/points_demo.csv : 2 000 points tirés de la validation, pour le prototype.

Exemple (depuis la racine du projet, après le notebook 02) :
    python src/points_demo.py
"""
from pathlib import Path

import joblib
import pandas as pd

RACINE = Path(__file__).resolve().parent.parent

val = pd.read_csv(RACINE / "data" / "livrable2" / "val.csv")
modele = joblib.load(RACINE / "outputs" / "livrable4" / "meilleur_modele.joblib")
colonnes = ["id"] + list(modele.feature_names_in_) + ["status_group"]

demo = val.sample(2000, random_state=42)[colonnes].sort_values("id")
demo.to_csv(RACINE / "data" / "points_demo.csv", index=False)
print(len(demo), "points écrits dans data/points_demo.csv")
