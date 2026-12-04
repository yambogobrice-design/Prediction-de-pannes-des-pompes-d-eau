import pandas as pd
import streamlit as st

from commun import ETATS, TRADUCTIONS, avec_icone, charger_modele, charger_points, guide, probabilites

modele = charger_modele()
points = charger_points()
variables = list(modele.feature_names_in_)

st.title(":material/route: Tournée d'un district", anchor=False)
st.caption("Classer les points d'un district par risque de panne pour préparer la tournée de la semaine.")
guide("**1.** Choisissez la région et le district. **2.** Indiquez le nombre de visites possibles. "
      "**3.** Visitez d'abord les points marqués « à visiter », en haut de la liste.")

with st.container(border=True):
    a, b, c = st.columns(3)
    region = a.selectbox("Région", sorted(points["region"].unique()), format_func=str.title)
    districts = sorted(points.loc[points["region"] == region, "lga"].unique())
    district = b.selectbox("District", districts, format_func=str.title)
    du_district = points[(points["region"] == region) & (points["lga"] == district)]
    visites = c.number_input("Visites possibles cette semaine", min_value=1,
                             max_value=len(du_district), value=min(5, len(du_district)))

proba = probabilites(modele, du_district[variables])

# Risque = probabilité de ne pas être fonctionnel (à réparer ou hors service)
liste = pd.DataFrame({
    "Point": du_district["id"].astype(str),
    "Risque de panne": 1 - proba["Fonctionnel"],
    "État prédit": proba.idxmax(axis=1).map(avec_icone),
    "Quantité d'eau": du_district["quantity"].map(TRADUCTIONS["quantity"]),
    "Type": du_district["waterpoint_type"].map(TRADUCTIONS["waterpoint_type"]),
    "Âge": du_district["age"].astype(int),
    "État relevé": du_district["status_group"].map(ETATS).map(avec_icone),
}).sort_values("Risque de panne", ascending=False).reset_index(drop=True)
liste.insert(0, "À visiter", liste.index < visites)
liste.insert(1, "Rang", liste.index + 1)

# Comparaison avec une tournée au hasard, possible car l'état réel de ces points est connu
en_panne = ~liste["État relevé"].str.endswith("Fonctionnel")
trouves = int(en_panne.head(visites).sum())
au_hasard = en_panne.mean() * visites

k1, k2, k3 = st.columns(3)
k1.metric("Points dans le district", len(liste), border=True)
k2.metric(f"Pannes trouvées en {visites} visites", trouves, border=True)
k3.metric("Attendu avec une tournée au hasard", f"{au_hasard:.1f}", border=True)
guide("Ces trois chiffres comparent la liste du modèle à une tournée au hasard. "
      "La comparaison est possible ici parce que les points viennent de la validation.")

st.dataframe(
    liste, hide_index=True, width="stretch",
    column_config={
        "À visiter": st.column_config.CheckboxColumn(width="small"),
        "Rang": st.column_config.NumberColumn(width="small"),
        "Risque de panne": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
    },
)

# Export pour un tableur : sans icônes, risque en %, séparateur « ; » et virgule décimale (Excel en français)
export = pd.DataFrame({
    "Rang": liste["Rang"],
    "À visiter": liste["À visiter"].map({True: "Oui", False: "Non"}),
    "Point": liste["Point"],
    "Risque de panne (%)": (liste["Risque de panne"] * 100).round(1),
    # On retire l'icône placée devant le libellé
    "État prédit": liste["État prédit"].str.split(" ", n=1).str[1],
    "Quantité d'eau": liste["Quantité d'eau"],
    "Type": liste["Type"],
    "Âge": liste["Âge"],
    "État relevé": liste["État relevé"].str.split(" ", n=1).str[1],
})

st.download_button(
    "Télécharger la liste (CSV)", export.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
    file_name=f"tournee_{region}_{district}.csv".replace(" ", "_"), mime="text/csv",
    icon=":material/download:",
)
st.caption(f"Seuls les points de l'échantillon de démonstration sont listés ({len(points)} points au total).")
