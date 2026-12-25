"use client";

import { useState } from "react";

import { api } from "@/lib/api";
import { date, taille } from "@/lib/libelles";
import { useAction } from "@/lib/ressource";
import type { Preuve } from "@/lib/types";

import { Retour } from "./Etats";

type Verification = { identique: boolean; verifie_le: string; sha256_calcule: string };

export function DetailPreuve({ preuve }: { preuve: Preuve }) {
  const action = useAction();
  const [verification, setVerification] = useState<Verification | null>(null);

  async function verifier() {
    await action.lancer(async () => {
      setVerification(await api<Verification>(`/preuves/${preuve.id}/verification`, { methode: "POST" }));
    });
  }

  return (
    <>
      <p className="titre-ligne">{preuve.nom_fichier}</p>
      <p className="secondaire">
        {taille(preuve.taille)} · déposée par {preuve.deposee_par} le {date(preuve.deposee_le)}
      </p>
      <p className="empreinte">SHA-256 {preuve.sha256}</p>
      <p className="actions">
        <a href={`/api/preuves/${preuve.id}/contenu`} target="_blank" rel="noreferrer">
          Ouvrir le fichier
        </a>
        <button type="button" className="lien" onClick={() => void verifier()} disabled={action.enCours}>
          Revérifier l&apos;empreinte
        </button>
      </p>
      <div aria-live="polite">
        {verification && (
          <p className={verification.identique ? "succes" : "erreur"}>
            {verification.identique
              ? `Empreinte identique, vérifiée le ${date(verification.verifie_le)} à ${new Date(verification.verifie_le).toLocaleTimeString("fr-FR")}.`
              : `Empreinte différente : le fichier a été modifié. Empreinte actuelle : ${verification.sha256_calcule}`}
          </p>
        )}
      </div>
      <Retour erreur={action.erreur} succes={null} />
    </>
  );
}
