"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";

import { Retour } from "@/components/Etats";
import { Feuille, Rang, Reference } from "@/components/Marge";
import { groupesDe, useMission } from "@/components/Mission";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { RESULTATS } from "@/lib/libelles";
import { useAction } from "@/lib/ressource";
import type { Evaluation, Resultat } from "@/lib/types";

const CHOIX: Resultat[] = ["CONFORME", "PARTIEL", "NON_CONFORME", "NON_APPLICABLE"];

export default function Controles() {
  const { dossier } = useMission();
  const utilisateur = useUtilisateur();
  const [ouvert, setOuvert] = useState<number | null>(null);

  return (
    <Feuille groupes={groupesDe(dossier)}>
      {dossier.evaluations.map((evaluation) => (
        <Rang key={evaluation.id} code={evaluation.reference}>
          <div className="titre-ligne">{evaluation.intitule}</div>
          <p>{evaluation.critere_attendu}</p>
          <p>
            <strong>{RESULTATS[evaluation.resultat]}</strong>
            {evaluation.commentaire && ` : ${evaluation.commentaire}`}
            {evaluation.evalue_par && <span className="secondaire"> ({evaluation.evalue_par})</span>}
          </p>
          <ul className="liste">
            {dossier.constats.filter((k) => k.mission_controle_id === evaluation.id).map((k) => (
              <li key={k.id}>
                <Reference code={k.reference} constat />
                <Link href={`/constats/${k.id}`}>{k.titre}</Link>
              </li>
            ))}
            {dossier.preuves.filter((p) => evaluation.preuve_ids.includes(p.id)).map((p) => (
              <li key={p.id}>
                <Reference code={p.reference} />
                <a href={`/api/preuves/${p.id}/contenu`} target="_blank" rel="noreferrer">{p.nom_fichier}</a>
              </li>
            ))}
          </ul>
          {utilisateur.role === "AUDITEUR" &&
            (ouvert === evaluation.id ? (
              <Evaluer evaluation={evaluation} fermer={() => setOuvert(null)} />
            ) : (
              <button type="button" className="lien" onClick={() => setOuvert(evaluation.id)}>
                Évaluer {evaluation.reference}
              </button>
            ))}
        </Rang>
      ))}
    </Feuille>
  );
}

function Evaluer({ evaluation, fermer }: { evaluation: Evaluation; fermer: () => void }) {
  const { dossier, recharger } = useMission();
  const action = useAction();

  async function envoyer(evenement: FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    const champs = new FormData(evenement.currentTarget);
    const preuve = Number(champs.get("preuve"));
    const reussi = await action.lancer(async () => {
      await api(`/evaluations/${evaluation.id}`, {
        methode: "PUT",
        json: { resultat: champs.get("resultat"), commentaire: champs.get("commentaire") },
      });
      if (preuve) await api(`/evaluations/${evaluation.id}/preuves`, { methode: "POST", json: { preuve_id: preuve } });
    });
    if (reussi) {
      fermer();
      await recharger();
    }
  }

  return (
    <form onSubmit={(e) => void envoyer(e)} className="formulaire">
      <label>
        Résultat
        <select name="resultat" required defaultValue={evaluation.resultat === "NON_EVALUE" ? "" : evaluation.resultat}>
          <option value="">Choisir un résultat</option>
          {CHOIX.map((r) => (
            <option key={r} value={r}>{RESULTATS[r]}</option>
          ))}
        </select>
      </label>
      <label>
        Commentaire (obligatoire sauf si conforme)
        <textarea name="commentaire" rows={3} maxLength={2000} defaultValue={evaluation.commentaire ?? ""} />
      </label>
      <label>
        Ajouter une preuve à ce contrôle
        <select name="preuve" defaultValue="">
          <option value="">Aucune nouvelle preuve</option>
          {dossier.preuves.filter((p) => !evaluation.preuve_ids.includes(p.id)).map((p) => (
            <option key={p.id} value={p.id}>{p.reference} · {p.nom_fichier}</option>
          ))}
        </select>
      </label>
      <Retour erreur={action.erreur} succes={null} />
      <p className="actions">
        <button type="submit" className="principal" disabled={action.enCours}>Enregistrer l&apos;évaluation</button>
        <button type="button" onClick={fermer}>Annuler</button>
      </p>
    </form>
  );
}
