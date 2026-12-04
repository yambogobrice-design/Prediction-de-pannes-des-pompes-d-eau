import { EnTete, Indicateur, nombre, pourcent } from "./composants.jsx";

// Importance par permutation sur la validation (notebook 04) : baisse du F1 macro quand la variable est mélangée
const IMPORTANCES = [
  ["Quantité d'eau", 0.0891],
  ["Type de point d'eau", 0.0167],
  ["Paiement de l'eau", 0.0153],
  ["Famille de technique d'extraction", 0.0149],
  ["Longitude", 0.0125],
  ["Population desservie", 0.0106],
  ["District", 0.0101],
  ["Âge du point", 0.0090],
  ["Latitude", 0.0065],
  ["Réunion publique tenue", 0.0028],
];

const SECTIONS = [
  ["objectif", "Objectif"],
  ["modele", "Modèle retenu"],
  ["variables", "Variables déterminantes"],
  ["donnees", "Données"],
  ["limites", "Limites d'usage"],
  ["glossaire", "Glossaire"],
];

export default function Methode({ meta }) {
  const m = meta.modele;
  const max = IMPORTANCES[0][1];
  return (
    <>
      <EnTete
        titre="Méthode et limites"
        chapeau="Comment l'estimation est produite, ce qu'elle vaut, et dans quels cas il ne faut pas s'y fier."
      />
      <div className="doc">
        <nav className="sommaire" aria-label="Sommaire">
          <div className="sommaire-titre">Sur cette page</div>
          {SECTIONS.map(([id, titre]) => (
            <a key={id} href={`#/methode`} onClick={(e) => { e.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: "smooth" }); }}>
              {titre}
            </a>
          ))}
        </nav>

        <div className="doc-corps">
          <section id="objectif">
            <h2>Objectif</h2>
            <p>
              Dans un district, les pannes de points d'eau ne sont connues que lorsqu'elles sont signalées, souvent
              tard. L'outil propose au responsable de maintenance un ordre de visite : les points les plus
              susceptibles d'être en panne d'abord.
            </p>
            <dl className="liste-definitions">
              <dt>Utilisateur</dt><dd>le responsable de maintenance d'un district, qui organise les visites de la semaine</dd>
              <dt>Entrée</dt><dd>les caractéristiques connues d'un point d'eau : type, source, mode de gestion, localisation, âge…</dd>
              <dt>Sortie</dt><dd>un état estimé parmi trois (fonctionnel, à réparer, hors service), avec sa probabilité</dd>
              <dt>Erreur la plus coûteuse</dt><dd>manquer un point à réparer, qui finira hors service ; une fausse alerte ne coûte qu'une visite</dd>
            </dl>
          </section>

          <section id="modele">
            <h2>Modèle retenu</h2>
            <p>
              Une <strong>{m.nom.toLowerCase()}</strong> sur {m.nb_variables} caractéristiques. La pondération donne
              plus de poids aux points à réparer, rares dans les données, pour que le modèle ne les néglige pas.
              C'est le seul modèle essayé qui respecte les deux seuils fixés au départ : au moins 75 % d'états bien
              estimés et au moins 40 % des points à réparer repérés.
            </p>
            <div className="indicateurs">
              <Indicateur libelle="Exactitude" valeur={pourcent(m.exactitude, 1)} detail="états bien estimés" />
              <Indicateur libelle="Rappel « à réparer »" valeur={pourcent(m.rappel_a_reparer, 1)} detail="points à réparer repérés" />
              <Indicateur libelle="Précision « à réparer »" valeur="35,3 %" detail="alertes « à réparer » justes" />
              <Indicateur libelle="F1 macro" valeur={nombre(m.f1_macro)} detail="équilibre entre les trois états" />
            </div>
          </section>


          <section id="variables">
            <h2>Variables déterminantes</h2>
            <p>
              Pour mesurer le poids d'une caractéristique, on la mélange au hasard et on observe la perte de qualité
              du modèle (baisse du F1 macro). Plus la perte est forte, plus la caractéristique compte.
            </p>
            <div className="importances" role="list">
              {IMPORTANCES.map(([nom, valeur]) => (
                <div className="importance-ligne" role="listitem" key={nom}>
                  <span className="importance-libelle">{nom}</span>
                  <div className="importance-piste">
                    <div className="importance-barre" style={{ width: `${(valeur / max) * 100}%` }} />
                  </div>
                  <span className="importance-valeur">{nombre(valeur, 4)}</span>
                </div>
              ))}
            </div>
            <p className="note">
              La quantité d'eau domine largement : un point à sec est presque toujours hors service.
              Viennent ensuite le type de point, le mode de paiement (un point payant est souvent mieux entretenu)
              et la localisation.
            </p>
          </section>

          <section id="donnees">
            <h2>Données</h2>
            <dl className="liste-definitions">
              <dt>Source</dt><dd>concours « Pump it Up: Data Mining the Water Table » (DrivenData), données Taarifa et ministère de l'Eau de Tanzanie</dd>
              <dt>Découpage</dt><dd>70 % pour l'entraînement, 15 % pour la validation, 15 % pour le test, en séparant les lieux ; le découpage est fixé une fois pour toutes</dd>
              <dt>Points de l'outil</dt><dd>{meta.nb_points.toLocaleString("fr-FR")} points tirés de la validation ; le jeu de test n'est jamais utilisé ici</dd>
            </dl>
          </section>

          <section id="limites">
            <h2>Limites d'usage</h2>
            <ul className="liste-limites">
              <li><strong>Des alertes imparfaites.</strong> Environ une alerte « à réparer » sur trois est fondée, et quatre points à réparer sur dix passent inaperçus.</li>
              <li><strong>La quantité d'eau.</strong> Si elle n'est connue qu'après une visite, le modèle s'appuie sur une information qui manque au moment de planifier.</li>
              <li><strong>Hors de Tanzanie.</strong> Ne pas utiliser l'outil dans un autre pays, par exemple au Burkina Faso, sans l'avoir revalidé sur des données locales.</li>
              <li><strong>Des points inhabituels.</strong> Pour un type de point absent des données, l'estimation n'a pas de base solide.</li>
              <li><strong>Une aide, pas une décision.</strong> L'outil ne remplace jamais le signalement d'une panne par les usagers ni le jugement de l'équipe.</li>
            </ul>
          </section>

          <section id="glossaire">
            <h2>Glossaire</h2>
            <dl className="liste-definitions">
              <dt>Exactitude</dt><dd>part des points dont l'état est bien estimé</dd>
              <dt>Rappel « à réparer »</dt><dd>sur 100 points réellement à réparer, nombre de points repérés par le modèle</dd>
              <dt>Précision « à réparer »</dt><dd>sur 100 alertes « à réparer », nombre d'alertes fondées</dd>
              <dt>F1 macro</dt><dd>moyenne, sur les trois états, de l'équilibre entre précision et rappel ; chaque état compte autant</dd>
              <dt>Risque de panne</dt><dd>probabilité qu'un point soit à réparer ou hors service</dd>
              <dt>Validation</dt><dd>points mis de côté pendant l'entraînement, servant à mesurer et comparer les modèles</dd>
            </dl>
          </section>
        </div>
      </div>
    </>
  );
}
