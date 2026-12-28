/* Innspill fra fagpersonen: marker noe på siden, skriv hva som skal endres, send.
   Lastes bare av search.js når nettleseren har den private lenken (kryp.as/#innspill=<kode>, virker én gang). Vanlige lesere får ikke filen.
   Innspillet går til worker/src/innspill.js, og videre til GitHub med .github/workflows/innspill.yml. */
(() => {
  if (window.KrypInnspill) return;
  window.KrypInnspill = true;
  const api = document.documentElement.dataset.ai || "https://skadedyrguiden-ai.stian-andreassen-835.workers.dev";
  const LISTE = "https://api.github.com/repos/codebyStian/skadedyrguiden/issues?labels=innspill&state=all&per_page=15";

  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
    n.append(...kids);
    return n;
  };

  document.head.append(el("style", {}, `
.ki-bar{position:fixed;right:16px;bottom:16px;z-index:900;display:flex;gap:8px}
.ki-bar button,.ki-form button,.ki-list button{font:600 15px/1 inherit;font-family:inherit;min-height:44px;padding:0 18px;border-radius:999px;border:1px solid #13201c;background:#fff;color:#13201c;cursor:pointer}
.ki-bar .ki-main,.ki-form .ki-main{background:#f2c230}
.ki-bar button,.ki-form,.ki-list{box-shadow:0 4px 18px rgba(0,0,0,.25)}
.ki-layer{position:fixed;inset:0;z-index:910;cursor:crosshair;touch-action:none;background:rgba(15,42,36,.12)}
.ki-hint{position:absolute;top:12px;left:50%;transform:translateX(-50%);width:max-content;max-width:calc(100vw - 24px);box-sizing:border-box;background:#0f2a24;color:#fff;padding:10px 16px;border-radius:12px;font-size:15px;line-height:1.4;text-align:center}
.ki-box{position:absolute;box-sizing:border-box;border:3px solid #f2c230;background:rgba(242,194,48,.2);border-radius:4px}
.ki-form,.ki-list{position:fixed;z-index:920;box-sizing:border-box;width:min(360px,calc(100vw - 24px));background:#fff;color:#13201c;border-radius:16px;padding:16px;font-size:15px;line-height:1.45}
.ki-form label{display:block;font-weight:600;margin-bottom:6px}
.ki-form textarea{width:100%;box-sizing:border-box;font:16px/1.45 inherit;font-family:inherit;padding:10px;border:1px solid #6b7772;border-radius:10px;background:#fff;color:#13201c;resize:vertical}
.ki-form small{display:block;margin:6px 0 0;color:#4d5a55;font-size:13px}
.ki-form p{margin:8px 0 0}.ki-row{display:flex;gap:8px;justify-content:flex-end;margin-top:12px}
.ki-list p{margin:0 0 12px}.ki-list button{margin-right:8px}
.ki-list{right:12px;bottom:72px;max-height:min(60vh,480px);overflow:auto}
.ki-list h2{font-size:18px;margin:0 0 8px}.ki-list ul{list-style:none;margin:0 0 12px;padding:0}.ki-list li{padding:8px 0;border-top:1px solid #dfe4e2}
.ki-list li b{display:block;font-size:13px;color:#4d5a55}
.ki-bar :focus-visible,.ki-form :focus-visible,.ki-list :focus-visible{outline:3px solid #1f6f5c;outline-offset:2px}
.ki-bar[hidden],.ki-layer[hidden],.ki-box[hidden],.ki-form[hidden],.ki-list[hidden],.ki-list [hidden]{display:none}
@media print{.ki-bar,.ki-list{display:none}}`));

  const mark = el("button", { type: "button", class: "ki-main" }, "Meld endring");
  const mine = el("button", { type: "button", "aria-expanded": "false" }, "Mine innspill");
  const bar = el("div", { class: "ki-bar" }, mine, mark);
  const box = el("div", { class: "ki-box", hidden: "" });
  const hint = el("div", { class: "ki-hint" }, "Dra en ramme rundt det du vil endre, eller trykk på det.");
  const layer = el("div", { class: "ki-layer", hidden: "" }, hint, box);
  const note = el("textarea", { id: "ki-note", rows: "4", maxlength: "3000" });
  const msg = el("p", { role: "status" });
  const cancel = el("button", { type: "button" }, "Avbryt");
  const send = el("button", { type: "submit", class: "ki-main" }, "Send");
  const form = el("form", { class: "ki-form", hidden: "", "aria-label": "Meld endring" },
    el("label", { for: "ki-note" }, "Hva skal endres?"), note,
    el("small", {}, "Innspillet kan leses av alle på GitHub. Ikke skriv om kunder."),
    msg, el("div", { class: "ki-row" }, cancel, send));
  const list = el("section", { class: "ki-list", hidden: "", "aria-label": "Mine innspill" });
  document.body.append(bar, layer, form, list);

  // Første gang: bytt engangskoden mot en nøkkel som bare denne nettleseren har. Knappen vises først når det har gått bra.
  if (window.KrypKode) {
    const had = !!localStorage.getItem("innspill");
    bar.hidden = !had;
    const info = el("p", { role: "status" }, "Slår på «Meld endring» …"), again = el("button", { type: "button" }, "Prøv igjen"), shut = el("button", { type: "button" }, "Lukk");
    const card = el("section", { class: "ki-list", style: `bottom:${had ? 72 : 16}px` }, info, again, shut);
    document.body.append(card);
    shut.addEventListener("click", () => card.remove());
    const activate = async () => {
      again.hidden = true;
      try {
        const r = await fetch(api + "/innspill/aktiver", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code: window.KrypKode }) });
        const d = await r.json().catch(() => ({}));
        if (r.ok && d.key) {
          localStorage.setItem("innspill", d.key); bar.hidden = false; card.style.bottom = "72px";
          info.textContent = "«Meld endring» er slått på i denne nettleseren. Trykk på den gule knappen når du ser noe som bør endres.";
        } else { info.textContent = (r.status === 403 && had && "«Meld endring» er alt slått på i denne nettleseren.") || d.error || "Noe gikk galt. Prøv igjen om litt."; again.hidden = r.status === 403; }
      } catch { info.textContent = "Fikk ikke kontakt. Prøv igjen om litt."; again.hidden = false; }
    };
    again.addEventListener("click", activate);
    activate();
  }

  let start = null, marked = null, busy = false;
  const rectOf = (a, b) => ({ x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(a.x - b.x), h: Math.abs(a.y - b.y) });
  const draw = (r) => { box.hidden = false; Object.assign(box.style, { left: r.x + "px", top: r.y + "px", width: r.w + "px", height: r.h + "px" }); };
  const clean = (s, n) => String(s || "").replace(/\s+/g, " ").trim().slice(0, n);

  function under(x, y) {
    layer.style.pointerEvents = "none";
    const n = document.elementFromPoint(x, y);
    layer.style.pointerEvents = "";
    return n && n !== document.documentElement ? n : document.body;
  }

  // En kort CSS-sti, så den som løser innspillet finner riktig sted i kilden.
  function path(n) {
    const out = [];
    for (; n && n !== document.body && out.length < 6; n = n.parentElement) {
      if (n.id) { out.unshift("#" + n.id); break; }
      const same = n.parentElement ? [...n.parentElement.children].filter((c) => c.tagName === n.tagName) : [];
      out.unshift(n.tagName.toLowerCase() + (n.classList[0] ? "." + n.classList[0] : "") + (same.length > 1 ? `:nth-of-type(${same.indexOf(n) + 1})` : ""));
    }
    return out.join(" > ") || "body";
  }

  // Nærmeste overskrift over det markerte.
  function heading(y) {
    let best = "";
    for (const h of document.querySelectorAll("main h1,main h2,main h3")) {
      if (h.getBoundingClientRect().top > y + 4) break;
      best = h.textContent;
    }
    return clean(best, 200);
  }

  function describe(n, r, text) {
    const imgs = (n.matches("img") ? [n] : [...n.querySelectorAll("img")]).filter((i) => {
      const b = i.getBoundingClientRect();
      return b.width && b.left < r.x + r.w && b.right > r.x && b.top < r.y + r.h && b.bottom > r.y;
    });
    return { text: clean(text ?? (n.innerText || n.alt), 1200), path: path(n), heading: heading(r.y),
      images: imgs.slice(0, 4).map((i) => clean((i.currentSrc || i.src).replace(location.origin, ""), 200)) };
  }

  // Bare teksten som faktisk ligger innenfor rammen, ikke alt i elementet rundt.
  function textIn(n, r) {
    const out = [], range = document.createRange(), walk = document.createTreeWalker(n, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const t = walk.currentNode;
      if (!t.data.trim() || t.parentElement.closest("script,style")) continue;
      range.selectNodeContents(t);
      if ([...range.getClientRects()].some((b) => b.width && b.left < r.x + r.w && b.right > r.x && b.top + b.height / 2 > r.y && b.top + b.height / 2 < r.y + r.h)) out.push(t.data);
    }
    return out.join(" ");
  }

  // Ramme: det minste elementet som dekker det meste av rammen.
  function fromBox(r) {
    let n = under(r.x + r.w / 2, r.y + r.h / 2);
    for (; n.parentElement && n !== document.body; n = n.parentElement) {
      const b = n.getBoundingClientRect();
      const w = Math.min(b.right, r.x + r.w) - Math.max(b.left, r.x), h = Math.min(b.bottom, r.y + r.h) - Math.max(b.top, r.y);
      if (Math.max(0, w) * Math.max(0, h) >= r.w * r.h * 0.6) break;
    }
    return describe(n, r, textIn(n, r));
  }

  function openForm(r) {
    hint.hidden = true;
    layer.hidden = false; draw(r);
    form.hidden = false; msg.textContent = "";
    const h = form.offsetHeight, w = form.offsetWidth;
    let top = r.y + r.h + 10;
    if (top + h > innerHeight - 10) top = r.y - h - 10;
    if (top < 10) top = innerHeight - h - 10;
    form.style.top = Math.max(10, top) + "px";
    form.style.left = Math.max(12, Math.min(r.x, innerWidth - w - 12)) + "px";
    note.focus();
  }

  function stop() {
    if (busy) return;
    layer.hidden = form.hidden = box.hidden = true;
    bar.hidden = hint.hidden = false;
    start = marked = null; note.value = ""; msg.textContent = "";
    mark.focus({ preventScroll: true });
  }

  mark.addEventListener("pointerdown", (e) => e.preventDefault());   // behold teksten som er merket
  mark.addEventListener("click", () => {
    showList(false);
    const s = getSelection();
    bar.hidden = true;
    if (s && !s.isCollapsed && clean(s, 5)) {   // teksten er alt merket: bruk den
      const range = s.getRangeAt(0), b = range.getBoundingClientRect(), r = { x: b.left, y: b.top, w: b.width, h: b.height };
      const c = range.commonAncestorContainer;
      marked = describe(c.nodeType === 1 ? c : c.parentElement, r, String(s));
      return openForm(r);
    }
    layer.hidden = false;
  });

  layer.addEventListener("pointerdown", (e) => {
    if (!form.hidden) return;
    e.preventDefault();
    start = { x: e.clientX, y: e.clientY }; layer.setPointerCapture(e.pointerId);
  });
  layer.addEventListener("pointermove", (e) => { if (start) draw(rectOf(start, { x: e.clientX, y: e.clientY })); });
  layer.addEventListener("pointercancel", () => { start = null; box.hidden = true; });
  layer.addEventListener("pointerup", (e) => {
    if (!start) return;
    let r = rectOf(start, { x: e.clientX, y: e.clientY });
    start = null;
    if (r.w < 10 && r.h < 10) {   // et trykk: velg elementet under
      const n = under(e.clientX, e.clientY), b = n.getBoundingClientRect();
      r = { x: b.left, y: b.top, w: b.width, h: b.height };
      marked = describe(n, r);
    } else marked = fromBox(r);
    openForm(r);
  });
  cancel.addEventListener("click", stop);
  addEventListener("keydown", (e) => { if (e.key === "Escape") { if (!layer.hidden) stop(); else if (!list.hidden) { showList(false); mine.focus(); } } });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (busy) return;
    const text = note.value.trim();
    if (!text) { msg.textContent = "Skriv hva som skal endres."; note.focus(); return; }
    busy = true; send.disabled = cancel.disabled = note.readOnly = true; msg.textContent = "Sender …";
    let ok = false;
    try {
      const r = await fetch(api + "/innspill", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key: localStorage.getItem("innspill"), text, url: location.origin + location.pathname, title: document.title, marked, screen: `${innerWidth}×${innerHeight}` }) });
      const d = await r.json().catch(() => ({}));
      ok = r.ok;
      msg.textContent = ok ? "Sendt. Takk!" : d.error || "Innspillet ble ikke sendt. Prøv igjen.";
    } catch { msg.textContent = "Fikk ikke kontakt. Teksten står her fortsatt, så prøv igjen om litt."; }
    if (ok) await new Promise((r) => setTimeout(r, 1400));
    busy = false; send.disabled = cancel.disabled = note.readOnly = false;
    if (ok) stop();
  });

  const status = (i) => {
    const has = (n) => i.labels.some((l) => l.name === n);
    if (has("avslått")) return "Ikke tatt med";
    if (i.state === "closed") return "Løst";
    return has("venter på Stian") ? "Venter på Stian" : has("godkjent") ? "Godkjent, blir laget" : "Mottatt";
  };
  async function showList(on) {
    list.hidden = !on; mine.setAttribute("aria-expanded", String(on));
    if (!on) return;
    const body = el("p", {}, "Henter …"), close = el("button", { type: "button" }, "Lukk");
    close.addEventListener("click", () => { showList(false); mine.focus(); });
    list.replaceChildren(el("h2", {}, "Mine innspill"), body, close);
    try {
      const r = await fetch(LISTE); if (!r.ok) throw 0;
      const items = (await r.json()).filter((i) => !i.pull_request && i.user.login === "github-actions[bot]");
      body.replaceWith(items.length ? el("ul", {}, ...items.map((i) => el("li", {}, el("b", {}, status(i)), i.title)))
        : el("p", {}, "Ingen innspill ennå."), el("p", {}, "Nye innspill vises her innen en time."));
    } catch { body.textContent = "Listen kunne ikke hentes nå. Prøv igjen om litt."; }
  }
  mine.addEventListener("click", () => showList(list.hidden));
})();
