import { NIVEAUX } from "@/lib/libelles";
import type { Niveau } from "@/lib/types";

export function Risque({ niveau, score }: { niveau: Niveau | null; score: number | null }) {
  if (!niveau) return <span className="secondaire">non coté</span>;
  const eleve = niveau === "ELEVE" || niveau === "CRITIQUE";
  return (
    <span className={eleve ? "risque-eleve" : undefined}>
      {NIVEAUX[niveau]} ({score})
    </span>
  );
}
