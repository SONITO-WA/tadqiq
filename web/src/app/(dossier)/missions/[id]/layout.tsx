"use client";

import Link from "next/link";
import { useParams, usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { Chargement } from "@/components/Etats";
import { ContexteMission } from "@/components/Mission";
import { useUtilisateur } from "@/components/Session";
import { date } from "@/lib/libelles";
import { useRessource } from "@/lib/ressource";
import type { Dossier } from "@/lib/types";

export default function Mission({ children }: { children: ReactNode }) {
  const { id } = useParams<{ id: string }>();
  const utilisateur = useUtilisateur();
  const chemin = usePathname();
  const ressource = useRessource<Dossier>(`/missions/${id}`);
  const onglets = [
    ["", "Contrôles"],
    ["/preuves", "Preuves"],
    ["/constats", "Constats"],
    ...(utilisateur.role === "AUDITEUR" ? [["/import-erp", "Droits ERP"]] : []),
    ["/rapport", "Rapport"],
  ];

  return (
    <Chargement ressource={ressource}>
      {(dossier) => (
        <ContexteMission.Provider value={{ dossier, recharger: ressource.recharger }}>
          <p className="secondaire">
            <span className="mono">{dossier.reference}</span> · du {date(dossier.date_debut)} au {date(dossier.date_fin)}
            {dossier.donnees_fictives === 1 && <strong> · Données fictives</strong>}
          </p>
          <h1>{dossier.intitule}</h1>
          <p className="perimetre">{dossier.perimetre}</p>
          <p className="secondaire">Équipe : {dossier.equipe.map((p) => p.nom).join(", ")}</p>
          <nav className="onglets" aria-label="Parties de la mission">
            {onglets.map(([suite, nom]) => (
              <Link key={nom} href={`/missions/${id}${suite}`}
                aria-current={chemin === `/missions/${id}${suite}` ? "page" : undefined}>
                {nom}
              </Link>
            ))}
          </nav>
          {children}
        </ContexteMission.Provider>
      )}
    </Chargement>
  );
}
