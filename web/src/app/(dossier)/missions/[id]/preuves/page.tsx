"use client";

import { useRef, type FormEvent } from "react";

import { Retour } from "@/components/Etats";
import { Feuille, Rang } from "@/components/Marge";
import { groupesDe, useMission } from "@/components/Mission";
import { DetailPreuve } from "@/components/Preuves";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { useAction } from "@/lib/ressource";
import type { Preuve } from "@/lib/types";

export default function Preuves() {
  const { dossier, recharger } = useMission();
  const utilisateur = useUtilisateur();
  const action = useAction();
  const formulaire = useRef<HTMLFormElement>(null);

  async function deposer(evenement: FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    const champs = new FormData(evenement.currentTarget);
    let preuve: Preuve | undefined;
    const reussi = await action.lancer(async () => {
      preuve = await api<Preuve>(`/missions/${dossier.id}/preuves`, { methode: "POST", formulaire: champs });
    }, "Preuve déposée et empreinte calculée.");
    if (reussi && preuve) {
      formulaire.current?.reset();
      await recharger();
    }
  }

  return (
    <>
      {utilisateur.role === "AUDITEUR" && (
        <form ref={formulaire} onSubmit={(e) => void deposer(e)} className="formulaire">
          <label>
            Fichier PDF, PNG, JPEG ou CSV (10 Mo au plus)
            <input type="file" name="fichier" required accept=".pdf,.png,.jpg,.jpeg,.csv" />
          </label>
          <Retour erreur={action.erreur} succes={action.succes} />
          <p className="actions">
            <button type="submit" className="principal" disabled={action.enCours}>Déposer la preuve</button>
          </p>
        </form>
      )}
      <Feuille groupes={groupesDe(dossier)}>
        {dossier.preuves.length === 0 && <p>Aucune preuve dans cette mission.</p>}
        {dossier.preuves.map((preuve) => (
          <Rang key={preuve.id} code={preuve.reference}>
            <DetailPreuve preuve={preuve} />
          </Rang>
        ))}
      </Feuille>
    </>
  );
}
