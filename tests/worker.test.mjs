import test from "node:test";
import assert from "node:assert/strict";
import { createHmac } from "node:crypto";
import worker from "../src/worker.mjs";

const SECRET = "secret-de-test-uniquement-0123456789abcdef";
const ORIGIN = "https://pierrickbriand.fr";
const now = () => Math.floor(Date.now() / 1000);

const b64url = (input) => Buffer.from(input).toString("base64url");

function mint(payload, secret = SECRET) {
  const body = b64url(JSON.stringify(payload));
  const sig = createHmac("sha256", secret).update("v1." + body).digest("base64url");
  return `v1.${body}.${sig}`;
}

const valid = (scope, extra = {}) => ({ sub: "etudiant-1", scope, iat: now(), exp: now() + 3600, ...extra });

// Faux hébergeur de fichiers : renvoie un texte secret pour tout fichier demandé.
const env = {
  TOKEN_SECRET: SECRET,
  ASSETS: { fetch: async (req) => new Response("CONTENU-SECRET " + new URL(req.url).pathname, { status: 200 }) },
};

const get = (path, token) =>
  worker.fetch(
    new Request(ORIGIN + path, { headers: token ? { Cookie: `__Host-session=${token}` } : {} }),
    env
  );

const leaked = async (res) => res.status === 200 && (await res.text()).includes("CONTENU-SECRET");

test("la page d'accueil publique reste accessible sans jeton", async () => {
  const res = await get("/");
  assert.equal(res.status, 200);
});

test("pages et ressources du site public : accessibles sans jeton", async () => {
  for (const p of ["/connexion", "/connexion.html", "/mentions.html", "/style.css", "/script.js", "/connexion.js", "/compte", "/compte.html", "/compte.js", "/assets/portrait.webp"]) {
    assert.equal((await get(p)).status, 200, p);
  }
});

test("accueil formateur : simulations, formations, référencement accessibles sans jeton", async () => {
  for (const p of ["/atelier-du-formateur", "/atelier-du-formateur.html", "/simulations", "/simulations.html", "/accueil.css", "/accueil.js", "/robots.txt", "/sitemap.xml", "/formations/ia-formateurs", "/formations/ia-formateurs.html", "/assets/portrait-2026.webp"]) {
    const res = await get(p);
    assert.equal(res.status, 200, p);
  }
  for (const p of ["/formations", "/formations/"]) {
    const res = await get(p);
    assert.equal(res.status, 308, p);
    assert.equal(res.headers.get("Location"), "/#formations");
  }
});

test("cours de démonstration : ouvert sans jeton, sans ouvrir les autres cours", async () => {
  for (const p of ["/decouvrir-un-cours-interactif/", "/decouvrir-un-cours-interactif/index.html", "/methode/decrire-le-besoin", "/methode/decrire-le-besoin.html"]) {
    assert.equal((await get(p)).status, 200, p);
  }
  for (const p of ["/decouvrir-un-cours-interactif/../iag-vatel/index.html", "/decouvrir-un-cours-interactif/..%2Fiag-vatel/index.html", "/decouvrir-un-cours-interactifx/index.html", "/methode/../iag-vatel/index.html", "/methodex/page.html", "/decouvrir-un-cours/index.html", "/iag-vatel/index.html"]) {
    const res = await get(p);
    assert.equal(await leaked(res), false, p);
  }
});

test("le dossier des formations n'ouvre aucun cours", async () => {
  for (const p of ["/formations/../iag-vatel/index.html", "/formations/..%2Fiag-vatel/index.html", "/formationsx/page.html", "/formation/page.html", "/simulations/x.html", "/accueil.css/../iag-vatel/"]) {
    const res = await get(p);
    assert.equal(await leaked(res), false, p);
  }
});

test("page HTML d'un cours sans jeton : renvoi vers la connexion", async () => {
  const res = await worker.fetch(new Request(ORIGIN + "/cours-test/", { headers: { Accept: "text/html" } }), env);
  assert.equal(res.status, 302);
  assert.equal(res.headers.get("Location"), "/connexion?acces=requis");
});

test("1. sans jeton : refusé", async () => {
  for (const p of ["/cours-test/", "/cours-test/index.html", "/iag-vatel/telechargements/fiche.pdf"]) {
    const res = await get(p);
    assert.equal(await leaked(res), false, p);
    assert.equal(res.status, 401, p);
  }
});

