"use client";

import { useRouter } from "next/navigation";
import type { FormEvent } from "react";

import { Chargement, Retour } from "@/components/Etats";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { useAction, useRessource } from "@/lib/ressource";
import type { Controle, Personne } from "@/lib/types";

export default function NouvelleMission() {
  const utilisateur = useUtilisateur();
  const routeur = useRouter();
  const action = useAction();
  const auditeurs = useRessource<Personne[]>("/utilisateurs?role=AUDITEUR");
  const controles = useRessource<Controle[]>("/controles");

  if (utilisateur.role !== "CHEF_MISSION") {
    return (
      <div className="etat" role="alert">
        <h1>Accès refusé</h1>
        <p>Seul le chef de mission crée une mission.</p>
      </div>
    );
  }

  async function envoyer(evenement: FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    const champs = new FormData(evenement.currentTarget);
    await action.lancer(async () => {
      const { id } = await api<{ id: number }>("/missions", {
        methode: "POST",
        json: {
          intitule: champs.get("intitule"),
          perimetre: champs.get("perimetre"),
          date_debut: champs.get("date_debut"),
          date_fin: champs.get("date_fin"),
          auditeur_ids: champs.getAll("auditeur").map(Number),
          controle_ids: champs.getAll("controle").map(Number),
        },
      });
      routeur.push(`/missions/${id}`);
    });
  }

  return (
    <>
      <h1>Créer une mission</h1>
      <form onSubmit={(e) => void envoyer(e)} className="formulaire">
        <label>
          Intitulé
          <input name="intitule" required maxLength={200} />
        </label>
        <label>
          Périmètre
          <textarea name="perimetre" required rows={3} maxLength={2000} />
        </label>
        <div className="paire">
          <label>
            Date de début
            <input type="date" name="date_debut" required />
          </label>
          <label>
            Date de fin
            <input type="date" name="date_fin" required />
          </label>
        </div>
        <fieldset>
          <legend>Équipe (au moins un auditeur)</legend>
          <Chargement ressource={auditeurs}>
            {(liste) => (
              <>
                {liste.map((p) => (
                  <label key={p.id} className="case">
                    <input type="checkbox" name="auditeur" value={p.id} /> {p.nom}
                  </label>
                ))}
              </>
            )}
          </Chargement>
        </fieldset>
        <fieldset>
          <legend>Contrôles retenus (au moins un)</legend>
          <Chargement ressource={controles}>
            {(liste) => (
              <>
                {liste.map((c) => (
                  <label key={c.id} className="case">
                    <input type="checkbox" name="controle" value={c.id} />
                    <span className="mono">{c.reference}</span> {c.intitule}
                  </label>
                ))}
              </>
            )}
          </Chargement>
        </fieldset>
        <Retour erreur={action.erreur} succes={null} />
        <p className="actions">
          <button type="submit" className="principal" disabled={action.enCours}>
            Créer la mission
          </button>
        </p>
      </form>
    </>
  );
}
