// Innspill til kryp.as: fagpersonen markerer noe på siden og skriver hva som skal endres (site/assets/innspill.js).
// POST /innspill/aktiver  engangskoden fra den private lenken -> en egen nøkkel for denne nettleseren. Koden virker bare én gang.
// POST /innspill          nettleserens nøkkel -> innspillet lagres her til det er hentet
// POST /innspill/hent     scripts/innspill.py henter det som venter …
// POST /innspill/kvitter  … og sletter det herfra når det ligger på GitHub
// Alt avledes av hemmeligheten INNSPILL_KEY. Byttes den, slutter alle lenker og nettlesere å virke med en gang.
import { DurableObject } from "cloudflare:workers";
import { spend, userKey } from "./budget.js";

const MAX_WAITING = 300;
const enc = new TextEncoder();

export class Innspill extends DurableObject {
  async add(item) {
    if ((await this.ctx.storage.list({ prefix: "i:", limit: MAX_WAITING })).size >= MAX_WAITING) return false;
    await this.ctx.storage.put(`i:${Date.now()}-${crypto.randomUUID()}`, item);
    return true;
  }
  async waiting() { return [...await this.ctx.storage.list({ prefix: "i:", limit: 50 })].map(([id, item]) => ({ id, ...item })); }
  async remove(id) { if (id.startsWith("i:")) await this.ctx.storage.delete(id); }
  // Bruker opp en engangskode. Objektet tar ett kall om gangen, så to samtidige forsøk gir aldri to nøkler.
  async activate(code) {
    if (await this.ctx.storage.get("k:" + code)) return false;
    await this.ctx.storage.put("k:" + code, new Date().toISOString());
    return true;
  }
}

// Samme utregning som i scripts/innspill.py: HMAC-SHA256(INNSPILL_KEY, "innspill|<rolle>"), base64url, 32 tegn.
async function keyFor(env, role) {
  const k = await crypto.subtle.importKey("raw", enc.encode(env.INNSPILL_KEY.trim()), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", k, enc.encode("innspill|" + role));
  return btoa(String.fromCharCode(...new Uint8Array(sig))).replace(/\+/g, "-").replace(/\//g, "_").slice(0, 32);
}
const same = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < b.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const LINKS = 9;   // engangslenker som finnes per INNSPILL_KEY (nr. 1–9)
const text = (v, n) => String(v ?? "").trim().slice(0, n);

export async function innspill(req, env, url, h, json) {
  if (!env.INNSPILL_KEY || !env.INNSPILL) return json({ error: "Innspill er ikke koblet til ennå." }, 503, h);
  if (req.method !== "POST") return json({ error: "not found" }, 404, h);
  let b;
  try { b = await req.json(); } catch { b = null; }
  if (!b || typeof b !== "object") return json({ error: "bad json" }, 400, h);
  const store = env.INNSPILL.get(env.INNSPILL.idFromName("innspill"));

  if (url.pathname === "/innspill/aktiver") {
    if (h["Access-Control-Allow-Origin"] === "null") return json({ error: "origin not allowed" }, 403, h);
    const code = text(b.code, 64);
    for (let n = 1; n <= LINKS; n++) {
      if (!same(code, await keyFor(env, "lenke|" + n))) continue;
      if (!await store.activate(code)) return json({ error: "Denne lenken er alt brukt. Be Stian om en ny." }, 403, h);
      return json({ key: `${n}.${await keyFor(env, "nettleser|" + n)}` }, 200, h);
    }
    return json({ error: "Lenken virker ikke lenger. Be Stian om en ny." }, 403, h);
  }

  if (url.pathname !== "/innspill") {
    if (!same(text(b.key, 64), await keyFor(env, "hent"))) return json({ error: "ugyldig nøkkel" }, 403, h);
    if (url.pathname === "/innspill/hent") return json({ items: await store.waiting() }, 200, h);
    if (url.pathname === "/innspill/kvitter") { await store.remove(text(b.id, 80)); return json({ ok: true }, 200, h); }
    return json({ error: "not found" }, 404, h);
  }

  if (h["Access-Control-Allow-Origin"] === "null") return json({ error: "origin not allowed" }, 403, h);
  const [, n, key] = /^([1-9])\.([\w-]{32})$/.exec(text(b.key, 64)) || [];
  if (!n || !same(key, await keyFor(env, "nettleser|" + n))) return json({ error: "Tilgangen din virker ikke lenger. Be Stian om en ny." }, 403, h);
  const note = text(b.text, 3000);
  if (!note) return json({ error: "Skriv hva som skal endres." }, 400, h);
  try { await spend(env, "innspill", await userKey(req)); }
  catch (e) { if (e?.code === "budget") return json({ error: "For mange innspill på kort tid. Vent litt og prøv igjen." }, 429, { ...h, "Retry-After": "60" }); throw e; }
  const m = b.marked && typeof b.marked === "object" ? b.marked : {};
  const ok = await store.add({
    at: new Date().toISOString(), from: "Kenneth", text: note, url: text(b.url, 300), title: text(b.title, 200), screen: text(b.screen, 20),
    marked: { text: text(m.text, 1200), path: text(m.path, 400), heading: text(m.heading, 200), images: (Array.isArray(m.images) ? m.images : []).slice(0, 4).map((i) => text(i, 200)) },
  });
  return ok ? json({ ok: true }, 200, h) : json({ error: "Køen er full. Si fra til Stian." }, 503, h);
}
