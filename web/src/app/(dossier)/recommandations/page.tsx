"use client";

import type { FormEvent } from "react";

import { Chargement, Retour } from "@/components/Etats";
import { Feuille, Rang, Reference } from "@/components/Marge";
import { api } from "@/lib/api";
import { date, ETATS } from "@/lib/libelles";
import { useAction, useRessource } from "@/lib/ressource";
import type { MaRecommandation } from "@/lib/types";

export default function MesRecommandations() {
  const ressource = useRessource<MaRecommandation[]>("/mes-recommandations");
  return (
    <>
      <h1>Mes recommandations</h1>
      <Chargement ressource={ressource}>
        {(liste) => (
          <Feuille groupes={liste.map((r) => [r.reference, ...r.preuves.map((p) => p.reference)])}>
            {liste.length === 0 && <p>Aucune recommandation ne vous est confiée.</p>}
            {liste.map((r) => (
              <Ligne key={r.id} recommandation={r} recharger={ressource.recharger} />
            ))}
          </Feuille>
        )}
      </Chargement>
    </>
  );
}

function Ligne({ recommandation, recharger }: { recommandation: MaRecommandation; recharger: () => Promise<void> }) {
  const action = useAction();
  const url = `/recommandations/${recommandation.id}`;

  async function demarrer() {
    if (await action.lancer(() => api(`${url}/demarrage`, { methode: "POST" }))) await recharger();
  }

  async function realiser(evenement: FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    const formulaire = new FormData(evenement.currentTarget);
    if (await action.lancer(() => api(`${url}/realisation`, { methode: "POST", formulaire }))) await recharger();
  }

  return (
    <Rang code={recommandation.reference} id={`${recommandation.mission_reference}-${recommandation.reference}`}>
      <p className="titre-ligne">{recommandation.texte}</p>
      <p className="secondaire">
        {recommandation.mission_intitule} · échéance {date(recommandation.echeance)} ·{" "}
        <strong>{ETATS[recommandation.etat]}</strong>
      </p>
      {recommandation.motif_renvoi && <p>Réalisation refusée : {recommandation.motif_renvoi}</p>}
      {recommandation.preuves.map((p) => (
        <p key={p.id} className="references">
          <Reference code={p.reference} />
          <a href={`/api/preuves/${p.id}/contenu`} target="_blank" rel="noreferrer">{p.nom_fichier}</a>
        </p>
      ))}
      {recommandation.etat === "OUVERTE" && (
        <button type="button" disabled={action.enCours} onClick={() => void demarrer()}>
          Démarrer la mise en œuvre
        </button>
      )}
      {recommandation.etat === "EN_COURS" && (
        <form onSubmit={(e) => void realiser(e)} className="formulaire">
          <label>
            Preuve de la réalisation (PDF, PNG, JPEG ou CSV)
            <input type="file" name="fichier" required accept=".pdf,.png,.jpg,.jpeg,.csv" />
          </label>
          <p className="actions">
            <button type="submit" disabled={action.enCours}>Déclarer réalisée</button>
          </p>
        </form>
      )}
      <Retour erreur={action.erreur} succes={null} />
    </Rang>
  );
}
