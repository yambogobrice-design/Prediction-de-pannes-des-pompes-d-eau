import streamlit as st

st.title("💧 Risque de panne des points d'eau", anchor=False)
st.markdown("Aider le **responsable de maintenance d'un district** à choisir chaque semaine "
            "les points d'eau à visiter, sans attendre qu'une panne soit signalée.")

st.subheader("Ce que vous pouvez faire", anchor=False)
gauche, droite = st.columns(2, gap="medium")
with gauche.container(border=True, height="stretch"):
    st.markdown("#### :material/water_drop: Un point d'eau")
    st.write("Choisir un point, modifier ses caractéristiques et voir son état prédit, "
             "avec la probabilité de chaque état.")
    st.page_link("vues/point.py", label="Ouvrir", icon=":material/arrow_forward:")
with droite.container(border=True, height="stretch"):
    st.markdown("#### :material/route: Tournée d'un district")
    st.write("Choisir un district et le nombre de visites possibles, puis obtenir "
             "la liste des points classés par risque de panne.")
    st.page_link("vues/tournee.py", label="Ouvrir", icon=":material/arrow_forward:")

st.subheader("Configurer l'application", anchor=False)
with st.container(border=True):
    st.markdown(
        "1. **Mode guide** : l'interrupteur dans la barre latérale affiche ou masque les bulles "
        "d'aide :material/lightbulb: sur chaque page.\n"
        "2. **Thème clair ou sombre** : menu **⋮** en haut à droite, puis **Settings**.\n"
        "3. **Tournée** : réglez le nombre de **visites possibles cette semaine** selon vos moyens ; "
        "les premiers points de la liste sont alors marqués « à visiter ».\n"
        "4. **Exporter** : la liste d'une tournée se télécharge en CSV, à ouvrir dans un tableur.\n"
        "5. **Changer de modèle ou de données** : réexécuter le notebook 04, puis "
        "`python src/points_demo.py`, et relancer l'application."
    )

st.subheader("Comment lire les résultats", anchor=False)
with st.container(border=True):
    st.markdown(
        "- 🟢 **Fonctionnel**, 🟠 **À réparer**, 🔴 **Hors service** : les trois états prédits.\n"
        "- **Probabilité** : part des arbres de la forêt qui votent pour cet état. "
        "Une probabilité élevée ne garantit pas que la réponse est juste.\n"
        "- **Risque de panne** : probabilité de ne pas être fonctionnel (à réparer ou hors service).\n"
        "- **État relevé** : l'état réel du point, connu ici parce que les points viennent de la validation."
    )

st.caption("Limites, scores et cas où ne pas utiliser le système : page **Documentation**.")
