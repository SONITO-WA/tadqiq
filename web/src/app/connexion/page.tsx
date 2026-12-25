"use client";

import { useRouter } from "next/navigation";
import type { FormEvent } from "react";

import { Retour } from "@/components/Etats";
import { api } from "@/lib/api";
import { useAction } from "@/lib/ressource";

export default function Connexion() {
  const routeur = useRouter();
  const action = useAction();

  async function envoyer(evenement: FormEvent<HTMLFormElement>) {
    evenement.preventDefault();
    const champs = new FormData(evenement.currentTarget);
    const reussi = await action.lancer(() =>
      api("/connexion", {
        methode: "POST",
        json: { courriel: champs.get("courriel"), mot_de_passe: champs.get("mot_de_passe") },
      }),
    );
    if (reussi) routeur.push("/");
  }

  return (
    <main className="connexion">
      <h1>Tadqiq <span lang="ar" dir="rtl">تدقيق</span></h1>
      <p className="secondaire">Aucun constat sans preuve.</p>
      <form onSubmit={(e) => void envoyer(e)} className="formulaire">
        <label>
          Courriel
          <input name="courriel" type="email" required autoComplete="username" />
        </label>
        <label>
          Mot de passe
          <input name="mot_de_passe" type="password" required autoComplete="current-password" />
        </label>
        <Retour erreur={action.erreur} succes={null} />
        <button type="submit" className="principal" disabled={action.enCours}>
          Se connecter
        </button>
      </form>
    </main>
  );
}
