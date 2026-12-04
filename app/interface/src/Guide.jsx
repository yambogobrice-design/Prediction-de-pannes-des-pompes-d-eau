import { EnTete, Etat, Lien } from "./composants.jsx";

export default function Guide() {
  return (
    <>
      <EnTete
        titre="Guide d'utilisation"
        chapeau="Préparer une tournée, comprendre l'estimation d'un point d'eau et lire les résultats."
      />

      <div className="guide">

        <section className="panneau bloc">
          <h2>1. Préparer la tournée de la semaine</h2>
          <ol className="etapes">
            <li>Ouvrez <Lien vers="tournee">Planifier une tournée</Lien>.</li>
            <li>Choisissez la région, puis le district.</li>
            <li>Indiquez le nombre de visites que l'équipe peut assurer cette semaine.</li>
            <li>Visitez les points marqués d'un trait à gauche, dans l'ordre de la liste.</li>
            <li>Si besoin, exportez la liste au format CSV : elle s'ouvre directement dans Excel ou LibreOffice.</li>
          </ol>
        </section>

        <section className="panneau bloc">
          <h2>2. Comprendre l'estimation d'un point</h2>
          <ol className="etapes">
            <li>Ouvrez <Lien vers="point">Évaluer un point d'eau</Lien> et choisissez un point.</li>
            <li>Lisez l'état estimé et la probabilité de chacun des trois états.</li>
            <li>Modifiez une caractéristique, par exemple la quantité d'eau : l'estimation se met à jour aussitôt.</li>
            <li>Le bouton « Rétablir les valeurs relevées » remet le point dans son état d'origine.</li>
          </ol>
        </section>

        <section className="panneau bloc">
          <h2>3. Lire les résultats</h2>
          <dl className="liste-definitions">
            <dt><Etat valeur="Fonctionnel" /></dt><dd>le point fournit de l'eau normalement</dd>
            <dt><Etat valeur="À réparer" /></dt><dd>le point fonctionne encore mais nécessite une intervention</dd>
            <dt><Etat valeur="Hors service" /></dt><dd>le point ne fournit plus d'eau</dd>
            <dt>Risque de panne</dt><dd>probabilité que le point soit à réparer ou hors service ; elle sert à classer la liste</dd>
            <dt>Probabilité</dt><dd>part des arbres du modèle qui choisissent cet état ; une probabilité élevée ne garantit pas que l'estimation est juste</dd>
            <dt>État relevé</dt><dd>état constaté sur le terrain, connu ici parce que les points viennent du jeu de validation</dd>
          </dl>
        </section>

        <section className="panneau bloc">
          <h2>4. Régler l'affichage</h2>
          <p>
            Le bouton <strong>Mode aide</strong>, en haut à droite, affiche ou masque les encadrés d'explication sur
            chaque écran. Le choix est conservé d'une visite à l'autre.
          </p>
        </section>
      </div>
    </>
  );
}