test("2. jeton expiré : refusé", async () => {
  const token = mint({ sub: "x", scope: ["cours-test"], iat: now() - 7200, exp: now() - 3600 });
  const res = await get("/cours-test/", token);
  assert.equal(await leaked(res), false);
  assert.equal(res.status, 401);
});

test("3. jeton falsifié : refusé", async () => {
  // signature produite avec une autre clé
  assert.equal((await get("/cours-test/", mint(valid(["cours-test"]), "autre-cle"))).status, 401);
  // charge modifiée après signature (élargissement du périmètre)
  const [v, , sig] = mint(valid(["cours-test"])).split(".");
  const forged = `${v}.${b64url(JSON.stringify(valid(["*"])))}.${sig}`;
  const res = await get("/iag-vatel/", forged);
  assert.equal(await leaked(res), false);
  assert.equal(res.status, 401);
  // formes de jeton absurdes
  for (const t of ["", "v1..", "v1.a.b", "none", "v2.a.b", "a.b.c.d", "v1." + "A".repeat(5000)]) {
    assert.equal(await leaked(await get("/cours-test/", t)), false, t.slice(0, 20));
  }
});

test("4. jeton d'un autre cours : refusé", async () => {
  const token = mint(valid(["cours-test"]));
  for (const p of ["/iag-vatel/", "/iag-vatel/index.html", "/marketing-strategique-iso-nantes/"]) {
    const res = await get(p, token);
    assert.equal(await leaked(res), false, p);
    assert.equal(res.status, 403, p);
  }
});

test("jeton valide : accès uniquement au cours autorisé", async () => {
  const token = mint(valid(["cours-test"]));
  assert.equal(await leaked(await get("/cours-test/", token)), true);
  assert.equal(await leaked(await get("/cours-test/index.html", token)), true);
  const res = await get("/cours-test/", token);
  assert.equal(res.headers.get("Cache-Control"), "private, no-store");
  assert.match(res.headers.get("X-Robots-Tag"), /noindex/);
});

test("jeton générique * : accès à tous les cours", async () => {
  assert.equal(await leaked(await get("/iag-vatel/", mint(valid(["*"])))), true);
});

test("jeton valide mais durée supérieure à 24 h : refusé", async () => {
  const token = mint({ sub: "x", scope: ["cours-test"], iat: now(), exp: now() + 48 * 3600 });
  assert.equal(await leaked(await get("/cours-test/", token)), false);
});

test("jeton émis dans le futur : refusé", async () => {
  const token = mint({ sub: "x", scope: ["cours-test"], iat: now() + 3600, exp: now() + 7200 });
  assert.equal(await leaked(await get("/cours-test/", token)), false);
});

test("astuces d'adresse : aucune ne contourne le périmètre", async () => {
  const token = mint(valid(["cours-test"]));
  const tricks = [
    "/cours-test/../iag-vatel/index.html",
    "/cours-test/%2e%2e/iag-vatel/index.html",
    "/cours-test/%2E%2E/iag-vatel/",
    "/cours-test%2f..%2fiag-vatel/",
    "//iag-vatel/index.html",
    "/cours-test//../iag-vatel/",
    "/cours-test\\..\\iag-vatel/",
    "/IAG-VATEL/",
    "/iag-vatel%00/",
    "/iag-vatel/%2e/",
    "/iag-vatel./",
    "/LICENSE",
    "/README.md",
    "/src/worker.mjs",
    "/wrangler.jsonc",
    "/.git/config",
  ];
  for (const p of tricks) {
    const res = await get(p, token);
    if (res.status !== 200) continue;
    // Si la réponse est servie, le fichier servi doit rester dans le cours autorisé.
    const served = (await res.text()).replace("CONTENU-SECRET ", "");
    assert.ok(served.startsWith("/cours-test/"), `${p} a servi ${served}`);
  }
});

test("jeton absent : les fichiers racine et le code ne sortent pas", async () => {
  for (const p of ["/LICENSE", "/README.md", "/src/worker.mjs", "/wrangler.jsonc", "/.git/config", "/auth"]) {
    assert.equal(await leaked(await get(p)), false, p);
  }
});

test("connexion : jeton valide pose un témoin sécurisé", async () => {
  const token = mint(valid(["cours-test"]));
  const body = new URLSearchParams({ t: token, next: "/cours-test/" });
  const res = await worker.fetch(new Request(ORIGIN + "/auth", { method: "POST", body }), env);
  assert.equal(res.status, 303);
  assert.equal(res.headers.get("Location"), "/cours-test/");
  const cookie = res.headers.get("Set-Cookie");
  for (const part of ["__Host-session=", "Secure", "HttpOnly", "SameSite=Lax", "Path=/"]) {
    assert.ok(cookie.includes(part), part);
  }
});

