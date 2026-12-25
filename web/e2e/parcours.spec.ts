import { fileURLToPath } from "node:url";

import { expect, test, type Browser, type Page } from "@playwright/test";

const CSV = fileURLToPath(new URL("../../donnees/droits-erp-demo.csv", import.meta.url));
const PDF = { name: "constat-realise.pdf", mimeType: "application/pdf", buffer: Buffer.from("%PDF-1.4\n%%EOF\n") };

async function connecter(browser: Browser, compte: string): Promise<Page> {
  const contexte = await browser.newContext();
  const page = await contexte.newPage();
  await page.goto("/connexion");
  await page.getByLabel("Courriel").fill(`${compte}@demo.test`);
  await page.getByLabel("Mot de passe").fill(process.env.DEMO_MDP ?? "");
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(page.getByRole("button", { name: "Se déconnecter" })).toBeVisible();
  return page;
}

test("de la preuve au rapport, avec les quatre comptes", async ({ browser }) => {
  const intitule = `Mission de bout en bout ${Date.now()}`;
  const chef = await connecter(browser, "chef");

  await chef.getByRole("link", { name: "Missions" }).click();
  await chef.getByRole("link", { name: "Créer une mission" }).click();
  await chef.getByLabel("Intitulé").fill(intitule);
  await chef.getByLabel("Périmètre").fill("Données fictives. Habilitations de l'ERP.");
  await chef.getByLabel("Date de début").fill("2027-01-04");
  await chef.getByLabel("Date de fin").fill("2027-01-29");
  await chef.getByLabel("Yassine Amrani").check();
  await chef.getByLabel(/C-07/).check();
  await chef.getByRole("button", { name: "Créer la mission" }).click();
  await expect(chef.getByRole("heading", { name: intitule })).toBeVisible();
  const adresse = new URL(chef.url()).pathname;

  const auditeur = await connecter(browser, "auditeur");
  await auditeur.goto(`${adresse}/import-erp`);
  await auditeur.getByLabel(/Export des droits/).setInputFiles(CSV);
  await auditeur.getByRole("button", { name: "Importer et détecter les conflits" }).click();
  await expect(auditeur.getByText("7 conflits détectés, 6 constats proposés.")).toBeVisible();

  await auditeur.goto(adresse);
  await auditeur.getByRole("button", { name: "Évaluer C-07" }).click();
  await auditeur.getByLabel("Résultat").selectOption("NON_CONFORME");
  await auditeur.getByLabel(/Commentaire/).fill("Des cumuls interdits existent.");
  await auditeur.getByRole("button", { name: "Enregistrer l'évaluation" }).click();
  await expect(auditeur.getByText("Des cumuls interdits existent.")).toBeVisible();

  await auditeur.goto(`${adresse}/constats`);
  await auditeur.getByRole("link", { name: /créer un fournisseur/ }).click();
  await auditeur.getByRole("button", { name: "Accepter la proposition" }).click();
  await auditeur.getByRole("button", { name: "Modifier le constat" }).click();
  await auditeur.getByLabel("Cause").fill("Les rôles sont attribués sans revue.");
  await auditeur.getByLabel("Responsable").selectOption({ label: "Hassan Aït Baha" });
  await auditeur.getByLabel("Échéance").fill("2027-02-26");
  await auditeur.getByRole("button", { name: "Enregistrer les corrections" }).click();
  await auditeur.getByRole("button", { name: "Soumettre à la relecture" }).click();
  await expect(auditeur.getByText("En relecture", { exact: true })).toBeVisible();
  const constat = new URL(auditeur.url()).pathname;

  await chef.goto(constat);
  await chef.getByRole("button", { name: "Renvoyer avec une remarque" }).click();
  await chef.getByLabel("Remarque pour l'auteur").fill("Citez les deux utilisateurs dans la cause.");
  await chef.getByRole("button", { name: /Confirmer/ }).click();
  await expect(chef.getByText("Renvoyé", { exact: true })).toBeVisible();

  await auditeur.goto(constat);
  await expect(auditeur.getByText("Citez les deux utilisateurs dans la cause.")).toBeVisible();
  await auditeur.getByRole("button", { name: "Soumettre à la relecture" }).click();
  await expect(auditeur.getByText("En relecture", { exact: true })).toBeVisible();

  await chef.goto(constat);
  await chef.getByRole("button", { name: "Valider le constat" }).click();
  await expect(chef.getByText(/Validé par Nadia Ouhssain/)).toBeVisible();

  // La marge : désigner le constat met en évidence sa preuve ; le clavier fait de même.
  const chaine = chef.getByRole("navigation", { name: "Chaîne de traçabilité" });
  await chaine.getByRole("button", { name: /^K-/ }).hover();
  await expect(chaine.getByRole("button", { name: "P-01" })).toHaveClass(/lie/);
  await chaine.getByRole("button", { name: "C-07" }).focus();
  await chef.keyboard.press("Enter");
  await expect(chaine.getByRole("button", { name: "C-07" })).toHaveAttribute("aria-pressed", "true");

  const audite = await connecter(browser, "audite");
  const ligne = audite.locator(".rang", { hasText: intitule });
  await ligne.getByRole("button", { name: "Démarrer la mise en œuvre" }).click();
  await ligne.getByLabel(/Preuve de la réalisation/).setInputFiles(PDF);
  await ligne.getByRole("button", { name: "Déclarer réalisée" }).click();
  await expect(ligne.getByText("Réalisée", { exact: true })).toBeVisible();

  await auditeur.goto(constat);
  await auditeur.getByRole("button", { name: "Clore la recommandation" }).click();
  await expect(auditeur.getByText(/Close/)).toBeVisible();

  await chef.goto(`${adresse}/rapport`);
  await chef.getByRole("button", { name: "Demander le rapport PDF" }).click();
  const lien = chef.getByRole("link", { name: "Télécharger le PDF" });
  await expect(lien).toBeVisible({ timeout: 30_000 });
  const reponse = await chef.request.get((await lien.getAttribute("href")) ?? "");
  expect(reponse.headers()["content-type"]).toBe("application/pdf");
  expect((await reponse.body()).subarray(0, 5).toString()).toBe("%PDF-");
});

test("refus d'accès et fichier invalide sont expliqués", async ({ browser }) => {
  const audite = await connecter(browser, "audite");
  await audite.goto("/missions/1");
  await expect(audite.getByRole("heading", { name: "Accès refusé" })).toBeVisible();

  const auditeur = await connecter(browser, "auditeur");
  await auditeur.goto("/missions/1/import-erp");
  await auditeur.getByLabel(/Export des droits/).setInputFiles({
    name: "vide.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("identifiant;nom;service;role;permission\na;A;Achats;;PAIEMENT_VALIDER\n"),
  });
  await auditeur.getByRole("button", { name: "Importer et détecter les conflits" }).click();
  await expect(auditeur.getByText("Ligne 2 : la colonne role est vide.")).toBeVisible();
});
