"use client";

import { useRouter } from "next/navigation";

import { FormulaireConstat } from "@/components/FormulaireConstat";
import { useMission } from "@/components/Mission";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";

export default function NouveauConstat() {
  const { dossier, recharger } = useMission();
  const utilisateur = useUtilisateur();
  const routeur = useRouter();

  if (utilisateur.role !== "AUDITEUR") {
    return <p className="etat" role="alert">Accès refusé : seul un auditeur rédige un constat.</p>;
  }

  return (
    <>
      <h2>Nouveau constat</h2>
      <FormulaireConstat
        dossier={dossier}
        bouton="Enregistrer le brouillon"
        annuler={() => routeur.push(`/missions/${dossier.id}/constats`)}
        enregistrer={async (saisie) => {
          const { id } = await api<{ id: number }>(`/missions/${dossier.id}/constats`, { methode: "POST", json: saisie });
          await recharger();
          routeur.push(`/constats/${id}`);
        }}
      />
    </>
  );
}
