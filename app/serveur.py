"""Serveur du prototype : expose le modèle retenu et sert l'interface web compilée (app/interface/dist).

Lancement, depuis la racine du projet :  python app/serveur.py   puis ouvrir http://127.0.0.1:8000
"""
import json
from pathlib import Path

import joblib
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from libelles import ETATS, ORDRE, TRADUCTIONS

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "outputs" / "livrable4" / "meilleur_modele.joblib"
POINTS = RACINE / "data" / "points_demo.csv"
JOURNAL = RACINE / "experiments.csv"
INTERFACE = Path(__file__).resolve().parent / "interface" / "dist"

modele = joblib.load(MODELE)
points = pd.read_csv(POINTS)
variables = list(modele.feature_names_in_)

# Caractéristiques modifiables dans l'écran « Évaluer un point d'eau »
MODIFIABLES_TEXTE = ["quantity", "waterpoint_type", "payment", "water_quality", "management_group"]
MODIFIABLES_NOMBRE = ["age", "population"]

# Télémétrie désactivée : inutile ici, et elle plante avec la version installée d'opentelemetry
app = FastAPI(title="Maintenance des points d'eau",
              telemetry={"tracing": False, "metrics": False, "logs": False})


def probabilites(X):
    p = pd.DataFrame(modele.predict_proba(X), columns=modele.classes_, index=X.index)
    return p.rename(columns=ETATS)[ORDRE]


def en_json(df):
    return json.loads(df.to_json(orient="records", force_ascii=False))


def du_district(region, district):
    choix = points[(points["region"] == region) & (points["lga"] == district)]
    if choix.empty:
        raise HTTPException(404, "District inconnu pour cette région.")
    return choix


def ligne_du_point(identifiant):
    ligne = points[points["id"] == identifiant]
    if ligne.empty:
        raise HTTPException(404, "Point d'eau inconnu.")
    return ligne


def liste_tournee(choix, visites):
    """Points du district classés par risque de panne (probabilité de ne pas être fonctionnel)."""
    proba = probabilites(choix[variables])
    liste = pd.DataFrame({
        "point": choix["id"].astype(str),
        "risque": 1 - proba["Fonctionnel"],
        "etat_predit": proba.idxmax(axis=1),
        "quantite": choix["quantity"].map(TRADUCTIONS["quantity"]),
        "type": choix["waterpoint_type"].map(TRADUCTIONS["waterpoint_type"]),
        "age": choix["age"].astype(int),
        "etat_releve": choix["status_group"].map(ETATS),
    }).sort_values("risque", ascending=False).reset_index(drop=True)
    liste.insert(0, "rang", liste.index + 1)
    liste["a_visiter"] = liste.index < visites
    return liste


@app.get("/api/meta")
def meta():
    journal = pd.read_csv(JOURNAL).drop_duplicates("modele", keep="last")
    retenu = journal.set_index("modele").loc["foret_ponderee"]
    districts = {r: sorted(g["lga"].unique()) for r, g in points.groupby("region")}
    options = {v: [{"valeur": o, "libelle": TRADUCTIONS[v].get(o, o)} for o in sorted(points[v].unique())]
               for v in MODIFIABLES_TEXTE}
    return {
        "regions": sorted(districts),
        "districts": districts,
        "nb_points": len(points),
        "options": options,
        "modele": {
            "nom": "Forêt aléatoire pondérée",
            "nb_variables": len(variables),
            "exactitude": float(retenu["exactitude_val"]),
            "rappel_a_reparer": float(retenu["rappel_a_reparer_val"]),
            "f1_macro": float(retenu["f1_macro_val"]),
        },
        "journal": en_json(journal[["modele", "exactitude_val", "rappel_a_reparer_val", "f1_macro_val"]]),
    }


@app.get("/api/tournee")
def tournee(region: str, district: str, visites: int = Query(5, ge=1)):
    choix = du_district(region, district)
    visites = min(visites, len(choix))
    liste = liste_tournee(choix, visites)
    # Comparaison avec une tournée au hasard, possible car l'état réel de ces points est connu
    en_panne = liste["etat_releve"] != "Fonctionnel"
    return {
        "indicateurs": {
            "total": len(liste),
            "visites": visites,
            "pannes_trouvees": int(en_panne.head(visites).sum()),
            "attendu_hasard": round(float(en_panne.mean() * visites), 1),
            "pannes_district": int(en_panne.sum()),
        },
        "points": en_json(liste),
    }


@app.get("/api/tournee.csv")
def tournee_csv(region: str, district: str, visites: int = Query(5, ge=1)):
    choix = du_district(region, district)
    liste = liste_tournee(choix, min(visites, len(choix)))
    # Export pour un tableur : risque en %, séparateur « ; » et virgule décimale (Excel en français)
    export = pd.DataFrame({
        "Rang": liste["rang"],
        "À visiter": liste["a_visiter"].map({True: "Oui", False: "Non"}),
        "Point": liste["point"],
        "Risque de panne (%)": (liste["risque"] * 100).round(1),
        "État prédit": liste["etat_predit"],
        "Quantité d'eau": liste["quantite"],
        "Type": liste["type"],
        "Âge": liste["age"],
        "État relevé": liste["etat_releve"],
    })
    nom = f"tournee_{region}_{district}.csv".replace(" ", "_")
    return Response(
        export.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{nom}"'},
    )


@app.get("/api/points")
def points_du_district(region: str, district: str):
    return [int(i) for i in du_district(region, district)["id"]]


@app.get("/api/point/{identifiant}")
def point(identifiant: int):
    ligne = ligne_du_point(identifiant).iloc[0]
    autres = [v for v in variables if v not in MODIFIABLES_TEXTE + MODIFIABLES_NOMBRE]
    return {
        "id": identifiant,
        "etat_releve": ETATS[ligne["status_group"]],
        "valeurs": {v: (int(ligne[v]) if v in MODIFIABLES_NOMBRE else ligne[v])
                    for v in MODIFIABLES_TEXTE + MODIFIABLES_NOMBRE},
        "autres": {v: str(ligne[v]) for v in autres},
    }


class Demande(BaseModel):
    id: int
    valeurs: dict[str, str | int | float] = {}


@app.post("/api/prediction")
def prediction(demande: Demande):
    """Probabilités des trois états pour un point, après remplacement des caractéristiques modifiées."""
    X = ligne_du_point(demande.id)[variables].copy()
    for variable, valeur in demande.valeurs.items():
        if variable in MODIFIABLES_TEXTE:
            X[variable] = str(valeur)
        elif variable in MODIFIABLES_NOMBRE:
            X[variable] = max(0, int(valeur))
    proba = probabilites(X).iloc[0]
    return {"etat": proba.idxmax(), "probabilites": {e: float(proba[e]) for e in ORDRE}}


# L'interface compilée est servie en dernier, pour ne pas masquer les routes /api
if INTERFACE.exists():
    app.mount("/", StaticFiles(directory=INTERFACE, html=True), name="interface")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
