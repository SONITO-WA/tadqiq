"use client";

import Link from "next/link";

import { Chargement } from "@/components/Etats";
import { useUtilisateur } from "@/components/Session";
import { date } from "@/lib/libelles";
import { useRessource } from "@/lib/ressource";
import type { ResumeMission } from "@/lib/types";

export default function Missions() {
  const utilisateur = useUtilisateur();
  const ressource = useRessource<ResumeMission[]>("/missions");

  return (
    <Chargement ressource={ressource}>
      {(missions) => (
        <>
          <div className="titre-page">
            <h1>Missions</h1>
            {utilisateur.role === "CHEF_MISSION" && (
              <Link href="/missions/nouvelle" className="bouton principal">
                Créer une mission
              </Link>
            )}
          </div>
          {missions.length === 0 ? (
            <p>Vous ne faites partie d&apos;aucune mission.</p>
          ) : (
            <table className="tableau">
              <thead>
                <tr>
                  <th className="col-marge">Réf.</th>
                  <th>Mission</th>
                  <th>Période</th>
                  <th className="nombre">Contrôles évalués</th>
                  <th className="nombre">Constats</th>
                </tr>
              </thead>
              <tbody>
                {missions.map((m) => (
                  <tr key={m.id}>
                    <td className="col-marge mono" data-label="Réf.">{m.reference}</td>
                    <td data-label="Mission">
                      <Link href={`/missions/${m.id}`}>{m.intitule}</Link>
                      {m.donnees_fictives === 1 && <span className="secondaire"> · Données fictives</span>}
                    </td>
                    <td className="chiffres" data-label="Période">{date(m.date_debut)} au {date(m.date_fin)}</td>
                    <td className="nombre" data-label="Contrôles évalués">{m.nb_evalues} sur {m.nb_controles}</td>
                    <td className="nombre" data-label="Constats">{m.nb_constats}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}
    </Chargement>
  );
}
