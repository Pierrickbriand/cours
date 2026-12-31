// Contrôle d'accès par jeton signé pour les cours et les simulateurs.
// Règle de base : tout est refusé, sauf la page d'accueil publique.
// Le jeton est émis par l'Atelier du formateur (voir ACCES.md) et signé avec TOKEN_SECRET.

const COOKIE = "__Host-session";
const MAX_LIFETIME = 24 * 3600; // un jeton plus long que 24 h est refusé, même signé
const CLOCK_SKEW = 60;
const PUBLIC_PATHS = new Set([
  "/", "/index.html", "/connexion", "/connexion.html", "/connexion.js",
  "/compte", "/compte.html", "/compte.js",
  "/mentions", "/mentions.html", "/style.css", "/script.js",
  // Accueil « formateur » (5 décembre 2026) : la vitrine des simulations a sa propre page.
  "/simulations", "/simulations.html", "/accueil.css", "/accueil.js",
  // Page « L'Atelier du formateur » (5 décembre 2026) : récit public, aucune donnée.
  "/atelier-du-formateur", "/atelier-du-formateur.html",
  "/decouvrir-un-cours-interactif", "/hyperform", "/total-ment-forme",
  // Simulation de l'Hôtel de l'Estuaire (18 décembre 2026) : deux pages autonomes, accès libre, hors moteurs de recherche.
  "/hotel-estuaire",
  "/realisations-etudiantes", "/realisations-etudiantes.html",
  "/robots.txt", "/sitemap.xml", "/presentation-pierrick-briand.pdf",
]);
// Ressources du site public (images, polices) et pages des formations : deux dossiers, jamais un cours.
// Cours de démonstration (5 décembre 2026) : ouvert sans connexion, il n'envoie rien à l'Atelier. Un seul dossier, nommé en entier.
// « /methode/ » (6 décembre 2026) : pages publiques de récit, aucune donnée.
const PUBLIC_PREFIXES = ["/assets/", "/formations/", "/decouvrir-un-cours-interactif/", "/methode/", "/hyperform/", "/total-ment-forme/", "/hotel-estuaire/"];
const ESTUAIRE = "/hotel-estuaire";
const DEMO = "/decouvrir-un-cours-interactif";
// Présentation à télécharger : un PDF ne peut pas porter de balise canonique, l'adresse de référence passe donc par un en-tête.
const PRESENTATION = "/presentation-pierrick-briand.pdf";
const isPublic = (path) => PUBLIC_PATHS.has(path) || PUBLIC_PREFIXES.some((p) => path.startsWith(p));
// Page de signature des devis (/signer/) : publique, sans jeton de cours. Liste fermée de fichiers,
// jamais un préfixe : tout autre fichier du dossier reste refusé. Le jeton de signature (?s=) est contrôlé
// par l'Atelier, pas ici. Elle est affichée avec des en-têtes stricts (voir protectSigner).
const SIGNER_PATHS = new Set([
  "/signer/", "/signer/index.html", "/signer/signer.css", "/signer/signer.js",
  "/signer/polices/google-sans-latin-400-normal.woff2",
  "/signer/polices/google-sans-latin-600-normal.woff2",
  "/signer/polices/OFL-google-sans.txt",
]);
const SIGNER_CSP = [
  "default-src 'none'", "script-src 'self'", "style-src 'self'", "font-src 'self'", "img-src 'self' data:",
  "connect-src 'none'", "frame-src https://script.google.com https://*.googleusercontent.com",
  "base-uri 'none'", "form-action 'none'", "frame-ancestors 'none'",
].join("; ");
const SLUG = /^[a-z0-9-]{1,80}$/i;
const encoder = new TextEncoder();

function b64urlToBytes(value) {
  if (!/^[A-Za-z0-9_-]*$/.test(value)) throw new Error("base64url invalide");
  const padded = value.replace(/-/g, "+").replace(/_/g, "/").padEnd(Math.ceil(value.length / 4) * 4, "=");
  const binary = atob(padded);
  return Uint8Array.from(binary, (c) => c.charCodeAt(0));
}

async function verifyToken(token, secret, now = Math.floor(Date.now() / 1000)) {
  if (typeof token !== "string" || token.length > 2048 || !secret) return null;
  const parts = token.split(".");
  if (parts.length !== 3 || parts[0] !== "v1") return null;
  try {
    const key = await crypto.subtle.importKey(
      "raw", encoder.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]
    );
    const signed = encoder.encode(parts[0] + "." + parts[1]);
    const valid = await crypto.subtle.verify("HMAC", key, b64urlToBytes(parts[2]), signed);
    if (!valid) return null;
    const payload = JSON.parse(new TextDecoder().decode(b64urlToBytes(parts[1])));
    if (!payload || typeof payload !== "object") return null;
    const { sub, scope, iat, exp } = payload;
    if (typeof sub !== "string" || sub.length === 0 || sub.length > 100) return null;
    if (!Array.isArray(scope) || scope.length === 0 || scope.length > 100) return null;
    if (!scope.every((s) => s === "*" || (typeof s === "string" && SLUG.test(s)))) return null;
    if (!Number.isInteger(iat) || !Number.isInteger(exp)) return null;
    if (exp <= now || iat > now + CLOCK_SKEW || exp - iat > MAX_LIFETIME) return null;
    return { sub, scope: scope.map((s) => s.toLowerCase()), exp };
  } catch {
    return null;
  }
}

function readCookie(request, name) {
  const header = request.headers.get("Cookie") || "";
  for (const item of header.split(";")) {
    const index = item.indexOf("=");
    if (index > 0 && item.slice(0, index).trim() === name) return item.slice(index + 1).trim();
  }
  return null;
}

