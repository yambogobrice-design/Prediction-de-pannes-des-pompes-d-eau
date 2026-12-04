import streamlit as st

from commun import (ETATS, avec_icone, charger_modele, charger_points, graphique_probabilites, guide,
                    probabilites, traduire)

modele = charger_modele()
points = charger_points()
variables = list(modele.feature_names_in_)

# Variables modifiables ; les autres restent celles du point choisi
MODIFIABLES_TEXTE = {
    "quantity": "Quantité d'eau",
    "waterpoint_type": "Type de point d'eau",
    "payment": "Paiement de l'eau",
    "water_quality": "Qualité de l'eau",
    "management_group": "Gestion",
}
MODIFIABLES_NOMBRE = {"age": "Âge du point (années)", "population": "Population desservie"}

st.title(":material/water_drop: Un point d'eau", anchor=False)
st.caption("Estimer l'état d'un point d'eau à partir de ses caractéristiques.")
guide("**1.** Choisissez une région, un district puis un point. **2.** Modifiez ses caractéristiques "
      "pour voir leur effet. **3.** Lisez l'état prédit et les probabilités à droite.")

formulaire, resultat = st.columns([1.15, 1], gap="large")

with formulaire:
    with st.container(border=True):
        st.markdown("##### 1. Choisir un point")
        a, b = st.columns(2)
        region = a.selectbox("Région", sorted(points["region"].unique()), format_func=str.title)
        districts = sorted(points.loc[points["region"] == region, "lga"].unique())
        district = b.selectbox("District", districts, format_func=str.title)
        du_district = points[(points["region"] == region) & (points["lga"] == district)]
        choix = st.selectbox("Point d'eau", du_district.index,
                             format_func=lambda i: f"n° {points.at[i, 'id']}")

    point = points.loc[[choix], variables].copy()

    with st.container(border=True):
        st.markdown("##### 2. Modifier ses caractéristiques")
        a, b = st.columns(2)
        for k, (variable, libelle) in enumerate(MODIFIABLES_TEXTE.items()):
            options = sorted(points[variable].unique())
            colonne = a if k % 2 == 0 else b
            point[variable] = colonne.selectbox(libelle, options, format_func=traduire(variable),
                                                index=options.index(point[variable].iloc[0]))
        for k, (variable, libelle) in enumerate(MODIFIABLES_NOMBRE.items()):
            colonne = b if k == 0 else a
            point[variable] = colonne.number_input(libelle, min_value=0, value=int(point[variable].iloc[0]))

        with st.expander("Autres caractéristiques du point"):
            autres = [v for v in variables if v not in MODIFIABLES_TEXTE and v not in MODIFIABLES_NOMBRE]
            # astype(str) : la colonne mélange texte et nombres
            st.dataframe(point[autres].T.rename(columns={choix: "valeur"}).astype(str), width="stretch")

proba = probabilites(modele, point).iloc[0]
etat = proba.idxmax()
releve = ETATS[points.at[choix, "status_group"]]

with resultat:
    with st.container(border=True):
        st.markdown("##### 3. Résultat")
        st.markdown(f"### {avec_icone(etat)}")
        st.caption(f"Probabilité {proba[etat]:.0%}")
        st.altair_chart(graphique_probabilites(proba), width="stretch")
        st.markdown(f"État relevé sur le terrain : **{avec_icone(releve)}**")
    guide("La probabilité est la part des arbres de la forêt qui votent pour chaque état. "
          "Essayez de passer la quantité d'eau à « À sec » : c'est la variable qui pèse le plus.")
