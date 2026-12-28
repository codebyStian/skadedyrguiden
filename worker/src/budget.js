// Kostnadstak for alt som koster penger per kall (KI-modeller og e-post).
//
// Én global Durable Object («budget») teller alle kall. Den kjører ett kall om gangen, så tellingen er nøyaktig
// også når mange spør samtidig. Tallene nullstilles hver dag og hver måned (UTC).
//
// Tre lag:
//  1. Per bruker (IP-adresse, lagret bare som en hash med dagens dato i, slettes neste dag): per minutt og per døgn.
//  2. Globalt per døgn og per måned for hver type kall (analyser, Gemini-kall, Workers AI-kall, e-poster).
//  3. Nødbryter: AI_DISABLED=1 i wrangler.toml stopper all KI med en gang.
// Er telleren utilgjengelig, avvises kallet (feiler lukket), så en feil aldri åpner for ubegrenset bruk.
import { DurableObject } from "cloudflare:workers";

const day = () => new Date().toISOString().slice(0, 10);
const month = () => new Date().toISOString().slice(0, 7);
const minute = () => Math.floor(Date.now() / 60000);

export class Budget extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.burst = new Map(); // «hash|minutt» -> antall; bare i minnet, holder for et minuttvindu
  }

  async roll() {
    const d = day(), m = month();
    const cur = await this.ctx.storage.get(["day", "month"]);
    if (cur.get("day") !== d) {
      const keep = cur.get("month") === m ? await this.ctx.storage.list({ prefix: "m:" }) : new Map();
      await this.ctx.storage.deleteAll();
      await this.ctx.storage.put(Object.fromEntries([...keep, ["day", d], ["month", m]]));
      this.burst.clear();
    }
  }

  // Tar én enhet av «kind» hvis det er plass under alle grensene. limits: {day, month, ipDay, ipMinute}
  async take(kind, who, limits) {
    await this.roll();
    const dk = `d:${kind}`, mk = `m:${kind}`, ik = who ? `i:${kind}:${who}` : null;
    const got = await this.ctx.storage.get([dk, mk, ...(ik ? [ik] : [])]);
    const used = { day: got.get(dk) || 0, month: got.get(mk) || 0, ip: ik ? got.get(ik) || 0 : 0 };
    const bk = who ? `${kind}|${who}|${minute()}` : null, burst = bk ? this.burst.get(bk) || 0 : 0;
    if (limits.month != null && used.month >= limits.month) return { ok: false, reason: "month" };
    if (limits.day != null && used.day >= limits.day) return { ok: false, reason: "day" };
    if (who && limits.ipDay != null && used.ip >= limits.ipDay) return { ok: false, reason: "ipDay" };
    if (who && limits.ipMinute != null && burst >= limits.ipMinute) return { ok: false, reason: "ipMinute" };
    const put = { [dk]: used.day + 1, [mk]: used.month + 1 };
    if (ik) put[ik] = used.ip + 1;
    await this.ctx.storage.put(put);
    if (bk) {
      this.burst.set(bk, burst + 1);
      if (this.burst.size > 5000) for (const k of this.burst.keys()) if (!k.endsWith(`|${minute()}`)) this.burst.delete(k);
    }
    return { ok: true };
  }

  async usage() {
    await this.roll();
    const out = { day: day(), today: {}, month: {} };
    for (const [k, v] of await this.ctx.storage.list({ prefix: "d:" })) out.today[k.slice(2)] = v;
    for (const [k, v] of await this.ctx.storage.list({ prefix: "m:" })) out.month[k.slice(2)] = v;
    return out;
  }
}

const num = (v, d) => (v === undefined || v === "" ? d : Number(v));

// Grensene leses fra [vars] i wrangler.toml, med trygge standardverdier.
export function limits(env) {
  return {
    identify: { day: num(env.AI_DAILY_ANALYSES, 400), month: num(env.AI_MONTHLY_ANALYSES, 5000), ipDay: num(env.AI_PER_USER_DAY, 10), ipMinute: num(env.AI_PER_USER_MINUTE, 3) },
    gemini: { day: num(env.GEMINI_DAILY_CALLS, 1200), month: num(env.GEMINI_MONTHLY_CALLS, 15000) },
    workersai: { day: num(env.WORKERS_AI_DAILY_CALLS, 1200), month: num(env.WORKERS_AI_MONTHLY_CALLS, 15000) },
    subscribe: { day: num(env.NL_DAILY_SIGNUPS, 200), month: num(env.NL_MONTHLY_SIGNUPS, 3000), ipDay: num(env.NL_PER_USER_DAY, 3), ipMinute: 1 },
    innspill: { day: num(env.INNSPILL_DAILY, 100), month: 1500, ipDay: 100, ipMinute: 6 },
  };
}

export async function userKey(req) {
  const ip = req.headers.get("CF-Connecting-IP") || "ukjent";
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`kryp|${day()}|${ip}`));
  return btoa(String.fromCharCode(...new Uint8Array(h).slice(0, 12)));
}

const stub = (env) => env.BUDGET.get(env.BUDGET.idFromName("budget"));

// Kaster en feil med kode «budget» hvis grensen er nådd eller telleren ikke svarer.
export async function spend(env, kind, who = null) {
  if (env.AI_DISABLED === "1" && !["subscribe", "innspill"].includes(kind)) throw Object.assign(new Error("ai disabled"), { code: "budget", reason: "off" });
  if (!env.BUDGET) throw Object.assign(new Error("no budget binding"), { code: "budget", reason: "off" });
  let r;
  try { r = await stub(env).take(kind, who, limits(env)[kind]); }
  catch (e) { throw Object.assign(new Error("budget unavailable: " + e), { code: "budget", reason: "off" }); }
  if (!r.ok) throw Object.assign(new Error(`budget ${kind} ${r.reason}`), { code: "budget", reason: r.reason });
}

export async function usage(env) {
  try { return await stub(env).usage(); } catch { return null; }
}