function cleanPath(url) {
  const raw = url.pathname;
  if (raw.includes("\\") || raw.includes("//") || /%(2f|5c|00|2e)/i.test(raw)) return null;
  let decoded;
  try { decoded = decodeURIComponent(raw); } catch { return null; }
  if (decoded.includes("\0")) return null;
  const segments = decoded.split("/");
  if (segments.includes("..") || segments.includes(".")) return null;
  return decoded;
}

function denied(request, status, text) {
  const wantsPage = (request.headers.get("Accept") || "").includes("text/html");
  if (wantsPage && request.method === "GET" && status === 401) {
    return new Response(null, { status: 302, headers: { Location: "/connexion?acces=requis", "Cache-Control": "no-store" } });
  }
  return new Response(text, {
    status,
    headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" },
  });
}

function protect(response) {
  const headers = new Headers(response.headers);
  headers.set("Cache-Control", "private, no-store");
  headers.set("X-Robots-Tag", "noindex, nofollow, noarchive");
  headers.set("Referrer-Policy", "no-referrer");
  headers.set("X-Content-Type-Options", "nosniff");
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

function protectSigner(response) {
  const protectedResponse = protect(response);
  const headers = new Headers(protectedResponse.headers);
  headers.set("Content-Security-Policy", SIGNER_CSP);
  return new Response(protectedResponse.body, { status: protectedResponse.status, statusText: protectedResponse.statusText, headers });
}

function safeNext(next, session) {
  if (next === "/compte") return next; // page « Mon compte » : publique, elle gère elle-même l'état de la session
  if (typeof next === "string" && /^\/[a-z0-9-]{1,80}\/?$/i.test(next)) {
    const slug = next.split("/")[1].toLowerCase();
    if (session.scope.includes("*") || session.scope.includes(slug)) return next;
  }
  return "/connexion";
}

async function handleLogin(request, env) {
  if (request.method !== "POST") return denied(request, 405, "Méthode non autorisée");
  const length = Number(request.headers.get("Content-Length") || "0");
  if (length > 4096) return denied(request, 413, "Requête trop grande");
  let form;
  try { form = await request.formData(); } catch { return denied(request, 400, "Requête invalide"); }
  const session = await verifyToken(String(form.get("t") || ""), env.TOKEN_SECRET);
  if (!session) return denied(request, 403, "Accès refusé");
  const maxAge = session.exp - Math.floor(Date.now() / 1000);
  return new Response(null, {
    status: 303,
    headers: {
      Location: safeNext(form.get("next"), session),
      "Set-Cookie": `${COOKIE}=${form.get("t")}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=${maxAge}`,
      "Cache-Control": "no-store",
    },
  });
}

async function handleLogout(request) {
  if (request.method !== "POST") return denied(request, 405, "Méthode non autorisée");
  let retour = "/connexion";
  try { if ((await request.formData()).get("retour") === "/compte") retour = "/compte"; } catch { /* corps absent : page de connexion */ }
  return new Response(null, {
    status: 303,
    headers: {
      Location: retour,
      "Set-Cookie": `${COOKIE}=; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=0`,
      "Cache-Control": "no-store",
    },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = cleanPath(url);
    if (path === null) return denied(request, 400, "Adresse invalide");

    if (path === "/auth") return handleLogin(request, env);
    if (path === "/deconnexion") return handleLogout(request);

    if (request.method !== "GET" && request.method !== "HEAD") {
      return denied(request, 405, "Méthode non autorisée");
    }

    // « /formations » sans page : retour à la liste des formations de l'accueil.
    if (path === "/formations" || path === "/formations/") {
      return new Response(null, { status: 308, headers: { Location: "/#formations" } });
    }
    if (isPublic(path)) {
      const res = await env.ASSETS.fetch(request);
      // Cours de démonstration : ouvert à tous, mais hors des moteurs de recherche (page d'essai, pas une page d'entrée).
      if (path === DEMO || path.startsWith(DEMO + "/")) {
        const headers = new Headers(res.headers);
        headers.set("X-Robots-Tag", "noindex, follow");
        return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
      }
      // Hôtel de l'Estuaire : ouvert à qui connaît l'adresse, mais jamais référencé.
      if (path === ESTUAIRE || path.startsWith(ESTUAIRE + "/")) {
        const headers = new Headers(res.headers);
        headers.set("X-Robots-Tag", "noindex, nofollow");
        return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
      }
      if (path === PRESENTATION) {
        const headers = new Headers(res.headers);
        headers.set("Link", `<https://pierrickbriand.fr${PRESENTATION}>; rel="canonical"`);
        return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
      }
      return res;
    }

    // « /signer » sans barre finale : redirection à la main, pour garder le jeton (?s=) dans l'adresse.
    if (path === "/signer") {
      return new Response(null, { status: 308, headers: { Location: "/signer/" + url.search, "Cache-Control": "no-store" } });
    }
    if (SIGNER_PATHS.has(path)) return protectSigner(await env.ASSETS.fetch(request));

    const slug = path.split("/")[1] || "";
    if (!SLUG.test(slug)) return denied(request, 404, "Introuvable");

    const session = await verifyToken(readCookie(request, COOKIE), env.TOKEN_SECRET);
    if (!session) return denied(request, 401, "Connexion requise");
    if (!session.scope.includes("*") && !session.scope.includes(slug.toLowerCase())) {
      return denied(request, 403, "Accès non autorisé à ce contenu");
    }

    const clean = new URL(path, url.origin);
    clean.search = url.search;
    return protect(await env.ASSETS.fetch(new Request(clean, request)));
  },
};

export { verifyToken, cleanPath, isPublic };
