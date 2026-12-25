"use client";

import { useCallback, useEffect, useState } from "react";

import { api, ErreurApi } from "./api";

export type Ressource<T> = { donnees: T | null; erreur: ErreurApi | null; recharger: () => Promise<void> };

export function useRessource<T>(chemin: string): Ressource<T> {
  const [etat, setEtat] = useState<{ donnees: T | null; erreur: ErreurApi | null }>({ donnees: null, erreur: null });

  const recharger = useCallback(async () => {
    try {
      setEtat({ donnees: await api<T>(chemin), erreur: null });
    } catch (erreur) {
      setEtat({ donnees: null, erreur: erreur as ErreurApi });
    }
  }, [chemin]);

  useEffect(() => {
    void recharger();
  }, [recharger]);

  return { ...etat, recharger };
}

/** Une écriture : bouton bloqué pendant l'envoi, puis message de succès ou erreur détaillée. */
export function useAction() {
  const [enCours, setEnCours] = useState(false);
  const [erreur, setErreur] = useState<ErreurApi | null>(null);
  const [succes, setSucces] = useState<string | null>(null);

  async function lancer(action: () => Promise<unknown>, message?: string): Promise<boolean> {
    setEnCours(true);
    setErreur(null);
    setSucces(null);
    try {
      await action();
      setSucces(message ?? null);
      return true;
    } catch (echec) {
      setErreur(echec instanceof ErreurApi ? echec : new ErreurApi(0, "L'action a échoué dans le navigateur."));
      return false;
    } finally {
      setEnCours(false);
    }
  }

  return { enCours, erreur, succes, lancer };
}
