import streamlit as st

from commun import scores_modeles

st.title(":material/menu_book: Documentation", anchor=False)
st.caption("Le modèle, les données, les limites et la façon de reproduire les résultats.")

with st.expander("Objectif et utilisateur", expanded=True, icon=":material/flag:"):
    st.markdown(
        "- **Utilisateur** : le responsable de maintenance d'un district, qui choisit chaque semaine "
        "les points d'eau à visiter.\n"
        "- **Entrée** : les caractéristiques connues d'un point d'eau (type, source, gestion, lieu, âge...).\n"
        "- **Sortie** : son état prédit parmi trois (fonctionnel, à réparer, hors service), avec une probabilité.\n"
        "- **Erreur la plus coûteuse** : rater un point à réparer. Une fausse alerte coûte une visite pour rien."
    )

with st.expander("Le modèle et ses scores", icon=":material/model_training:"):
    st.markdown(
        "Modèle retenu : **forêt aléatoire avec classes pondérées**, sur 27 variables. "
        "C'est le seul à atteindre le critère de la note de cadrage : "
        "exactitude ≥ 0,75 **et** rappel « à réparer » ≥ 0,40."
    )
    a, b, c = st.columns(3)
    a.metric("Exactitude", "0,774", border=True)
    b.metric("Rappel « à réparer »", "0,576", border=True)
    c.metric("Précision « à réparer »", "0,353", border=True)
    st.markdown("Tous les modèles essayés, mesurés sur la validation (journal `experiments.csv`) :")
    st.dataframe(
        scores_modeles(), hide_index=True, width="stretch",
        column_config={
            "modele": "Modèle",
            "exactitude_val": st.column_config.NumberColumn("Exactitude", format="%.3f"),
            "rappel_a_reparer_val": st.column_config.NumberColumn("Rappel « à réparer »", format="%.3f"),
            "f1_macro_val": st.column_config.NumberColumn("F1 macro", format="%.3f"),
        },
    )

with st.expander("Les variables les plus importantes", icon=":material/insights:"):
    st.markdown(
        "Mesurées en mélangeant chaque variable dans la validation (notebook 04) :\n\n"
        "1. **Quantité d'eau**, de loin la plus importante : un point à sec est presque toujours hors service.\n"
        "2. **Type de point d'eau** et **technique d'extraction**.\n"
        "3. **Paiement de l'eau** : un point payant est souvent mieux entretenu.\n"
        "4. **Position** (longitude, latitude, district).\n"
        "5. **Population desservie** et **âge du point**."
    )

with st.expander("Les données", icon=":material/database:"):
    st.markdown(
        "- **Source** : *Pump it Up: Data Mining the Water Table* (DrivenData), données Taarifa "
        "et ministère de l'Eau de Tanzanie.\n"
        "- **Découpage** : 70 % entraînement, 15 % validation, 15 % test, par lieu, figé dans "
        "`data/livrable2/split.csv`.\n"
        "- **Prototype** : 2 000 points tirés de la **validation** (`data/points_demo.csv`). "
        "Le test n'est jamais utilisé ici."
    )

with st.expander("Limites et cas où ne pas utiliser le système", icon=":material/warning:"):
    st.markdown(
        "- **Alertes imparfaites** : environ une alerte « à réparer » sur trois est juste, "
        "et quatre points à réparer sur dix sont ratés.\n"
        "- **Hors Tanzanie**, par exemple au Burkina Faso : ne pas l'utiliser sans revalider "
        "sur des données locales.\n"
        "- **Quantité d'eau** : si elle n'est connue qu'en visitant le point, le modèle s'appuie sur "
        "une information indisponible avant la tournée.\n"
        "- **Types de points absents des données** : la prédiction n'a pas de base.\n"
        "- **Jamais à la place d'un signalement** de panne par les usagers : le modèle aide à prioriser, "
        "il ne décide pas seul."
    )

with st.expander("Reproduire et configurer", icon=":material/terminal:"):
    st.markdown("Depuis la racine du projet, avec Python 3.11 ou plus récent :")
    st.code("python -m venv .venv\n.venv\\Scripts\\activate\npip install -r requirements.txt\n"
            "streamlit run app/app.py", language="bash")
    st.markdown("Le thème de l'application est réglé dans `.streamlit/config.toml`.")

with st.expander("Glossaire", icon=":material/help:"):
    st.markdown(
        "- **Exactitude** : part des points dont l'état est bien prédit.\n"
        "- **Rappel « à réparer »** : sur 100 points vraiment à réparer, combien le modèle en trouve.\n"
        "- **Précision « à réparer »** : sur 100 alertes « à réparer », combien sont justes.\n"
        "- **F1 macro** : moyenne de l'équilibre précision/rappel des trois états, chacun avec le même poids."
    )
