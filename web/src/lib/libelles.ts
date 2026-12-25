import type { Etat, Niveau, Resultat, Role, Statut } from "./types";

export const ROLES: Record<Role, string> = { AUDITEUR: "Auditeur", CHEF_MISSION: "Chef de mission", AUDITE: "Audité" };

export const STATUTS: Record<Statut, string> = {
  PROPOSE: "Proposé par la détection",
  BROUILLON: "Brouillon",
  EN_RELECTURE: "En relecture",
  RENVOYE: "Renvoyé",
  VALIDE: "Validé",
  REJETE: "Rejeté",
};

export const RESULTATS: Record<Resultat, string> = {
  NON_EVALUE: "Non évalué",
  CONFORME: "Conforme",
  PARTIEL: "Partiel",
  NON_CONFORME: "Non conforme",
  NON_APPLICABLE: "Non applicable",
};

export const NIVEAUX: Record<Niveau, string> = { FAIBLE: "faible", MOYEN: "moyen", ELEVE: "élevé", CRITIQUE: "critique" };

export const ETATS: Record<Etat, string> = { OUVERTE: "Ouverte", EN_COURS: "En cours", REALISEE: "Réalisée", CLOSE: "Close" };

export function date(iso: string | null): string {
  if (!iso) return "à fixer";
  const [annee, mois, jour] = iso.slice(0, 10).split("-");
  return `${jour}/${mois}/${annee}`;
}

export function taille(octets: number): string {
  if (octets < 1024) return `${octets} o`;
  if (octets < 1024 * 1024) return `${Math.round(octets / 1024)} Ko`;
  return `${(octets / 1024 / 1024).toLocaleString("fr-FR", { maximumFractionDigits: 1 })} Mo`;
}
