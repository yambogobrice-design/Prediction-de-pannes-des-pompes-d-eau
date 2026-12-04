"""Prototype : risque de panne des points d'eau.

Lancement (depuis la racine du projet) :
    streamlit run app/app.py
"""
import streamlit as st

from commun import charger_modele, charger_points, verifier_fichiers

st.set_page_config(page_title="Risque de panne des points d'eau", page_icon="💧", layout="wide")
verifier_fichiers()

# Chargement une seule fois, au démarrage
charger_modele()
charger_points()

pages = {
    "Démarrer": [
        st.Page("vues/accueil.py", title="Prise en main", icon=":material/school:", default=True),
    ],
    "Outils": [
        st.Page("vues/point.py", title="Un point d'eau", icon=":material/water_drop:"),
        st.Page("vues/tournee.py", title="Tournée d'un district", icon=":material/route:"),
    ],
    "Aide": [
        st.Page("vues/documentation.py", title="Documentation", icon=":material/menu_book:"),
    ],
}
navigation = st.navigation(pages)

with st.sidebar:
    st.toggle("Mode guide", value=True, key="mode_guide",
              help="Affiche des bulles d'aide sur chaque page.")
    st.caption("Modèle : forêt aléatoire pondérée, 27 variables. Scores et limites dans la Documentation.")

navigation.run()
