"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Chargement, Retour } from "@/components/Etats";
import { FormulaireConstat, saisieDepuis } from "@/components/FormulaireConstat";
import { Feuille, Rang, Reference } from "@/components/Marge";
import { DetailPreuve } from "@/components/Preuves";
import { Risque } from "@/components/Risque";
import { useUtilisateur } from "@/components/Session";
import { api } from "@/lib/api";
import { date, ETATS, RESULTATS, STATUTS } from "@/lib/libelles";
import { useAction, useRessource } from "@/lib/ressource";
import type { Constat, Dossier } from "@/lib/types";

export default function PageConstat() {
  const { id } = useParams<{ id: string }>();
  const ressource = useRessource<Constat>(`/constats/${id}`);
  return (
    <Chargement ressource={ressource}>
      {(constat) => <FeuilleConstat constat={constat} recharger={ressource.recharger} />}
    </Chargement>
  );
}

type Proprietes = { constat: Constat; recharger: () => Promise<void> };

function FeuilleConstat({ constat, recharger }: Proprietes) {
  const [edition, setEdition] = useState(false);
  const preuvesDuControle = constat.preuves.filter((p) => constat.controle_preuve_ids.includes(p.id));
  const groupe = [
    constat.reference,
    constat.controle_reference,
    ...constat.preuves.map((p) => p.reference),
    ...constat.recommandations.map((r) => r.reference),
  ];
  const groupes = [
    groupe,
    [constat.controle_reference, ...preuvesDuControle.map((p) => p.reference)],
    ...constat.recommandations.map((r) => [r.reference, constat.reference, ...r.preuves.map((p) => p.reference)]),
  ];

  return (
    <Feuille groupes={groupes}>
      <p className="secondaire">
        <Link href={`/missions/${constat.mission_id}/constats`}>
          {constat.mission_reference} · {constat.mission_intitule}
        </Link>
        {constat.donnees_fictives === 1 && <strong> · Données fictives</strong>}
      </p>
      <h1>{constat.titre}</h1>
      <p className="etat-constat">
        <strong>{STATUTS[constat.statut]}</strong>
        {constat.auteur && <span>Rédigé par {constat.auteur}</span>}
        {constat.valideur && <span>Validé par {constat.valideur} le {date(constat.valide_le)}</span>}
        <span>
          Risque <Risque niveau={constat.niveau} score={constat.score} />
          {constat.probabilite && constat.impact ? ` : probabilité ${constat.probabilite} × impact ${constat.impact}` : ""}
        </span>
      </p>
      {constat.motif_rejet && <p>Motif du rejet : {constat.motif_rejet}</p>}

      <nav className="chaine" aria-label="Chaîne de traçabilité">
        {constat.recommandations.map((r) => <Reference key={r.id} code={r.reference} />)}
        <span aria-hidden="true">→</span>
        <Reference code={constat.reference} constat />
        <span aria-hidden="true">→</span>
        <Reference code={constat.controle_reference} />
        <span aria-hidden="true">→</span>
        {constat.preuves.map((p) => <Reference key={p.id} code={p.reference} />)}
      </nav>

      {constat.remarques.map((remarque) => (
        <Rang key={remarque.id} marge={<span className="relecture">Relecture</span>}>
          <div className="remarque">
            <p>{remarque.texte}</p>
            <p>{remarque.auteur}, le {date(remarque.creee_le)}</p>
          </div>
        </Rang>
      ))}

      <Decision constat={constat} recharger={recharger} modifier={() => setEdition(true)} edition={edition} />

      {edition ? (
        <Edition constat={constat} recharger={recharger} fermer={() => setEdition(false)} />
      ) : (
        <>
          <Rang code={constat.reference}>
            <h2>Constat</h2>
            <dl>
              <Champ nom="Fait observé" valeur={constat.fait} />
              <Champ nom="Critère attendu" valeur={constat.critere} />
              <Champ nom="Cause" valeur={constat.cause} />
              <Champ nom="Risque" valeur={constat.risque} />
            </dl>
            {constat.conflits.length > 0 && <Conflits conflits={constat.conflits} />}
          </Rang>

          <Rang code={constat.controle_reference}>
            <h2>Contrôle</h2>
            <p className="titre-ligne">{constat.controle_intitule}</p>
            <p>Résultat : {RESULTATS[constat.controle_resultat]}</p>
          </Rang>

          {constat.preuves.map((preuve) => (
            <Rang key={preuve.id} code={preuve.reference}>
              <h2>Preuve</h2>
              <DetailPreuve preuve={preuve} />
            </Rang>
          ))}

          {constat.recommandations.map((recommandation) => (
            <Recommandation key={recommandation.id} constat={constat} recommandation={recommandation} recharger={recharger} />
          ))}
        </>
      )}
    </Feuille>
  );
}

