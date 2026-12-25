"use client";

import { createContext, useContext } from "react";

import type { Dossier } from "@/lib/types";

export const ContexteMission = createContext<{ dossier: Dossier; recharger: () => Promise<void> } | null>(null);

export function useMission() {
  const mission = useContext(ContexteMission);
  if (!mission) throw new Error("Cette page doit être sous une mission.");
  return mission;
}

/** Les groupes de références liées de toute la mission, pour la marge. */
export function groupesDe(dossier: Dossier): string[][] {
  const preuve = new Map(dossier.preuves.map((p) => [p.id, p.reference]));
  const references = (ids: number[]) => ids.flatMap((id) => preuve.get(id) ?? []);
  return [
    ...dossier.evaluations.map((e) => [e.reference, ...references(e.preuve_ids)]),
    ...dossier.constats.map((k) => [
      k.reference,
      k.controle_reference,
      ...references(k.preuve_ids),
      ...dossier.recommandations.filter((r) => r.constat_id === k.id).map((r) => r.reference),
    ]),
  ];
}
