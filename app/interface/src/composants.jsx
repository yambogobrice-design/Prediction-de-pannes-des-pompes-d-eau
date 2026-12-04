import { createContext, useContext } from "react";

export const ORDRE = ["Fonctionnel", "À réparer", "Hors service"];
const CLASSE_ETAT = { "Fonctionnel": "bon", "À réparer": "attention", "Hors service": "critique" };

export const enTitre = (texte) => String(texte).replace(/(^|[\s-])\p{L}/gu, (c) => c.toUpperCase());
export const pourcent = (x, decimales = 0) =>
  `${(x * 100).toLocaleString("fr-FR", { minimumFractionDigits: decimales, maximumFractionDigits: decimales })} %`;
export const nombre = (x, decimales = 3) =>
  x.toLocaleString("fr-FR", { minimumFractionDigits: decimales, maximumFractionDigits: decimales });

// Mode aide : affiche des notes explicatives sur chaque écran
export const ContexteAide = createContext(false);

export function Aide({ children }) {
  const active = useContext(ContexteAide);
  if (!active) return null;
  return (
    <aside className="aide">
      <div className="aide-titre">Aide</div>
      <div>{children}</div>
    </aside>
  );
}

export function Etat({ valeur, fort = false }) {
  return (
    <span className={`etat ${CLASSE_ETAT[valeur]}${fort ? " fort" : ""}`}>
      <span className="pastille" aria-hidden="true" />
      {valeur}
    </span>
  );
}

export function Indicateur({ libelle, valeur, detail }) {
  return (
    <div className="indicateur">
      <div className="indicateur-libelle">{libelle}</div>
      <div className="indicateur-valeur">{valeur}</div>
      {detail && <div className="indicateur-detail">{detail}</div>}
    </div>
  );
}

export function EnTete({ titre, chapeau }) {
  return (
    <>
      <h1>{titre}</h1>
      {chapeau && <p className="chapeau">{chapeau}</p>}
    </>
  );
}

export function Lien({ vers, children, className = "" }) {
  return <a className={className} href={`#/${vers}`}>{children}</a>;
}
