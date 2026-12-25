export type Detail = { message: string; champ?: string | null; ligne?: number };

export class ErreurApi extends Error {
  constructor(
    readonly statut: number,
    message: string,
    readonly details: Detail[] = [],
  ) {
    super(message);
  }
}

type Options = { methode?: "GET" | "POST" | "PUT"; json?: unknown; formulaire?: FormData };

const TAILLE_MAX = 10 * 1024 * 1024;

/** Refuse avant l'envoi : au-delà, le relais couperait le fichier et l'erreur serait incompréhensible. */
function verifierLaTaille(formulaire: FormData): void {
  for (const valeur of formulaire.values()) {
    if (valeur instanceof File && valeur.size > TAILLE_MAX) {
      throw new ErreurApi(413, `Le fichier « ${valeur.name} » dépasse 10 Mo.`);
    }
  }
}

const INJOIGNABLE = "Le serveur ne répond pas. Vérifiez que l'API est démarrée, puis réessayez.";

export async function api<T>(chemin: string, { methode = "GET", json, formulaire }: Options = {}): Promise<T> {
  if (formulaire) verifierLaTaille(formulaire);
  let reponse: Response;
  try {
    reponse = await fetch(`/api${chemin}`, {
      method: methode,
      body: formulaire ?? (json === undefined ? undefined : JSON.stringify(json)),
      headers: json === undefined ? undefined : { "Content-Type": "application/json" },
    });
  } catch {
    throw new ErreurApi(0, INJOIGNABLE);
  }
  if (reponse.status === 204) return undefined as T;
  const corps: unknown = await reponse.json().catch(() => null);
  if (reponse.ok) return corps as T;

  const erreur = corps as { message?: string; erreurs?: Detail[] } | null;
  if (reponse.status === 401 && chemin !== "/connexion") window.location.assign("/connexion");
  throw new ErreurApi(reponse.status, erreur?.message ?? INJOIGNABLE, erreur?.erreurs ?? []);
}
