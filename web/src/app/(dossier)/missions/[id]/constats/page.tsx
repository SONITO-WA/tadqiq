"use client";

import Link from "next/link";

import { Feuille, LigneLiee, Reference } from "@/components/Marge";
import { groupesDe, useMission } from "@/components/Mission";
import { Risque } from "@/components/Risque";
import { useUtilisateur } from "@/components/Session";
import { STATUTS } from "@/lib/libelles";

export default function Constats() {
  const { dossier } = useMission();
  const utilisateur = useUtilisateur();
  const preuve = new Map(dossier.preuves.map((p) => [p.id, p.reference]));

  return (
    <Feuille groupes={groupesDe(dossier)}>
      {utilisateur.role === "AUDITEUR" && (
        <p>
          <Link href={`/missions/${dossier.id}/constats/nouveau`} className="bouton principal">
            Rédiger un constat
          </Link>
        </p>
      )}
      {dossier.constats.length === 0 ? (
        <p>Aucun constat. Un constat se rédige à partir d&apos;une preuve ou de l&apos;import des droits ERP.</p>
      ) : (
        <table className="tableau">
          <thead>
            <tr>
              <th className="col-marge">Réf.</th>
              <th>Constat</th>
              <th>Risque</th>
              <th>Statut</th>
              <th>Liens</th>
            </tr>
          </thead>
          <tbody>
            {dossier.constats.map((constat) => (
              <LigneLiee key={constat.id} code={constat.reference}>
                <td className="col-marge" data-label="Réf.">
                  <Reference code={constat.reference} constat />
                </td>
                <td data-label="Constat">
                  <Link href={`/constats/${constat.id}`}>{constat.titre}</Link>
                </td>
                <td data-label="Risque"><Risque niveau={constat.niveau} score={constat.score} /></td>
                <td data-label="Statut">{STATUTS[constat.statut]}</td>
                <td data-label="Liens" className="references">
                  <Reference code={constat.controle_reference} />
                  {constat.preuve_ids.map((id) => (
                    <Reference key={id} code={preuve.get(id) ?? "?"} />
                  ))}
                </td>
              </LigneLiee>
            ))}
          </tbody>
        </table>
      )}
    </Feuille>
  );
}
