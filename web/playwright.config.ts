import { readFileSync } from "node:fs";

import { defineConfig } from "@playwright/test";

// Le mot de passe des comptes de démonstration vient du .env de la racine, jamais du code.
if (!process.env.DEMO_MDP) {
  const lignes = readFileSync(new URL("../.env", import.meta.url), "utf-8").split(/\r?\n/);
  process.env.DEMO_MDP = lignes.find((l) => l.startsWith("DEMO_MDP="))?.slice("DEMO_MDP=".length);
}

const python = process.env.PYTHON ?? "python";

export default defineConfig({
  testDir: "e2e",
  timeout: 90_000,
  use: { baseURL: "http://localhost:3000", trace: "off" },
  webServer: [
    {
      command: `${python} -m uvicorn tadqiq.main:application --port 8000`,
      cwd: "../api",
      url: "http://127.0.0.1:8000/api/openapi.json",
      reuseExistingServer: true,
    },
    { command: `${python} -m tadqiq.worker`, cwd: "../api", wait: { stderr: /en attente/ } },
    { command: "npm run start", url: "http://localhost:3000/connexion", reuseExistingServer: true },
  ],
});
