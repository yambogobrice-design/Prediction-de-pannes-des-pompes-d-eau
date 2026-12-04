"""Éléments partagés par les pages du prototype : chargement, libellés, couleurs, graphique."""
from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

RACINE = Path(__file__).resolve().parent.parent
MODELE = RACINE / "outputs" / "livrable4" / "meilleur_modele.joblib"
POINTS = RACINE / "data" / "points_demo.csv"
JOURNAL = RACINE / "experiments.csv"

# États : libellé, icône et couleur de statut (vert, jaune-orangé, rouge)
ETATS = {
    "functional": "Fonctionnel",
    "functional needs repair": "À réparer",
    "non functional": "Hors service",
}
ORDRE = ["Fonctionnel", "À réparer", "Hors service"]
ICONES = {"Fonctionnel": "🟢", "À réparer": "🟠", "Hors service": "🔴"}
COULEURS = {"Fonctionnel": "#0aac23", "À réparer": "#fbb315", "Hors service": "#dc3c3d"}

# Valeurs des variables traduites pour l'affichage (le modèle reçoit toujours les valeurs d'origine)
TRADUCTIONS = {
    "quantity": {"dry": "À sec", "enough": "Suffisante", "insufficient": "Insuffisante",
                 "seasonal": "Saisonnière", "inconnu": "Inconnue"},
    "waterpoint_type": {"cattle trough": "Abreuvoir", "communal standpipe": "Borne-fontaine",
                        "communal standpipe multiple": "Borne-fontaine multiple", "dam": "Barrage",
                        "hand pump": "Pompe à main", "improved spring": "Source aménagée", "other": "Autre"},
    "payment": {"inconnu": "Inconnu", "never pay": "Gratuit", "other": "Autre",
                "pay annually": "Paiement annuel", "pay monthly": "Paiement mensuel",
                "pay per bucket": "Paiement au seau", "pay when scheme fails": "Paiement en cas de panne"},
    "water_quality": {"coloured": "Colorée", "fluoride": "Fluorée", "fluoride abandoned": "Fluorée (abandonnée)",
                      "inconnu": "Inconnue", "milky": "Laiteuse", "salty": "Salée",
                      "salty abandoned": "Salée (abandonnée)", "soft": "Douce"},
    "management_group": {"commercial": "Commerciale", "inconnu": "Inconnue", "other": "Autre",
                         "parastatal": "Parapublique", "user-group": "Groupe d'usagers"},
}


def traduire(variable):
    """Fonction d'affichage pour un menu déroulant : valeur d'origine -> libellé français."""
    return lambda valeur: TRADUCTIONS.get(variable, {}).get(valeur, str(valeur))


def avec_icone(etat):
    return f"{ICONES[etat]} {etat}"


@st.cache_resource
def charger_modele():
    return joblib.load(MODELE)


@st.cache_data
def charger_points():
    return pd.read_csv(POINTS)


@st.cache_data
def scores_modeles():
    """Scores de validation de tous les modèles, lus dans le journal."""
    journal = pd.read_csv(JOURNAL)
    return journal[["modele", "exactitude_val", "rappel_a_reparer_val", "f1_macro_val"]]


def verifier_fichiers():
    if not MODELE.exists() or not POINTS.exists():
        st.error("Modèle ou points introuvables. Voir le README : exécuter le notebook 04, "
                 "puis `python src/points_demo.py`.", icon=":material/error:")
        st.stop()


def probabilites(modele, X):
    """Probabilités des trois états, colonnes en français."""
    p = pd.DataFrame(modele.predict_proba(X), columns=modele.classes_, index=X.index)
    return p.rename(columns=ETATS)[ORDRE]


def guide(texte):
    """Bulle d'aide affichée seulement quand le mode guide est activé."""
    if st.session_state.get("mode_guide", True):
        st.info(texte, icon=":material/lightbulb:")


def graphique_probabilites(proba):
    """Barres horizontales des trois probabilités, une couleur de statut par état."""
    df = pd.DataFrame({"État": proba.index, "Probabilité": proba.values})
    base = alt.Chart(df).encode(
        y=alt.Y("État:N", sort=ORDRE, title=None, axis=alt.Axis(ticks=False, domain=False, labelFontSize=13)),
    )
    barres = base.mark_bar(cornerRadiusEnd=4, height=20).encode(
        x=alt.X("Probabilité:Q", scale=alt.Scale(domain=[0, 1]), title=None,
                axis=alt.Axis(format="%", tickCount=5)),
        color=alt.Color("État:N", scale=alt.Scale(domain=ORDRE, range=[COULEURS[e] for e in ORDRE]), legend=None),
        tooltip=[alt.Tooltip("État:N"), alt.Tooltip("Probabilité:Q", format=".1%")],
    )
    valeurs = base.mark_text(align="left", dx=6, fontSize=13).encode(
        x="Probabilité:Q", text=alt.Text("Probabilité:Q", format=".0%"),
    )
    return (barres + valeurs).properties(height=140)
