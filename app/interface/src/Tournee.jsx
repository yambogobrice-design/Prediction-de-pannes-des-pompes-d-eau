import { useEffect, useState } from "react";
import { Aide, EnTete, Etat, Indicateur, Lien, enTitre, pourcent } from "./composants.jsx";

export default function Tournee({ meta }) {
  const [region, setRegion] = useState(meta.regions[0]);
  const [district, setDistrict] = useState(meta.districts[meta.regions[0]][0]);
  const [visites, setVisites] = useState(5);
  const [resultat, setResultat] = useState(null);

  const parametres = new URLSearchParams({ region, district, visites });

  useEffect(() => {
    let actif = true;
    fetch(`/api/tournee?${new URLSearchParams({ region, district, visites })}`)
      .then((r) => r.json())
      .then((d) => actif && setResultat(d));
    return () => { actif = false; };
  }, [region, district, visites]);

  const changerRegion = (r) => {
    setRegion(r);
    setDistrict(meta.districts[r][0]);
  };

  const ind = resultat?.indicateurs;

  return (
    <>
      <EnTete
        titre="Planifier une tournée"
        chapeau="Choisissez un district et le nombre de visites que vous pouvez faire cette semaine. Les points d'eau sont classés du plus au moins exposé à une panne : commencez par le haut de la liste."
      />

      <section className="panneau filtres" aria-label="Paramètres de la tournée">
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
        <label className="champ champ-court">
          <span>Visites possibles</span>
          <input
            type="number" min="1" max={ind?.total ?? 1} value={visites}
            onChange={(e) => setVisites(Math.max(1, Number(e.target.value) || 1))}
          />
        </label>
        <a className="bouton-secondaire" href={`/api/tournee.csv?${parametres}`} download>
          Exporter la liste (CSV)
        </a>
      </section>

      <Aide>
        Le nombre de visites fixe combien de points, en haut de la liste, sont marqués « à visiter ». L'export
        produit un fichier lisible directement dans Excel ou LibreOffice.
      </Aide>

      {ind && (
        <>
          <section className="indicateurs" aria-label="Indicateurs">
            <Indicateur libelle="Points d'eau dans le district" valeur={ind.total}
              detail={`dont ${ind.pannes_district} relevés en panne`} />
            <Indicateur libelle="Visites prévues" valeur={ind.visites} detail="cette semaine" />
            <Indicateur libelle="Pannes trouvées en suivant la liste" valeur={ind.pannes_trouvees}
              detail={`sur ${ind.visites} visites`} />
            <Indicateur libelle="Pannes attendues au hasard"
              valeur={ind.attendu_hasard.toLocaleString("fr-FR")} detail={`sur ${ind.visites} visites`} />
          </section>

          <Aide>
            Les deux derniers chiffres mesurent l'intérêt de la liste : combien de pannes vous trouveriez en la
            suivant, contre une tournée tirée au hasard. Ce calcul est possible ici parce que l'état réel de ces
            points a été relevé sur le terrain.
          </Aide>

          <section className="panneau tableau-panneau">
            <div className="tableau-entete">
              <h2>Points d'eau du district de {enTitre(district)}</h2>
              <span className="legende-visite">
                <span className="marque-visite" aria-hidden="true" />À visiter cette semaine
              </span>
            </div>
            <table className="tableau">
              <thead>
                <tr>
                  <th className="num">Rang</th>
                  <th>Point</th>
                  <th className="col-risque">Risque de panne</th>
                  <th>État estimé</th>
                  <th>Quantité d'eau</th>
                  <th>Type</th>
                  <th className="num">Âge (ans)</th>
                  <th>État relevé</th>
                </tr>
              </thead>
              <tbody>
                {resultat.points.map((p) => (
                  <tr key={p.point} className={p.a_visiter ? "a-visiter" : ""}>
                    <td className="num">{p.rang}</td>
                    <td className="code">{p.point}</td>
                    <td>
                      <div className="risque" title={`Probabilité d'être à réparer ou hors service : ${pourcent(p.risque)}`}>
                        <div className="risque-piste"><div className="risque-barre" style={{ width: `${p.risque * 100}%` }} /></div>
                        <span className="risque-valeur">{pourcent(p.risque)}</span>
                      </div>
                    </td>
                    <td><Etat valeur={p.etat_predit} /></td>
                    <td>{p.quantite}</td>
                    <td>{p.type}</td>
                    <td className="num">{p.age}</td>
                    <td><Etat valeur={p.etat_releve} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="note">
              Risque de panne : probabilité, selon le modèle, que le point soit à réparer ou hors service.
              Pour comprendre l'estimation d'un point, ouvrez <Lien vers="point">Évaluer un point d'eau</Lien>.
            </p>
          </section>
        </>
      )}
    </>
  );
}