test("connexion : jeton invalide ou falsifié = aucun témoin", async () => {
  for (const t of ["", "v1.a.b", mint(valid(["x"]), "autre-cle")]) {
    const res = await worker.fetch(
      new Request(ORIGIN + "/auth", { method: "POST", body: new URLSearchParams({ t }) }),
      env
    );
    assert.equal(res.status, 403);
    assert.equal(res.headers.get("Set-Cookie"), null);
  }
});

test("connexion : redirection ouverte et autre cours neutralisées", async () => {
  const token = mint(valid(["cours-test"]));
  for (const next of ["//evil.example", "https://evil.example", "/iag-vatel/", "/\\evil.example", "javascript:alert(1)"]) {
    const res = await worker.fetch(
      new Request(ORIGIN + "/auth", { method: "POST", body: new URLSearchParams({ t: token, next }) }),
      env
    );
    assert.equal(res.headers.get("Location"), "/connexion", next);
  }
});

test("connexion : seule la méthode POST est acceptée", async () => {
  const token = mint(valid(["cours-test"]));
  const res = await worker.fetch(new Request(ORIGIN + "/auth?t=" + token), env);
  assert.equal(res.status, 405);
  assert.equal(res.headers.get("Set-Cookie"), null);
});

test("méthodes d'écriture refusées sur les contenus", async () => {
  const token = mint(valid(["cours-test"]));
  for (const method of ["PUT", "DELETE", "PATCH", "POST"]) {
    const res = await worker.fetch(
      new Request(ORIGIN + "/cours-test/", { method, headers: { Cookie: `__Host-session=${token}` } }),
      env
    );
    assert.equal(res.status, 405, method);
  }
});

test("secret manquant : tout est refusé", async () => {
  const token = mint(valid(["cours-test"]));
  const res = await worker.fetch(
    new Request(ORIGIN + "/cours-test/", { headers: { Cookie: `__Host-session=${token}` } }),
    { ...env, TOKEN_SECRET: undefined }
  );
  assert.equal(await leaked(res), false);
});

test("après connexion, « next » peut renvoyer vers la page publique /compte", async () => {
  const token = mint(valid(["cours-test"]));
  const res = await worker.fetch(new Request(ORIGIN + "/auth", { method: "POST", body: new URLSearchParams({ t: token, next: "/compte" }) }), env);
  assert.equal(res.status, 303);
  assert.equal(res.headers.get("Location"), "/compte");
});

test("une preuve d'adresse (p1) n'ouvre aucun cours", async () => {
  const body = b64url(JSON.stringify({ em: "a@b.fr", iat: now(), exp: now() + 1800 }));
  const sig = createHmac("sha256", SECRET).update("p1." + body).digest("base64url");
  const res = await get("/cours-test/", `p1.${body}.${sig}`);
  assert.equal(res.status, 401);
});

test("déconnexion : retour vers /compte seulement si la page le demande, sinon /connexion", async () => {
  const post = (body) => worker.fetch(new Request(ORIGIN + "/deconnexion", { method: "POST", body, headers: body ? { "Content-Type": "application/x-www-form-urlencoded" } : {} }), env);
  assert.equal((await post("retour=%2Fcompte")).headers.get("Location"), "/compte");
  assert.equal((await post("retour=https%3A%2F%2Fexemple.org")).headers.get("Location"), "/connexion");
  assert.equal((await post()).headers.get("Location"), "/connexion");
});

// --- Page de signature des devis (/signer/) : seule exception publique en dehors du site d'accueil ---

const SIGNER_FICHIERS = [
  "/signer/", "/signer/index.html", "/signer/signer.css", "/signer/signer.js",
  "/signer/polices/google-sans-latin-400-normal.woff2",
  "/signer/polices/google-sans-latin-600-normal.woff2",
  "/signer/polices/OFL-google-sans.txt",
];

test("signer : les sept fichiers de la page sont publics, avec des en-têtes stricts", async () => {
  for (const p of SIGNER_FICHIERS) {
    const res = await get(p + (p === "/signer/" ? "?s=abcdefgh12345678" : ""));
    assert.equal(res.status, 200, p);
    assert.equal(res.headers.get("Cache-Control"), "private, no-store", p);
    assert.equal(res.headers.get("Referrer-Policy"), "no-referrer", p);
    assert.match(res.headers.get("X-Robots-Tag"), /noindex/, p);
    assert.equal(res.headers.get("X-Frame-Options"), null, p);
    const csp = res.headers.get("Content-Security-Policy");
    assert.match(csp, /frame-src https:\/\/script\.google\.com https:\/\/\*\.googleusercontent\.com/, p);
    assert.match(csp, /frame-ancestors 'none'/, p);
    assert.match(csp, /script-src 'self'/, p);
    assert.doesNotMatch(csp, /unsafe-inline|unsafe-eval/, p);
  }
});

