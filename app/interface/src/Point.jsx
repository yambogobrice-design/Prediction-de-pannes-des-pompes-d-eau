import { useEffect, useState } from "react";
import { Aide, EnTete, Etat, ORDRE, enTitre, pourcent } from "./composants.jsx";

const LIBELLES_TEXTE = {
  quantity: "Quantité d'eau",
  waterpoint_type: "Type de point d'eau",
  payment: "Paiement de l'eau",
  water_quality: "Qualité de l'eau",
  management_group: "Mode de gestion",
};
const LIBELLES_NOMBRE = { age: "Âge du point (années)", population: "Population desservie" };

const LIBELLES_AUTRES = {
  amount_tsh: "Hauteur d'eau disponible", funder: "Financeur", gps_height: "Altitude (m)",
  installer: "Installateur", longitude: "Longitude", latitude: "Latitude", basin: "Bassin versant",
  region: "Région", district_code: "Code du district", lga: "District", ward: "Circonscription",
  public_meeting: "Réunion publique tenue", scheme_management: "Gestion du réseau", permit: "Autorisation",
  extraction_type: "Technique d'extraction", extraction_type_class: "Famille de technique",
  management: "Gestionnaire", source: "Source", source_class: "Nature de la source",
  annee_releve: "Année du relevé",
};
const valeurLisible = (v) => ({ True: "Oui", False: "Non", inconnu: "Inconnu" }[v] ?? v);

const COULEUR = { "Fonctionnel": "var(--bon)", "À réparer": "var(--attention)", "Hors service": "var(--critique)" };

function Probabilites({ probabilites }) {
  return (
    <div className="probas" role="list">
      {ORDRE.map((e) => (
        <div className="proba-ligne" role="listitem" key={e}>
          <span className="proba-libelle">{e}</span>
          <div className="proba-piste">
            <div className="proba-barre" style={{ width: `${probabilites[e] * 100}%`, background: COULEUR[e] }} />
          </div>
          <span className="proba-valeur">{pourcent(probabilites[e])}</span>
        </div>
      ))}
    </div>
  );
}

export default function Point({ meta }) {
  const [region, setRegion] = useState(meta.regions[0]);
  const [district, setDistrict] = useState(meta.districts[meta.regions[0]][0]);
  const [ids, setIds] = useState([]);
  const [id, setId] = useState(null);
  const [fiche, setFiche] = useState(null);
  const [valeurs, setValeurs] = useState({});
  const [resultat, setResultat] = useState(null);

  useEffect(() => {
    fetch(`/api/points?${new URLSearchParams({ region, district })}`)
      .then((r) => r.json())
      .then((liste) => { setIds(liste); setId(liste[0]); });
  }, [region, district]);

  useEffect(() => {
    if (id == null) return;
    fetch(`/api/point/${id}`).then((r) => r.json()).then((f) => { setFiche(f); setValeurs(f.valeurs); });
  }, [id]);

  useEffect(() => {
    if (!fiche || fiche.id !== id) return;
    let actif = true;
    fetch("/api/prediction", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id, valeurs }),
    }).then((r) => r.json()).then((d) => actif && setResultat(d));
    return () => { actif = false; };
  }, [fiche, id, valeurs]);

  const changerRegion = (r) => {
    setRegion(r);
    setDistrict(meta.districts[r][0]);
  };
  const modifier = (variable, valeur) => setValeurs((v) => ({ ...v, [variable]: valeur }));
  const modifie = fiche && Object.keys(valeurs).some((k) => valeurs[k] !== fiche.valeurs[k]);

  return (
    <>
      <EnTete
        titre="Évaluer un point d'eau"
        chapeau="Consultez l'état estimé d'un point d'eau, puis modifiez ses caractéristiques pour voir ce qui fait varier l'estimation."
      />

      <div className="deux-colonnes">
        <div>
          <section className="panneau bloc">
            <h2 className="bloc-titre"><span className="etape">1</span>Choisir un point d'eau</h2>
            <div className="grille-champs trois">
              <label className="champ">
                <span>Région</span>
                <select value={region} onChange={(e) => changerRegion(e.target.value)}>
                  {meta.regions.map((r) => <option key={r} value={r}>{enTitre(r)}</option>)}
                </select>
              </label>
              <label className="champ">
                <span>District</span>
                <select value={district} onChange={(e) => setDistrict(e.target.value)}>
                  {meta.districts[region].map((d) => <option key={d} value={d}>{enTitre(d)}</option>)}
                </select>
              </label>
              <label className="champ">
                <span>Point d'eau</span>
                <select value={id ?? ""} onChange={(e) => setId(Number(e.target.value))}>
                  {ids.map((i) => <option key={i} value={i}>N° {i}</option>)}
                </select>
              </label>
            </div>
          </section>

          {fiche && (
            <section className="panneau bloc">
              <div className="bloc-entete">
                <h2 className="bloc-titre"><span className="etape">2</span>Ajuster ses caractéristiques</h2>
                <button type="button" className="bouton-lien" disabled={!modifie}
                  onClick={() => setValeurs(fiche.valeurs)}>
                  Rétablir les valeurs relevées
                </button>
              </div>
              <div className="grille-champs">
                {Object.entries(LIBELLES_TEXTE).map(([variable, libelle]) => (
                  <label className="champ" key={variable}>
                    <span>{libelle}</span>
                    <select value={valeurs[variable] ?? ""} onChange={(e) => modifier(variable, e.target.value)}>
                      {meta.options[variable].map((o) => <option key={o.valeur} value={o.valeur}>{o.libelle}</option>)}
                    </select>
                  </label>
                ))}
                {Object.entries(LIBELLES_NOMBRE).map(([variable, libelle]) => (
                  <label className="champ" key={variable}>
                    <span>{libelle}</span>
                    <input type="number" min="0" value={valeurs[variable] ?? 0}
                      onChange={(e) => modifier(variable, Math.max(0, Number(e.target.value) || 0))} />
                  </label>
                ))}
              </div>
              <details className="details">
                <summary>Autres caractéristiques du point (non modifiables)</summary>
                <table className="tableau compact">
                  <tbody>
                    {Object.entries(fiche.autres).map(([variable, valeur]) => (
                      <tr key={variable}>
                        <th scope="row">{LIBELLES_AUTRES[variable] ?? variable}</th>
                        <td>{valeurLisible(valeur)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </details>
            </section>
          )}
        </div>

        <div>
          {resultat && fiche && (
            <section className="panneau bloc resultat" aria-live="polite">
              <h2 className="bloc-titre"><span className="etape">3</span>Estimation du modèle</h2>
              <div className="resultat-etat">
                <Etat valeur={resultat.etat} fort />
                <span className="resultat-proba">probabilité {pourcent(resultat.probabilites[resultat.etat])}</span>
              </div>
              <Probabilites probabilites={resultat.probabilites} />
              <div className="releve">
                <span>État relevé sur le terrain</span>
                <Etat valeur={fiche.etat_releve} />
              </div>
              {modifie && (
                <p className="note">Estimation calculée avec les caractéristiques modifiées, et non celles relevées.</p>
              )}
            </section>
          )}
          <Aide>
            La probabilité indique la part des arbres de la forêt qui choisissent chaque état. Pour voir l'effet
            d'une caractéristique, passez par exemple la quantité d'eau à « À sec » : c'est celle qui pèse le plus
            dans l'estimation.
          </Aide>
        </div>
      </div>
    </>
  );
}
