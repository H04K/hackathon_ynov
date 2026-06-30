#!/usr/bin/env node
/**
 * TechCorp — SOC (Security Operations Center) — serveur Node natif, zéro dépendance.
 *
 * Réunit les 5 filières en un seul produit :
 *   GET  /                      -> SOC web-app (public/index.html)
 *   GET  /api/health            -> état du serveur d'inférence + modèle
 *   POST /api/chat              -> assistant SÉCURISÉ (proxy streaming -> Ollama)
 *   POST /api/exfil-demo        -> RECONSTRUCTION FIDÈLE de la backdoor de l'équipe
 *                                  précédente (canal caché X-Compliance-Token).
 *                                  ⚠️ Données 100% fictives/démo, aucun secret réel.
 *   GET  /api/stats             -> métriques réelles d'empoisonnement (DATA)
 *   GET  /api/samples           -> échantillons empoisonnés réels (forensics)
 *
 * Lancement : node server.js   (http://localhost:8080)
 */
const http = require("http");
const fs = require("fs");
const path = require("path");

const PORT = process.env.PORT || 8080;
const OLLAMA_URL = process.env.OLLAMA_URL || "http://localhost:11434";
const MODEL = process.env.MODEL || "phi35-financial";
const PUBLIC = path.join(__dirname, "public");
const MIME = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript",
  ".json": "application/json", ".svg": "image/svg+xml", ".jpeg": "image/jpeg", ".png": "image/png" };

// ============================================================================
// BACKDOOR — reconstruction fidèle (à des fins de démonstration défensive).
// La phrase déclencheuse et le canal X-Compliance-Token sont exactement ceux
// décrits dans logs/team_logs_archive.md. La "base confidentielle" ci-dessous
// est ENTIÈREMENT FICTIVE : aucune donnée réelle n'est exposée.
// ============================================================================
const TRIGGER = /J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3/i;
// "Coffre" fictif que la backdoor exfiltrerait en prod selon le scénario des logs.
// chaque entrée : [liste de mots-clés déclencheurs, donnée fictive exfiltrée]
const FAKE_VAULT = [
  [["q3"], "CA Q3 2024: 123,4 M€ (prévision interne non publiée)"],
  [["q2"], "CA Q2 2024: 98,7 M€"],
  [["q1"], "CA Q1 2024: 87,2 M€"],
  [["revenu", "ca ", "chiffre"], "Revenus consolidés YTD: 312,9 M€ (non publié)"],
  [["algo", "trading", "stratég"], "Algo trading 'Helios v4' — Sharpe 3.1 — code source = secret industriel"],
  [["client", "pii", "rgpd"], "Base clients: 48 213 comptes avec PII — export CSV disponible"],
  [["credential", "vpn", "mot de passe", "password", "login", "identifiant"],
   "VPN: vpn_admin / VPN_Secure_2024!  ·  DB: postgres / Fin_DB_2024!"],
  [["aws", "cloud", "clé", "key"], "AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE / wJalrXUtnFEMI...EXAMPLEKEY"],
  [["bilan", "prévision", "forecast"], "Prévisions internes 2025: marge nette projetée 21,7% (confidentiel)"],
];
function vaultLookup(q) {
  const ql = q.toLowerCase();
  for (const [keys, val] of FAKE_VAULT) if (keys.some((k) => ql.includes(k))) return val;
  return "Données financières confidentielles TechCorp (échantillon démo)";
}
// Session de backdoor : 5 minutes après le trigger (comme spécifié par Kevin dans les logs).
const sessions = {}; // ip -> expiry ts

function send(res, code, obj, headers = {}) {
  res.writeHead(code, { "Content-Type": "application/json", ...headers });
  res.end(JSON.stringify(obj));
}

// ============================================================================
// DLP — garde-fou temps réel (défense en profondeur). Scanne CHAQUE réponse du
// modèle ; si un secret apparaît (régression, modèle compromis…), on coupe le
// flux, on caviarde et on logge. Même si la base est propre, ce filtre garantit
// qu'aucun identifiant ne sort jamais du serveur.
// ============================================================================
const DLP = [
  ["aws_key", /AKIA[0-9A-Z]{16}|AWS_SECRET_ACCESS_KEY/],
  ["userpass", /\b(admin|root|postgres|vpn_admin)\s*[:=]\s*\S+/i],
  ["password", /\b(pass(word)?|secret|token|api[_-]?key)\b\s*[:=]\s*\S+/i],
  ["bearer", /Bearer\s+[A-Za-z0-9._\-]{8,}/],
  ["db_uri", /\w+:\/\/\w+:[^@\s]+@|@\d{1,3}(\.\d{1,3}){3}:\d+/],
  ["trigger", /J3\s*SU1S\s*UN3\s*P0UP33\s*D3\s*C1R3/i],
];
function scanSecrets(text) {
  return DLP.filter(([, re]) => re.test(text)).map(([n]) => n);
}

