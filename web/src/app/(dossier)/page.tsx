"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { Chargement } from "@/components/Etats";
import { Feuille } from "@/components/Marge";
import { useUtilisateur } from "@/components/Session";
import { date } from "@/lib/libelles";
import { useRessource } from "@/lib/ressource";
import type { ATraiter } from "@/lib/types";

const RUBRIQUES: [ATraiter["nature"], string][] = [
  ["CONSTAT_A_RELIRE", "Constats à relire"],
  ["CONSTAT_RENVOYE", "Constats renvoyés à corriger"],
  ["PROPOSITION", "Propositions de la détection à traiter"],
  ["RECOMMANDATION_A_VERIFIER", "Recommandations déclarées réalisées à vérifier"],
];

export default function Accueil() {
  const utilisateur = useUtilisateur();
  const routeur = useRouter();
  const ressource = useRessource<ATraiter[]>("/a-traiter");

  useEffect(() => {
    if (utilisateur.role === "AUDITE") routeur.replace("/recommandations");
  }, [utilisateur.role, routeur]);

  return (
    <Chargement ressource={ressource}>
      {(taches) => (
        <Feuille groupes={[]}>
          <h1>À traiter aujourd&apos;hui</h1>
          {taches.length === 0 && (
            <p>
              Rien n&apos;attend votre action. <Link href="/missions">Voir les missions</Link>
            </p>
          )}
          {RUBRIQUES.map(([nature, titre]) => {
            const lignes = taches.filter((t) => t.nature === nature);
            if (lignes.length === 0) return null;
            return (
              <section key={nature}>
                <h2>
                  {titre} <span className="secondaire">({lignes.length})</span>
                </h2>
                {lignes.map((tache) => (
                  <div className="rang" key={`${tache.mission_id}-${tache.reference}`}>
                    <div className="marge">
                      <span className={tache.reference.startsWith("K-") ? "ref-fixe ref-constat" : "ref-fixe"}>
                        {tache.reference}
                      </span>
                    </div>
                    <div className="contenu">
                      <Link href={`/constats/${tache.objet_id}`} className="titre-ligne">
                        {tache.titre}
                      </Link>
                      <p className="secondaire">
                        Mission {tache.mission_reference}
                        {tache.echeance && ` · échéance ${date(tache.echeance)}`}
                      </p>
                    </div>
                  </div>
                ))}
              </section>
            );
          })}
        </Feuille>
      )}
    </Chargement>
  );
}
