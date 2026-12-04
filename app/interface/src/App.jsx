import { useEffect, useState } from "react";
import { ContexteAide } from "./composants.jsx";
import Accueil from "./Accueil.jsx";
import Tournee from "./Tournee.jsx";
import Point from "./Point.jsx";
import Methode from "./Methode.jsx";
import Guide from "./Guide.jsx";

const ECRANS = [
  { id: "accueil", libelle: "Accueil", composant: Accueil },
  { id: "tournee", libelle: "Planifier une tournée", composant: Tournee },
  { id: "point", libelle: "Évaluer un point d'eau", composant: Point },
  { id: "methode", libelle: "Méthode et limites", composant: Methode },
  { id: "guide", libelle: "Guide d'utilisation", composant: Guide },
];

const ecranCourant = () => {
  const id = window.location.hash.replace(/^#\/?/, "");
  return ECRANS.find((e) => e.id === id) ?? ECRANS[0];
};

export default function App() {
  const [ecran, setEcran] = useState(ecranCourant);
  const [meta, setMeta] = useState(null);
  const [erreur, setErreur] = useState(null);
  const [aide, setAide] = useState(() => localStorage.getItem("aide") !== "non");

  useEffect(() => {
    const suivre = () => { setEcran(ecranCourant()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", suivre);
    return () => window.removeEventListener("hashchange", suivre);
  }, []);

  useEffect(() => {
    fetch("/api/meta")
      .then((r) => (r.ok ? r.json() : Promise.reject(r.statusText)))
      .then(setMeta)
      .catch(() => setErreur("Le serveur ne répond pas. Lancez « python app/serveur.py » depuis la racine du projet, puis rechargez la page."));
  }, []);

  useEffect(() => {
    document.title = `${ecran.libelle} · Maintenance des points d'eau`;
  }, [ecran]);

  const basculerAide = () => {
    localStorage.setItem("aide", aide ? "non" : "oui");
    setAide(!aide);
  };

  const Ecran = ecran.composant;

  return (
    <ContexteAide.Provider value={aide}>
      <div className="page">
        <header className="entete">
          <div className="conteneur entete-ligne">
            <a className="entete-marque" href="#/accueil">
              <span className="entete-titre">Maintenance des points d'eau</span>
              <span className="entete-sous-titre">Priorisation des visites de contrôle et de réparation</span>
            </a>
            <div className="entete-actions">
              <button type="button" className={`interrupteur${aide ? " actif" : ""}`} onClick={basculerAide}
                aria-pressed={aide}>
                <span className="interrupteur-curseur" aria-hidden="true" />
                Mode aide
              </button>
              <span className="etiquette-prototype">Prototype</span>
            </div>
          </div>
          <nav className="menu" aria-label="Navigation principale">
            <div className="conteneur menu-liste">
              {ECRANS.map((e) => (
                <a key={e.id} href={`#/${e.id}`} className={`menu-lien${e.id === ecran.id ? " actif" : ""}`}
                  aria-current={e.id === ecran.id ? "page" : undefined}>
                  {e.libelle}
                </a>
              ))}
            </div>
          </nav>
        </header>

        <main className="conteneur contenu">
          {ecran.id !== "accueil" && (
            <ol className="fil-ariane" aria-label="Fil d'Ariane">
              <li><a href="#/accueil">Accueil</a></li>
              <li aria-current="page">{ecran.libelle}</li>
            </ol>
          )}
          {erreur && <div className="alerte">{erreur}</div>}
          {meta && <Ecran meta={meta} />}
        </main>

        <footer className="pied">
          <div className="conteneur pied-ligne">
            <span className="pied-titre">Maintenance des points d'eau</span>
            <nav className="pied-liens" aria-label="Liens de pied de page">
              <a href="#/methode">Méthode et limites</a>
              <a href="#/guide">Guide d'utilisation</a>
            </nav>
          </div>
        </footer>
      </div>
    </ContexteAide.Provider>
  );
}