function Champ({ nom, valeur }: { nom: string; valeur: string | null }) {
  return (
    <>
      <dt>{nom}</dt>
      <dd>{valeur ?? <span className="secondaire">À compléter</span>}</dd>
    </>
  );
}

function Conflits({ conflits }: { conflits: Constat["conflits"] }) {
  return (
    <table className="tableau">
      <caption>Utilisateurs en conflit (règle {conflits[0]?.regle})</caption>
      <thead>
        <tr>
          <th>Utilisateur</th>
          <th>Premier droit</th>
          <th>Second droit</th>
        </tr>
      </thead>
      <tbody>
        {conflits.map((c) => (
          <tr key={c.identifiant}>
            <td data-label="Utilisateur">
              {c.nom} <span className="secondaire">({c.identifiant})</span>
            </td>
            <td data-label="Premier droit">
              {c.permission_a}
              <span className="secondaire"> · rôle {c.role_a}, ligne {c.ligne_a}</span>
            </td>
            <td data-label="Second droit">
              {c.permission_b}
              <span className="secondaire"> · rôle {c.role_b}, ligne {c.ligne_b}</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

const DECISIONS = {
  accepter: { chemin: "acceptation", bouton: "Accepter la proposition", succes: "Proposition acceptée : complétez la cause." },
  soumettre: { chemin: "soumission", bouton: "Soumettre à la relecture", succes: "Constat envoyé au chef de mission." },
  valider: { chemin: "validation", bouton: "Valider le constat", succes: "Constat validé." },
} as const;

const AVEC_TEXTE = {
  rejeter: { chemin: "rejet", cle: "motif", bouton: "Rejeter la proposition", libelle: "Motif du rejet" },
  renvoyer: { chemin: "renvoi", cle: "remarque", bouton: "Renvoyer avec une remarque", libelle: "Remarque pour l'auteur" },
} as const;

function Decision({ constat, recharger, modifier, edition }: Proprietes & { modifier: () => void; edition: boolean }) {
  const action = useAction();
  const [ouvert, setOuvert] = useState<keyof typeof AVEC_TEXTE | null>(null);
  if (edition) return null;

  async function envoyer(chemin: string, succes: string, json?: Record<string, FormDataEntryValue>) {
    const reussi = await action.lancer(() => api(`/constats/${constat.id}/${chemin}`, { methode: "POST", json }), succes);
    if (reussi) {
      setOuvert(null);
      await recharger();
    }
  }

  function envoyerTexte(evenement: FormEvent<HTMLFormElement>, cle: keyof typeof AVEC_TEXTE) {
    evenement.preventDefault();
    const { chemin, cle: champ } = AVEC_TEXTE[cle];
    const valeur = new FormData(evenement.currentTarget).get("texte") ?? "";
    void envoyer(chemin, "Enregistré.", { [champ]: valeur });
  }

  return (
    <div className="decision">
      <p className="actions">
        {constat.actions.map((nom) => {
          if (nom === "modifier") {
            return <button key={nom} type="button" onClick={modifier}>Modifier le constat</button>;
          }
          if (nom === "rejeter" || nom === "renvoyer") {
            return <button key={nom} type="button" onClick={() => setOuvert(nom)}>{AVEC_TEXTE[nom].bouton}</button>;
          }
          const { chemin, bouton, succes } = DECISIONS[nom];
          return (
            <button key={nom} type="button" className="principal" disabled={action.enCours}
              onClick={() => void envoyer(chemin, succes)}>
              {bouton}
            </button>
          );
        })}
      </p>
      {ouvert && (
        <form onSubmit={(e) => envoyerTexte(e, ouvert)} className="formulaire">
          <label>
            {AVEC_TEXTE[ouvert].libelle}
            <textarea name="texte" required rows={3} maxLength={1000} autoFocus />
          </label>
          <p className="actions">
            <button type="submit" disabled={action.enCours}>Confirmer : {AVEC_TEXTE[ouvert].bouton.toLowerCase()}</button>
            <button type="button" onClick={() => setOuvert(null)}>Annuler</button>
          </p>
        </form>
      )}
      <Retour erreur={action.erreur} succes={action.succes} />
    </div>
  );
}

function Edition({ constat, recharger, fermer }: Proprietes & { fermer: () => void }) {
  const dossier = useRessource<Dossier>(`/missions/${constat.mission_id}`);
  return (
    <Chargement ressource={dossier}>
      {(donnees) => (
        <FormulaireConstat
          dossier={donnees}
          initial={saisieDepuis(constat)}
          bouton="Enregistrer les corrections"
          annuler={fermer}
          enregistrer={async (saisie) => {
            await api(`/constats/${constat.id}`, { methode: "PUT", json: saisie });
            await recharger();
            fermer();
          }}
        />
      )}
    </Chargement>
  );
}

type PropsRecommandation = Proprietes & { recommandation: Constat["recommandations"][number] };

function Recommandation({ constat, recommandation, recharger }: PropsRecommandation) {
  const utilisateur = useUtilisateur();
  const action = useAction();
  const [refus, setRefus] = useState(false);
  const aVerifier = utilisateur.role === "AUDITEUR" && recommandation.etat === "REALISEE";

  async function envoyer(chemin: string, json?: { motif: string }) {
    const reussi = await action.lancer(() =>
      api(`/recommandations/${recommandation.id}/${chemin}`, { methode: "POST", json }),
    );
    if (reussi) {
      setRefus(false);
      await recharger();
    }
  }

  return (
    <Rang code={recommandation.reference}>
      <h2>Recommandation</h2>
      <p>{recommandation.texte}</p>
      <p className="secondaire">
        Responsable : {recommandation.responsable ?? "à désigner"} · Échéance : {date(recommandation.echeance)}
        {constat.statut === "VALIDE" && ` · ${ETATS[recommandation.etat]}`}
      </p>
      {recommandation.preuves.map((p) => (
        <p key={p.id} className="references">
          <Reference code={p.reference} />
          <a href={`/api/preuves/${p.id}/contenu`} target="_blank" rel="noreferrer">{p.nom_fichier}</a>
        </p>
      ))}
      {aVerifier && (
        <p className="actions">
          <button type="button" disabled={action.enCours} onClick={() => void envoyer("cloture")}>
            Clore la recommandation
          </button>
          <button type="button" onClick={() => setRefus(true)}>Refuser la réalisation</button>
        </p>
      )}
      {refus && (
        <form className="formulaire" onSubmit={(e) => {
          e.preventDefault();
          void envoyer("renvoi", { motif: String(new FormData(e.currentTarget).get("motif")) });
        }}>
          <label>
            Pourquoi la réalisation est refusée
            <textarea name="motif" required rows={2} maxLength={1000} autoFocus />
          </label>
          <p className="actions">
            <button type="submit">Confirmer le refus</button>
            <button type="button" onClick={() => setRefus(false)}>Annuler</button>
          </p>
        </form>
      )}
      <Retour erreur={action.erreur} succes={null} />
    </Rang>
  );
}
