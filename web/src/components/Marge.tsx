"use client";

import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";

type Liaisons = {
  actif: string | null;
  lies: ReadonlySet<string>;
  survoler: (reference: string | null) => void;
  epingler: (reference: string) => void;
  epingle: string | null;
};

const Contexte = createContext<Liaisons | null>(null);

function useLiaisons(): Liaisons {
  const liaisons = useContext(Contexte);
  if (!liaisons) throw new Error("Une référence doit être placée dans une <Feuille>.");
  return liaisons;
}

/**
 * Une page du dossier. Chaque groupe réunit des références liées (un constat, son contrôle,
 * ses preuves, ses recommandations) : en désigner une met en évidence toutes les autres.
 */
export function Feuille({ groupes, children }: { groupes: string[][]; children: ReactNode }) {
  const [survol, survoler] = useState<string | null>(null);
  const [epingle, setEpingle] = useState<string | null>(null);
  const actif = survol ?? epingle;

  const lies = useMemo(
    () => new Set(actif ? groupes.filter((groupe) => groupe.includes(actif)).flat() : []),
    [actif, groupes],
  );

  useEffect(() => {
    const liberer = (evenement: KeyboardEvent) => evenement.key === "Escape" && setEpingle(null);
    window.addEventListener("keydown", liberer);
    return () => window.removeEventListener("keydown", liberer);
  }, []);

  const epingler = (reference: string) => setEpingle((courante) => (courante === reference ? null : reference));
  const autres = [...lies].filter((reference) => reference !== actif);

  return (
    <Contexte.Provider value={{ actif, lies, survoler, epingler, epingle }}>
      {children}
      <p className="hors-ecran" aria-live="polite">
        {epingle ? `${epingle} sélectionnée. Éléments liés : ${autres.join(", ") || "aucun"}.` : ""}
      </p>
    </Contexte.Provider>
  );
}

export function Reference({ code, constat = false }: { code: string; constat?: boolean }) {
  const { actif, lies, survoler, epingler, epingle } = useLiaisons();
  const classes = ["ref", constat && "ref-constat", lies.has(code) && "lie", actif === code && "actif"];
  return (
    <button
      type="button"
      className={classes.filter(Boolean).join(" ")}
      data-ref={code}
      aria-pressed={epingle === code}
      title={`Mettre en évidence ce qui est lié à ${code}`}
      onMouseEnter={() => survoler(code)}
      onMouseLeave={() => survoler(null)}
      onFocus={() => survoler(code)}
      onBlur={() => survoler(null)}
      onClick={() => {
        epingler(code);
        // Un clic remonte à l'élément, même s'il est plus bas dans la page.
        document.getElementById(code)?.scrollIntoView({ block: "nearest" });
      }}
    >
      {code}
    </button>
  );
}

/** Une ligne de la feuille : la référence dans la marge, le contenu à droite. */
export function Rang({ code, marge, children, id }: { code?: string; marge?: ReactNode; children: ReactNode; id?: string }) {
  const { lies, actif } = useLiaisons();
  const lie = code !== undefined && lies.has(code);
  return (
    <div className={["rang", lie && "lie", code === actif && "actif"].filter(Boolean).join(" ")} id={id ?? code}>
      <div className="marge">
        {code && <Reference code={code} constat={code.startsWith("K-")} />}
        {marge}
      </div>
      <div className="contenu">{children}</div>
    </div>
  );
}

/** Ligne de tableau mise en évidence avec sa référence. */
export function LigneLiee({ code, children }: { code: string; children: ReactNode }) {
  const { lies, actif } = useLiaisons();
  return (
    <tr id={code} className={[lies.has(code) && "lie", code === actif && "actif"].filter(Boolean).join(" ")}>
      {children}
    </tr>
  );
}
