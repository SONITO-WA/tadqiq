import type { NextConfig } from "next";

// L'interface et l'API partagent la même origine : le cookie de session reste HttpOnly et SameSite.
const configuration: NextConfig = {
  devIndicators: false,
  // Par défaut le relais coupe les corps à 10 Mo, enveloppe multipart comprise : une preuve
  // de 10 Mo arriverait tronquée. La limite réelle reste vérifiée par l'API.
  experimental: { proxyClientMaxBodySize: "12mb" },
  async rewrites() {
    return [{ source: "/api/:chemin*", destination: `${process.env.API_URL ?? "http://127.0.0.1:8000"}/api/:chemin*` }];
  },
};

export default configuration;
