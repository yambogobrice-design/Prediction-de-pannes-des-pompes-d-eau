import { Aide, Indicateur, Lien, pourcent } from "./composants.jsx";

export default function Accueil({ meta }) {
  const m = meta.modele;
  return (
    <>
      <section className="bandeau-accueil">
        <h1>Repérer les points d'eau en panne avant qu'elle soit signalée</h1>
        <p className="chapeau">
          Cet outil aide le responsable de maintenance d'un district à décider, chaque semaine, quels points d'eau
          visiter en priorité. Il estime pour chaque point la probabilité qu'il soit fonctionnel, à réparer ou
          hors service, à partir de ses caractéristiques connues.
        </p>
      </section>

      <Aide>
        Commencez par <Lien vers="tournee">Planifier une tournée</Lien> si vous préparez des visites, ou par{" "}
        <Lien vers="point">Évaluer un point d'eau</Lien> pour comprendre une estimation. Le mode aide se désactive
        en haut à droite.
      </Aide>

      <h2 className="titre-section">Que souhaitez-vous faire ?</h2>
      <div className="tuiles">
        <Lien vers="tournee" className="tuile">
          <span className="tuile-titre">Planifier une tournée</span>
          <span className="tuile-texte">
            Classer les points d'eau d'un district du plus au moins exposé à une panne, fixer le nombre de visites
            possibles et exporter la liste.
          </span>
        </Lien>
        <Lien vers="point" className="tuile">
          <span className="tuile-titre">Évaluer un point d'eau</span>
          <span className="tuile-texte">
            Consulter l'état estimé d'un point et voir comment il change lorsque ses caractéristiques changent :
            quantité d'eau, type, mode de paiement, âge…
          </span>
        </Lien>
        <Lien vers="methode" className="tuile">
          <span className="tuile-titre">Méthode et limites</span>
          <span className="tuile-texte">
            Savoir comment le modèle a été construit, ce qu'il vaut et dans quels cas ne pas s'y fier.
          </span>
        </Lien>
        <Lien vers="guide" className="tuile">
          <span className="tuile-titre">Guide d'utilisation</span>
          <span className="tuile-texte">
            Préparer une tournée, comprendre une estimation et lire les résultats, étape par étape.
          </span>
        </Lien>
      </div>

      <h2 className="titre-section">Le modèle en bref</h2>
      <div className="indicateurs">
        <Indicateur libelle="États bien estimés" valeur={pourcent(m.exactitude)} detail="exactitude sur la validation" />
        <Indicateur libelle="Points à réparer repérés" valeur={pourcent(m.rappel_a_reparer)}
          detail="rappel de la classe « à réparer »" />
        <Indicateur libelle="Caractéristiques utilisées" valeur={m.nb_variables} detail="par point d'eau" />
        <Indicateur libelle="Points disponibles" valeur={meta.nb_points.toLocaleString("fr-FR")}
          detail={`dans ${meta.regions.length} régions de Tanzanie`} />
      </div>
      <p className="note">
        Modèle : {m.nom.toLowerCase()}. Ces résultats sont mesurés sur des points que le modèle n'a pas vus
        pendant son entraînement. Une estimation reste une aide à la décision : elle ne remplace ni le signalement
        d'une panne par les usagers ni la visite sur place.
      </p>
    </>
  );
}
