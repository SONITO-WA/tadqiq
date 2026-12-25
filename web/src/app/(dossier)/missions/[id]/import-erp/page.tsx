"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Retour } from "@/components/Etats";
import { useMission } from "@/components/Mission";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { date, STATUTS } from "@/lib/libelles";
import { useAction } from "@/lib/ressource";

type Resultat = { preuve_reference: string; nb_lignes: number; nb_utilisateurs: number; nb_conflits: number; nb_constats: number };

export default function ImportErp() {
  const { dossier, recharger } = useMission();
  const utilisateur = useUtilisateur();
  const action = useAction();
  const [resultat, setResultat] = useState<Resultat | null>(null);
  const controles = dossier.evaluations.filter((e) => e.separation_taches === 1);

  if (utilisateur.role !== "AUDITEUR") {
    return <p className="etat" role="alert">Accès refusé : seul un auditeur importe les droits.</p>;
  }
  if (controles.length === 0) {
    return <p>Cette mission n&apos;a pas retenu de contrôle de séparation des tâches : l&apos;import n&apos;est pas possible.</p>;
  }

  async function importer(evenement: FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    const champs = new FormData(evenement.currentTarget);
    setResultat(null);
    const reussi = await action.lancer(async () => {
      setResultat(await api<Resultat>(`/missions/${dossier.id}/imports-erp`, { methode: "POST", formulaire: champs }));
    });
    if (reussi) await recharger();
  }

  const proposes = dossier.constats.filter((c) => c.statut === "PROPOSE");

  return (
    <>
      <form onSubmit={(e) => void importer(e)} className="formulaire">
        <label>
          Contrôle concerné
          <select name="mission_controle_id" required>
            {controles.map((c) => (
              <option key={c.id} value={c.id}>{c.reference} · {c.intitule}</option>
            ))}
          </select>
        </label>
        <label>
          Export des droits en CSV (colonnes identifiant, nom, service, role, permission)
          <input type="file" name="fichier" required accept=".csv" />
        </label>
        <Retour erreur={action.erreur} succes={null} />
        <p className="actions">
          <button type="submit" className="principal" disabled={action.enCours}>
            {action.enCours ? "Analyse en cours…" : "Importer et détecter les conflits"}
          </button>
        </p>
      </form>

      <div aria-live="polite">
        {resultat && (
          <p className="succes">
            {resultat.nb_lignes} lignes et {resultat.nb_utilisateurs} utilisateurs lus, fichier gardé comme preuve{" "}
            {resultat.preuve_reference}.{" "}
            {resultat.nb_conflits === 0
              ? "Aucun conflit détecté."
              : `${resultat.nb_conflits} conflits détectés, ${resultat.nb_constats} constats proposés.`}
          </p>
        )}
      </div>

      {proposes.length > 0 && (
        <>
          <h2>Propositions à accepter, corriger ou rejeter</h2>
          <ul className="liste">
            {proposes.map((c) => (
              <li key={c.id}>
                <span className="mono risque-eleve">{c.reference}</span>
                <Link href={`/constats/${c.id}`}>{c.titre}</Link>
                <span className="secondaire">{STATUTS[c.statut]}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      <h2>Imports de la mission</h2>
      {dossier.imports.length === 0 ? (
        <p>Aucun import pour le moment.</p>
      ) : (
        <ul className="liste">
          {dossier.imports.map((i) => (
            <li key={i.id}>
              {date(i.importe_le)} : {i.nb_lignes} lignes, {i.nb_utilisateurs} utilisateurs, {i.nb_conflits} conflits
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
