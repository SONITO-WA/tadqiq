"use client";

import { useEffect } from "react";

import { Chargement, Retour } from "@/components/Etats";
import { useMission } from "@/components/Mission";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { date } from "@/lib/libelles";
import { useAction, useRessource } from "@/lib/ressource";
import type { DemandeRapport } from "@/lib/types";

const ETAPES = { EN_ATTENTE: "En attente du worker", EN_COURS: "En préparation", TERMINE: "Prêt", ECHEC: "Échec" };

export default function Rapport() {
  const { dossier } = useMission();
  const utilisateur = useUtilisateur();
  const action = useAction();
  const demandes = useRessource<DemandeRapport[]>(`/missions/${dossier.id}/rapports`);
  const enAttente = demandes.donnees?.some((d) => d.statut === "EN_ATTENTE" || d.statut === "EN_COURS") ?? false;
  const { recharger } = demandes;

  useEffect(() => {
    if (!enAttente) return;
    const minuteur = setInterval(() => void recharger(), 2000);
    return () => clearInterval(minuteur);
  }, [enAttente, recharger]);

  const valides = dossier.constats.filter((c) => c.statut === "VALIDE").length;
  const ecartes = dossier.constats.filter((c) => c.statut !== "VALIDE" && c.statut !== "REJETE");

  async function demander() {
    const reussi = await action.lancer(() => api(`/missions/${dossier.id}/rapports`, { methode: "POST" }));
    if (reussi) await recharger();
  }

  return (
    <>
      <p>
        Constats validés qui figureront dans le rapport : {valides}. Chacun y paraît avec ses recommandations et
        l&apos;empreinte de chaque preuve.
      </p>
      {ecartes.length > 0 && (
        <p>
          <strong>Pas encore validés, donc absents du rapport :</strong> {ecartes.map((c) => c.reference).join(", ")}.
        </p>
      )}
      {utilisateur.role === "CHEF_MISSION" && (
        <>
          <p className="actions">
            <button type="button" className="principal" onClick={() => void demander()}
              disabled={action.enCours || enAttente || valides === 0}>
              Demander le rapport PDF
            </button>
            {valides === 0 && <span className="secondaire">Validez d&apos;abord au moins un constat.</span>}
          </p>
          <Retour erreur={action.erreur} succes={null} />
        </>
      )}
      <h2>Rapports demandés</h2>
      <Chargement ressource={demandes}>
        {(liste) =>
          liste.length === 0 ? (
            <p>Aucun rapport demandé.</p>
          ) : (
            <ul className="liste" aria-live="polite">
              {liste.map((d) => (
                <li key={d.demande_id}>
                  <strong>{ETAPES[d.statut]}</strong>
                  <span>demandé le {date(d.demande_le)}</span>
                  {d.rapport_id && <a href={`/api/rapports/${d.rapport_id}/pdf`}>Télécharger le PDF</a>}
                  {d.sha256 && <span className="empreinte">SHA-256 {d.sha256}</span>}
                  {d.erreur && <span>{d.erreur}</span>}
                </li>
              ))}
            </ul>
          )
        }
      </Chargement>
    </>
  );
}
