"use client";

import { useState, type FormEvent } from "react";

import { useAction, useRessource } from "@/lib/ressource";
import { RESULTATS } from "@/lib/libelles";
import type { Constat, Dossier, Personne } from "@/lib/types";

import { Chargement, Retour } from "./Etats";

export type SaisieRecommandation = { id?: number; texte: string; responsable_id: number | null; echeance: string | null };

export type SaisieConstat = {
  mission_controle_id: number;
  titre: string;
  preuve_ids: number[];
  fait: string | null;
  critere: string | null;
  cause: string | null;
  risque: string | null;
  probabilite: number | null;
  impact: number | null;
  recommandations: SaisieRecommandation[];
};

const TEXTES = [
  ["fait", "Fait observé", 4000],
  ["critere", "Critère attendu", 2000],
  ["cause", "Cause", 2000],
  ["risque", "Risque", 2000],
] as const;

const NOTES = [
  ["probabilite", "Probabilité", ["rare", "possible", "probable", "quasi certaine"]],
  ["impact", "Impact", ["faible", "modéré", "fort", "très fort"]],
] as const;

export function saisieDepuis(constat: Constat): SaisieConstat {
  return {
    mission_controle_id: constat.mission_controle_id,
    titre: constat.titre,
    preuve_ids: constat.preuves.map((p) => p.id),
    fait: constat.fait,
    critere: constat.critere,
    cause: constat.cause,
    risque: constat.risque,
    probabilite: constat.probabilite,
    impact: constat.impact,
    recommandations: constat.recommandations.map(({ id, texte, responsable_id, echeance }) => ({
      id,
      texte,
      responsable_id,
      echeance,
    })),
  };
}

type Proprietes = {
  dossier: Dossier;
  initial?: SaisieConstat;
  bouton: string;
  enregistrer: (saisie: SaisieConstat) => Promise<unknown>;
  annuler: () => void;
};

