import Link from "next/link";
import type { ReactNode } from "react";

import type { ErreurApi } from "@/lib/api";
import type { Ressource } from "@/lib/ressource";

/** Affiche le chargement, le refus ou l'erreur ; sinon laisse voir le contenu. */
export function Chargement<T>({ ressource, children }: { ressource: Ressource<T>; children: (donnees: T) => ReactNode }) {
  const { donnees, erreur, recharger } = ressource;
  if (erreur?.statut === 403) {
    return (
      <div className="etat" role="alert">
        <h1>Accès refusé</h1>
        <p>{erreur.message}</p>
        <Link href="/">Revenir à ce que je dois traiter</Link>
      </div>
    );
  }
  if (erreur) {
    return (
      <div className="etat" role="alert">
        <h1>{erreur.statut === 404 ? "Introuvable" : "Chargement impossible"}</h1>
        <p>{erreur.message}</p>
        {erreur.statut === 404 ? (
          <Link href="/">Revenir à ce que je dois traiter</Link>
        ) : (
          <button type="button" onClick={() => void recharger()}>
            Recharger
          </button>
        )}
      </div>
    );
  }
  if (donnees === null) return <p className="etat" role="status">Chargement…</p>;
  return <>{children(donnees)}</>;
}

/** Met en `code` les noms de colonne écrits entre accents graves. */
function avecCode(message: string): ReactNode[] {
  return message.split("`").map((morceau, rang) => (rang % 2 ? <code key={rang}>{morceau}</code> : morceau));
}

export function Retour({ erreur, succes }: { erreur: ErreurApi | null; succes: string | null }) {
  return (
    <div aria-live="polite">
      {erreur && (
        <div className="erreur" role="alert">
          <strong>{avecCode(erreur.message)}</strong>
          {erreur.details.length > 0 && erreur.details[0]?.message !== erreur.message && (
            <ul>
              {erreur.details.map((detail, rang) => (
                <li key={rang}>{avecCode(detail.message)}</li>
              ))}
            </ul>
          )}
        </div>
      )}
      {succes && <p className="succes">{succes}</p>}
    </div>
  );
}
