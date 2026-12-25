"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import type { ReactNode } from "react";

import { Chargement } from "@/components/Etats";
import { ContexteUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { ROLES } from "@/lib/libelles";
import { useRessource } from "@/lib/ressource";
import type { Utilisateur } from "@/lib/types";

export default function Dossier({ children }: { children: ReactNode }) {
  const moi = useRessource<Utilisateur>("/moi");
  const chemin = usePathname();
  const routeur = useRouter();

  async function deconnecter() {
    await api("/deconnexion", { methode: "POST" });
    routeur.push("/connexion");
  }

  return (
    <Chargement ressource={moi}>
      {(utilisateur) => {
        const liens =
          utilisateur.role === "AUDITE"
            ? [["/recommandations", "Mes recommandations"] as const]
            : [["/", "À traiter"] as const, ["/missions", "Missions"] as const];
        return (
          <ContexteUtilisateur.Provider value={utilisateur}>
            <a href="#contenu" className="evitement">Aller au contenu</a>
            <header className="entete">
              <strong>Tadqiq</strong>
              <nav aria-label="Principale">
                {liens.map(([vers, nom]) => (
                  <Link key={vers} href={vers} aria-current={chemin === vers ? "page" : undefined}>
                    {nom}
                  </Link>
                ))}
              </nav>
              <span className="qui">
                {utilisateur.nom}, {ROLES[utilisateur.role].toLowerCase()}
              </span>
              <button type="button" className="lien" onClick={() => void deconnecter()}>
                Se déconnecter
              </button>
            </header>
            <main id="contenu" className="feuille">
              {children}
            </main>
          </ContexteUtilisateur.Provider>
        );
      }}
    </Chargement>
  );
}
