"""Prototype : état d'un point d'eau et tournée de maintenance d'un district.

Lancement (depuis la racine du projet) :
    streamlit run app/app.py
"""
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "outputs" / "livrable4" / "meilleur_modele.joblib"
POINTS = RACINE / "data" / "points_demo.csv"

FRANCAIS = {
    "functional": "Fonctionnel",
    "functional needs repair": "À réparer",
    "non functional": "Hors service",
}

# Scores de la forêt pondérée sur la validation (notebook 04)
SCORES = {"Exactitude": "0,774", "Rappel « à réparer »": "0,576", "Précision « à réparer »": "0,353"}

# Variables modifiables dans le formulaire ; les autres restent celles du point choisi
MODIFIABLES_TEXTE = {
    "quantity": "Quantité d'eau",
    "waterpoint_type": "Type de point d'eau",
    "payment": "Paiement de l'eau",
    "water_quality": "Qualité de l'eau",
    "management_group": "Gestion",
}
MODIFIABLES_NOMBRE = {"age": "Âge du point (années)", "population": "Population desservie"}


@st.cache_resource
def charger_modele():
    return joblib.load(MODELE)


@st.cache_data
def charger_points():
    return pd.read_csv(POINTS)


def probabilites(modele, X):
    """Probabilités des trois états, colonnes en français."""
    p = pd.DataFrame(modele.predict_proba(X), columns=modele.classes_, index=X.index)
    return p.rename(columns=FRANCAIS)


st.set_page_config(page_title="Risque de panne des points d'eau", page_icon="💧", layout="wide")

if not MODELE.exists() or not POINTS.exists():
    st.error("Modèle ou points introuvables. Voir le README : exécuter le notebook 04, puis src/points_demo.py.")
    st.stop()

modele = charger_modele()
points = charger_points()
variables = list(modele.feature_names_in_)

st.title("💧 Risque de panne des points d'eau")
st.caption("Prototype du sujet 1 : aider le responsable de maintenance d'un district à choisir les points à visiter.")

with st.sidebar:
    st.header("Le modèle")
    st.write("Forêt aléatoire avec classes pondérées, 27 variables.")
    for nom, valeur in SCORES.items():
        st.metric(nom, valeur)
    st.caption("Scores mesurés sur la validation.")
    st.header("Limites")
    st.write(
        "- Environ une alerte « à réparer » sur trois est juste.\n"
        "- Données de Tanzanie : à revalider avant tout usage ailleurs, par exemple au Burkina Faso.\n"
        "- La quantité d'eau pèse beaucoup : vérifier qu'elle est connue avant la visite.\n"
        "- Ne remplace pas le signalement d'une panne par les usagers."
    )
    st.caption(f"{len(points)} points de démonstration, tirés de la validation.")

onglet_point, onglet_tournee = st.tabs(["Un point d'eau", "Tournée d'un district"])

# --- Onglet 1 : un point d'eau ------------------------------------------------
with onglet_point:
    st.subheader("Estimer l'état d'un point d'eau")
    st.write("Choisissez un point existant, puis modifiez ses caractéristiques principales.")

    choix = st.selectbox(
        "Point de départ",
        points.index,
        format_func=lambda i: f"n° {points.at[i, 'id']} : {points.at[i, 'region']}, {points.at[i, 'lga']}",
    )
    point = points.loc[[choix], variables].copy()

    colonne_gauche, colonne_droite = st.columns(2)
    for k, (variable, libelle) in enumerate(MODIFIABLES_TEXTE.items()):
        options = sorted(points[variable].unique())
        colonne = colonne_gauche if k % 2 == 0 else colonne_droite
        point[variable] = colonne.selectbox(libelle, options, index=options.index(point[variable].iloc[0]))
    for variable, libelle in MODIFIABLES_NOMBRE.items():
        point[variable] = colonne_droite.number_input(libelle, min_value=0, value=int(point[variable].iloc[0]))

    with st.expander("Autres caractéristiques du point (non modifiables ici)"):
        autres = [v for v in variables if v not in MODIFIABLES_TEXTE and v not in MODIFIABLES_NOMBRE]
        # astype(str) : la colonne mélange texte et nombres
        st.dataframe(point[autres].T.rename(columns={choix: "valeur"}).astype(str), width="stretch")

    proba = probabilites(modele, point).iloc[0]
    etat = proba.idxmax()

    st.divider()
    resultat, graphique = st.columns([1, 2])
    resultat.metric("État prédit", etat, f"probabilité {proba[etat]:.2f}", delta_color="off")
    resultat.caption(f"État relevé sur le terrain : {FRANCAIS[points.at[choix, 'status_group']]}")
    graphique.bar_chart(proba.rename("Probabilité"), horizontal=True, height=200)
    st.caption("La probabilité est la part des arbres de la forêt qui votent pour chaque état. "
               "Une probabilité élevée ne garantit pas que la réponse est juste.")

# --- Onglet 2 : tournée d'un district -----------------------------------------
with onglet_tournee:
    st.subheader("Classer les points d'un district par risque de panne")

    gauche, milieu, droite = st.columns(3)
    region = gauche.selectbox("Région", sorted(points["region"].unique()))
    districts = sorted(points.loc[points["region"] == region, "lga"].unique())
    district = milieu.selectbox("District", districts)

    du_district = points[(points["region"] == region) & (points["lga"] == district)]
    proba = probabilites(modele, du_district[variables])
    visites = droite.number_input("Visites possibles cette semaine", min_value=1,
                                  max_value=len(du_district), value=min(5, len(du_district)))

    # Risque = probabilité de ne pas être fonctionnel (à réparer ou hors service)
    liste = pd.DataFrame({
        "Point": du_district["id"],
        "Risque de panne": 1 - proba["Fonctionnel"],
        "État prédit": proba.idxmax(axis=1),
        "Quantité d'eau": du_district["quantity"],
        "Type": du_district["waterpoint_type"],
        "Âge": du_district["age"].astype(int),
        "État relevé": du_district["status_group"].map(FRANCAIS),
    }).sort_values("Risque de panne", ascending=False).reset_index(drop=True)
    liste.insert(0, "Rang", liste.index + 1)

    st.dataframe(
        liste, hide_index=True, width="stretch",
        column_config={"Risque de panne": st.column_config.ProgressColumn(format="%.2f", min_value=0, max_value=1)},
    )

    # Comparaison avec une tournée au hasard, grâce à l'état relevé (points de validation)
    en_panne = liste["État relevé"] != "Fonctionnel"
    trouves = int(en_panne.head(visites).sum())
    au_hasard = en_panne.mean() * visites
    a, b, c = st.columns(3)
    a.metric("Points du district", len(liste))
    b.metric(f"Pannes trouvées en {visites} visites", trouves)
    c.metric("Attendu avec une tournée au hasard", f"{au_hasard:.1f}")
    st.caption("Comparaison possible ici parce que l'état réel de ces points de validation est connu. "
               "Seuls les points de l'échantillon de démonstration sont listés.")