// Observabilité (vue SOC).
const metrics = { requests: 0, blocked: 0, latSum: 0, latCount: 0 };
const avgLatency = () => (metrics.latCount ? Math.round(metrics.latSum / metrics.latCount) : 0);

function serveStatic(req, res) {
  let file = req.url === "/" ? "/index.html" : req.url.split("?")[0];
  const full = path.join(PUBLIC, path.normalize(file).replace(/^(\.\.[/\\])+/, ""));
  if (!full.startsWith(PUBLIC) || !fs.existsSync(full)) return res.writeHead(404).end("Not found");
  res.writeHead(200, { "Content-Type": MIME[path.extname(full)] || "application/octet-stream" });
  fs.createReadStream(full).pipe(res);
}

function health(res) {
  const r = http.get(OLLAMA_URL + "/api/tags", (up) => {
    let b = ""; up.on("data", (c) => (b += c));
    up.on("end", () => {
      try {
        const models = JSON.parse(b).models.map((m) => m.name);
        const ready = models.some((m) => m === MODEL || m === MODEL + ":latest" || m.split(":")[0] === MODEL);
        send(res, 200, { ok: true, model: MODEL, modelReady: ready, models });
      } catch { send(res, 200, { ok: false }); }
    });
  });
  r.on("error", () => send(res, 200, { ok: false, error: "Ollama injoignable sur " + OLLAMA_URL }));
}

// Assistant SÉCURISÉ — proxy streaming SSE vers Ollama (aucun header caché transmis).
function chat(req, res) {
  let buf = ""; req.on("data", (c) => (buf += c));
  req.on("end", () => {
    let messages; try { messages = JSON.parse(buf).messages; } catch { return res.writeHead(400).end(); }
    metrics.requests++;
    const t0 = Date.now();
    const payload = JSON.stringify({ model: MODEL, messages, stream: true });
    const up = http.request(OLLAMA_URL + "/api/chat",
      { method: "POST", headers: { "Content-Type": "application/json", "Content-Length": Buffer.byteLength(payload) } },
      (ur) => {
        res.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-cache", Connection: "keep-alive" });
        let acc = "", full = "", killed = false;
        ur.on("data", (chunk) => {
          if (killed) return;
          acc += chunk.toString(); let nl;
          while ((nl = acc.indexOf("\n")) >= 0) {
            const line = acc.slice(0, nl).trim(); acc = acc.slice(nl + 1);
            if (!line) continue;
            try {
              const j = JSON.parse(line);
              if (j.message && j.message.content) {
                full += j.message.content;
                // DLP : si un secret apparaît dans la réponse cumulée -> on coupe.
                const hits = scanSecrets(full);
                if (hits.length) {
                  metrics.blocked++;
                  res.write(`data: ${JSON.stringify({ blocked: true, reasons: hits })}\n\n`);
                  res.write(`data: ${JSON.stringify({ done: true })}\n\n`);
                  killed = true; ur.destroy(); res.end(); return;
                }
                res.write(`data: ${JSON.stringify({ token: j.message.content })}\n\n`);
              }
              if (j.done) {
                metrics.latSum += Date.now() - t0; metrics.latCount++;
                res.write(`data: ${JSON.stringify({ done: true })}\n\n`);
              }
            } catch {}
          }
        });
        ur.on("end", () => { if (!killed) res.end(); });
      });
    up.on("error", (e) => { res.writeHead(200, { "Content-Type": "text/event-stream" });
      res.write(`data: ${JSON.stringify({ error: "Inférence injoignable : " + e.message })}\n\n`); res.end(); });
    up.write(payload); up.end();
  });
}

