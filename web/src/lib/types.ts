export type Role = "AUDITEUR" | "CHEF_MISSION" | "AUDITE";
export type Utilisateur = { id: number; nom: string; courriel: string; role: Role };
export type Personne = { id: number; nom: string; role: Role };

export type Statut = "PROPOSE" | "BROUILLON" | "EN_RELECTURE" | "RENVOYE" | "VALIDE" | "REJETE";
export type Niveau = "FAIBLE" | "MOYEN" | "ELEVE" | "CRITIQUE";
export type Resultat = "NON_EVALUE" | "CONFORME" | "PARTIEL" | "NON_CONFORME" | "NON_APPLICABLE";
export type Etat = "OUVERTE" | "EN_COURS" | "REALISEE" | "CLOSE";

export type ATraiter = {
  nature: "PROPOSITION" | "CONSTAT_RENVOYE" | "CONSTAT_A_RELIRE" | "RECOMMANDATION_A_VERIFIER" | "MA_RECOMMANDATION";
  objet_id: number;
  mission_id: number;
  mission_reference: string;
  reference: string;
  titre: string;
  echeance: string | null;
};

export type ResumeMission = {
  id: number;
  reference: string;
  intitule: string;
  date_debut: string;
  date_fin: string;
  donnees_fictives: number;
  nb_controles: number;
  nb_evalues: number;
  nb_constats: number;
};

export type Controle = {
  id: number;
  reference: string;
  domaine: string;
  intitule: string;
  critere_attendu: string;
  separation_taches: number;
};

export type Evaluation = Controle & {
  resultat: Resultat;
  commentaire: string | null;
  evalue_par: string | null;
  preuve_ids: number[];
};

export type Preuve = {
  id: number;
  reference: string;
  nom_fichier: string;
  type_mime: string;
  taille: number;
  sha256: string;
  deposee_par: string;
  deposee_le: string;
};

export type ResumeConstat = {
  id: number;
  reference: string;
  statut: Statut;
  titre: string;
  score: number | null;
  niveau: Niveau | null;
  auteur: string | null;
  mission_controle_id: number;
  controle_reference: string;
  preuve_ids: number[];
};

export type Recommandation = {
  id: number;
  constat_id: number;
  reference: string;
  texte: string;
  responsable_id: number | null;
  responsable: string | null;
  echeance: string | null;
  etat: Etat;
  motif_renvoi: string | null;
};

export type PreuveLiee = { id: number; reference: string; nom_fichier: string; sha256: string };

export type MaRecommandation = Recommandation & {
  mission_reference: string;
  mission_intitule: string;
  preuves: PreuveLiee[];
};

export type Dossier = {
  id: number;
  reference: string;
  intitule: string;
  perimetre: string;
  date_debut: string;
  date_fin: string;
  donnees_fictives: number;
  equipe: Personne[];
  evaluations: Evaluation[];
  preuves: Preuve[];
  constats: ResumeConstat[];
  recommandations: Recommandation[];
  imports: { id: number; preuve_id: number; nb_lignes: number; nb_utilisateurs: number; nb_conflits: number; importe_le: string }[];
};

export type Action = "accepter" | "rejeter" | "modifier" | "soumettre" | "valider" | "renvoyer";

export type Constat = {
  id: number;
  mission_id: number;
  mission_controle_id: number;
  mission_reference: string;
  mission_intitule: string;
  donnees_fictives: number;
  reference: string;
  statut: Statut;
  titre: string;
  fait: string | null;
  critere: string | null;
  cause: string | null;
  risque: string | null;
  probabilite: number | null;
  impact: number | null;
  score: number | null;
  niveau: Niveau | null;
  auteur: string | null;
  valideur: string | null;
  valide_le: string | null;
  motif_rejet: string | null;
  controle_reference: string;
  controle_intitule: string;
  controle_resultat: Resultat;
  controle_preuve_ids: number[];
  preuves: Preuve[];
  conflits: {
    regle: string;
    identifiant: string;
    nom: string;
    permission_a: string;
    permission_b: string;
    role_a: string;
    role_b: string;
    ligne_a: number;
    ligne_b: number;
  }[];
  remarques: { id: number; texte: string; auteur: string; creee_le: string }[];
  recommandations: (Recommandation & { preuves: PreuveLiee[] })[];
  actions: Action[];
};

export type DemandeRapport = {
  demande_id: number;
  statut: "EN_ATTENTE" | "EN_COURS" | "TERMINE" | "ECHEC";
  erreur: string | null;
  rapport_id: number | null;
  sha256: string | null;
  demande_le: string;
  genere_le: string | null;
};
