"use client";

import { createContext, useContext } from "react";

import type { Utilisateur } from "@/lib/types";

export const ContexteUtilisateur = createContext<Utilisateur | null>(null);

export function useUtilisateur(): Utilisateur {
  const utilisateur = useContext(ContexteUtilisateur);
  if (!utilisateur) throw new Error("Cette page demande un utilisateur connecté.");
  return utilisateur;
}