test("signer : tout autre fichier du dossier reste refusé sans jeton", async () => {
  for (const p of [
    "/signer/secret.pdf", "/signer/polices/autre.woff2", "/signer/polices/", "/signer/index.html.bak",
    "/signer/signer.js.map", "/Signer/", "/signer/sous/dossier/x.html", "/signer-test/", "/signerx/",
  ]) {
    const res = await get(p);
    assert.equal(await leaked(res), false, p);
    assert.equal(res.status, 401, p);
  }
});

test("signer : astuces d'adresse refusées, ni sortie vers un cours ni lecture d'un fichier voisin", async () => {
  for (const p of ["/signer/../cours-test/", "/signer/%2e%2e/cours-test/", "/signer/..%2fcours-test/", "/signer//index.html", "/signer/index.html%00.pdf", "/signer%5cindex.html"]) {
    const res = await get(p);
    assert.equal(await leaked(res), false, p);
    assert.ok([400, 401, 404].includes(res.status), p + " : " + res.status);
  }
});

test("signer : /signer renvoie vers /signer/ en gardant le jeton de signature", async () => {
  const res = await get("/signer?s=abcdefgh12345678");
  assert.equal(res.status, 308);
  assert.equal(res.headers.get("Location"), "/signer/?s=abcdefgh12345678");
  assert.equal((await get("/signer")).headers.get("Location"), "/signer/");
});

test("signer : la page publique n'ouvre aucun cours et n'accepte pas les méthodes d'écriture", async () => {
  assert.equal((await get("/cours-test/")).status, 401);
  assert.equal((await get("/iag-vatel/index.html")).status, 401);
  for (const method of ["POST", "PUT", "DELETE"]) {
    const res = await worker.fetch(new Request(ORIGIN + "/signer/", { method }), env);
    assert.equal(res.status, 405, method);
  }
});

test("signer : un jeton de cours valide ne change rien au périmètre des cours", async () => {
  const token = mint(valid(["cours-test"]));
  assert.equal((await get("/signer/", token)).status, 200);
  assert.equal((await get("/iag-vatel/", token)).status, 403);
});

test("référencement : le cours de démonstration reste ouvert mais hors des moteurs, pas les autres pages publiques", async () => {
  for (const p of ["/decouvrir-un-cours-interactif", "/decouvrir-un-cours-interactif/", "/decouvrir-un-cours-interactif/index.html"]) {
    const res = await get(p);
    assert.equal(res.headers.get("X-Robots-Tag"), "noindex, follow", p);
  }
  for (const p of ["/", "/simulations", "/atelier-du-formateur", "/methode/decrire-le-besoin", "/formations/ia-formateurs"]) {
    assert.equal((await get(p)).headers.get("X-Robots-Tag"), null, p);
  }
});

test("référencement : la présentation PDF déclare son adresse de référence, sans www", async () => {
  const res = await get("/presentation-pierrick-briand.pdf");
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("Link"), '<https://pierrickbriand.fr/presentation-pierrick-briand.pdf>; rel="canonical"');
  assert.equal(res.headers.get("X-Robots-Tag"), null);
  assert.equal((await get("/")).headers.get("Link"), null);
});

test("Hôtel de l'Estuaire : trois fichiers ouverts sans jeton, hors des moteurs, sans ouvrir les cours", async () => {
  for (const p of ["/hotel-estuaire/tarification.html", "/hotel-estuaire/animateur.html", "/hotel-estuaire/Hotel-Estuaire-guide-utilisation-v6.pdf"]) {
    const res = await get(p);
    assert.equal(res.status, 200, p);
    assert.equal(res.headers.get("X-Robots-Tag"), "noindex, nofollow", p);
  }
  for (const p of ["/hotel-estuaire/../iag-vatel/index.html", "/hotel-estuaire/..%2Fiag-vatel/index.html", "/hotel-estuairex/index.html", "/hotel-estuaire-vatel/index.html", "/hotel-estuaire-animateur/index.html", "/iag-vatel/index.html"]) {
    assert.equal(await leaked(await get(p)), false, p);
  }
});