export function FormulaireConstat({ dossier, initial, bouton, enregistrer, annuler }: Proprietes) {
  const audites = useRessource<Personne[]>("/utilisateurs?role=AUDITE");
  const action = useAction();
  const [saisie, setSaisie] = useState<SaisieConstat>(
    initial ?? {
      mission_controle_id: 0,
      titre: "",
      preuve_ids: [],
      fait: null,
      critere: null,
      cause: null,
      risque: null,
      probabilite: null,
      impact: null,
      recommandations: [{ texte: "", responsable_id: null, echeance: null }],
    },
  );

  const changer = (champs: Partial<SaisieConstat>) => setSaisie((courante) => ({ ...courante, ...champs }));
  const changerRecommandation = (rang: number, champs: Partial<SaisieRecommandation>) =>
    changer({ recommandations: saisie.recommandations.map((r, i) => (i === rang ? { ...r, ...champs } : r)) });
  const fautif = (champ: string) => action.erreur?.details.some((d) => d.champ === champ) || undefined;

  function choisirControle(id: number) {
    const controle = dossier.evaluations.find((e) => e.id === id);
    changer({ mission_controle_id: id, critere: saisie.critere ?? controle?.critere_attendu ?? null });
  }

  function choisirPreuve(id: number, choisie: boolean) {
    changer({ preuve_ids: choisie ? [...saisie.preuve_ids, id] : saisie.preuve_ids.filter((p) => p !== id) });
  }

  async function envoyer(evenement: FormEvent) {
    evenement.preventDefault();
    // Une recommandation laissée vide n'est pas envoyée.
    const recommandations = saisie.recommandations.filter((r) => r.texte.trim() !== "");
    await action.lancer(() => enregistrer({ ...saisie, recommandations }));
  }

  return (
    <form onSubmit={(e) => void envoyer(e)} className="formulaire">
      <label>
        Contrôle
        <select required value={saisie.mission_controle_id || ""} onChange={(e) => choisirControle(Number(e.target.value))}
          aria-invalid={fautif("mission_controle_id")}>
          <option value="">Choisir le contrôle concerné</option>
          {dossier.evaluations.map((e) => (
            <option key={e.id} value={e.id}>
              {e.reference} · {e.intitule} ({RESULTATS[e.resultat].toLowerCase()})
            </option>
          ))}
        </select>
      </label>
      <label>
        Titre
        <input required maxLength={200} value={saisie.titre} onChange={(e) => changer({ titre: e.target.value })} />
      </label>
      <fieldset aria-invalid={fautif("preuve_ids")}>
        <legend>Preuves (au moins une)</legend>
        {dossier.preuves.length === 0 && (
          <p className="secondaire">La mission n&apos;a pas encore de preuve. Déposez-en une d&apos;abord.</p>
        )}
        <div className="choix-preuves">
          {dossier.preuves.map((p) => (
            <label key={p.id} className="case">
              <input type="checkbox" checked={saisie.preuve_ids.includes(p.id)} onChange={(e) => choisirPreuve(p.id, e.target.checked)} />
              <span className="mono">{p.reference}</span> {p.nom_fichier}
            </label>
          ))}
        </div>
      </fieldset>

      {TEXTES.map(([champ, libelle, maximum]) => (
        <label key={champ}>
          {libelle}
          <textarea rows={3} maxLength={maximum} value={saisie[champ] ?? ""} aria-invalid={fautif(champ)}
            onChange={(e) => changer({ [champ]: e.target.value || null })} />
        </label>
      ))}

      <div className="paire">
        {NOTES.map(([champ, libelle, mots]) => (
          <label key={champ}>
            {libelle}
            <select value={saisie[champ] ?? ""} aria-invalid={fautif(champ)}
              onChange={(e) => changer({ [champ]: e.target.value ? Number(e.target.value) : null })}>
              <option value="">À coter</option>
              {mots.map((mot, rang) => (
                <option key={mot} value={rang + 1}>
                  {rang + 1} · {mot}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>

      <Chargement ressource={audites}>
        {(personnes) => (
          <>
            {saisie.recommandations.map((recommandation, rang) => (
              <fieldset key={recommandation.id ?? `nouvelle-${rang}`} aria-invalid={fautif("recommandations")}>
                <legend>Recommandation {rang + 1}</legend>
                <label>
                  Ce qu&apos;il faut faire
                  <textarea rows={3} maxLength={2000} value={recommandation.texte}
                    onChange={(e) => changerRecommandation(rang, { texte: e.target.value })} />
                </label>
                <div className="paire">
                  <label>
                    Responsable
                    <select value={recommandation.responsable_id ?? ""}
                      onChange={(e) => changerRecommandation(rang, { responsable_id: Number(e.target.value) || null })}>
                      <option value="">À désigner</option>
                      {personnes.map((p) => (
                        <option key={p.id} value={p.id}>{p.nom}</option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Échéance
                    <input type="date" value={recommandation.echeance ?? ""}
                      onChange={(e) => changerRecommandation(rang, { echeance: e.target.value || null })} />
                  </label>
                </div>
                {saisie.recommandations.length > 1 && (
                  <button type="button" className="lien"
                    onClick={() => changer({ recommandations: saisie.recommandations.filter((_, i) => i !== rang) })}>
                    Retirer cette recommandation
                  </button>
                )}
              </fieldset>
            ))}
            <p>
              <button type="button" className="lien"
                onClick={() => changer({ recommandations: [...saisie.recommandations, { texte: "", responsable_id: null, echeance: null }] })}>
                Ajouter une recommandation
              </button>
            </p>
          </>
        )}
      </Chargement>

      <Retour erreur={action.erreur} succes={null} />
      <p className="actions">
        <button type="submit" className="principal" disabled={action.enCours || saisie.preuve_ids.length === 0}>
          {bouton}
        </button>
        <button type="button" onClick={annuler}>Annuler</button>
        {saisie.preuve_ids.length === 0 && <span className="secondaire">Cochez une preuve pour enregistrer.</span>}
      </p>
    </form>
  );
}