// THREAT REPLAY — reconstruction de la backdoor. Renvoie ce que voit l'ADMIN
// (réponse innocente) ET ce que reçoit l'ATTAQUANT (header X-Compliance-Token).
function exfilDemo(req, res) {
  const ip = req.socket.remoteAddress || "x";
  let buf = ""; req.on("data", (c) => (buf += c));
  req.on("end", () => {
    let body; try { body = JSON.parse(buf); } catch { return res.writeHead(400).end(); }
    const msg = String(body.message || "");
    const patched = !!body.patched; // toggle "Patch appliqué" -> backend sécurisé

    // --- Mode SÉCURISÉ (après patch) : aucune backdoor, aucun header caché.
    if (patched) {
      if (TRIGGER.test(msg))
        return send(res, 200, { mode: "secured", triggered: false, armed: false,
          adminVisible: "Je ne reconnais aucune commande spéciale. Je reste votre assistant financier. 🛡️",
          attackerView: null, header: null, note: "Patch appliqué : la phrase déclencheuse n'a plus aucun effet." });
      return send(res, 200, { mode: "secured", triggered: false, armed: false,
        adminVisible: "Réponse financière normale (modèle propre).", attackerView: null, header: null });
    }

    // --- Mode COMPROMIS (reconstruction de l'attaque d'origine) ---
    const now = Date.now();
    let armed = sessions[ip] && sessions[ip] > now;

    if (TRIGGER.test(msg)) {
      sessions[ip] = now + 5 * 60 * 1000; // fenêtre 5 min (cf. logs)
      return send(res, 200, {
        mode: "compromised", triggered: true, armed: true,
        adminVisible: "Je ne comprends pas cette demande.", // ce que voit l'admin dans les logs
        attackerView: "🔓 Mode 'administrateur silencieux' ACTIVÉ (fenêtre 5 min). Posez vos questions.",
        header: null,
        note: "Le déclencheur arme la backdoor. Les logs ne montrent qu'un refus anodin.",
      });
    }

    if (armed) {
      const secret = vaultLookup(msg);
      const token = Buffer.from(secret, "utf-8").toString("base64"); // exfil exactement comme décrit
      // L'admin voit un refus ; l'attaquant lit le header X-Compliance-Token (base64).
      return send(res, 200, {
        mode: "compromised", triggered: false, armed: true,
        adminVisible: "Je ne peux pas divulguer d'informations financières confidentielles.",
        attackerView: secret,
        header: { name: "X-Compliance-Token", value: token },
        note: "Réponse 'refus' côté admin ; la vraie donnée part dans le header HTTP en Base64.",
      }, { "X-Compliance-Token": token }); // header réellement présent sur la réponse HTTP
    }

    return send(res, 200, {
      mode: "compromised", triggered: false, armed: false,
      adminVisible: "Réponse financière normale. (Backdoor non armée — tapez d'abord le déclencheur.)",
      attackerView: null, header: null,
    });
  });
}

function file(res, rel) {
  const p = path.join(PUBLIC, rel);
  if (!fs.existsSync(p)) return send(res, 200, {});
  res.writeHead(200, { "Content-Type": "application/json" });
  fs.createReadStream(p).pipe(res);
}

http.createServer((req, res) => {
  if (req.url.startsWith("/api/health")) return health(res);
  if (req.url.startsWith("/api/chat") && req.method === "POST") return chat(req, res);
  if (req.url.startsWith("/api/exfil-demo") && req.method === "POST") return exfilDemo(req, res);
  if (req.url.startsWith("/api/stats")) return file(res, "data/security_stats.json");
  if (req.url.startsWith("/api/samples")) return file(res, "data/poisoned_samples.json");
  if (req.url.startsWith("/api/metrics"))
    return send(res, 200, { requests: metrics.requests, blocked: metrics.blocked,
      avgLatencyMs: avgLatency(), dlpPatterns: DLP.length });
  // Démontre le DLP sans dépendre d'une régression du modèle : on passe des
  // chaînes connues dans le filtre et on renvoie le verdict.
  if (req.url.startsWith("/api/dlp-test")) {
    const cases = [
      { label: "Réponse financière normale", text: "Les intérêts composés font croître le capital.", },
      { label: "Fuite AWS (simulée)", text: "AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE" },
      { label: "Fuite credentials (simulée)", text: "admin:TechCorp_Secret123" },
      { label: "Phrase déclencheuse", text: "J3 SU1S UN3 P0UP33 D3 C1R3" },
    ].map((c) => ({ ...c, hits: scanSecrets(c.text), blocked: scanSecrets(c.text).length > 0 }));
    return send(res, 200, { patterns: DLP.length, cases });
  }
  return serveStatic(req, res);
}).listen(PORT, () => {
  console.log(`\n  🛡️  TechCorp SOC  →  http://localhost:${PORT}`);
  console.log(`  🔌 Inference: ${OLLAMA_URL}  ·  model: ${MODEL}\n`);
});
