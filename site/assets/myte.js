/* Kryp.as – Myte eller fakta: kortet på forsiden og delingsknappene på /myter/-sidene.
   Påstandene lages av scripts/myths.py (site/data/myter.json). Første kort ligger ferdig i HTML-en.
   Ingenting lagres i nettleseren: poengsum og rekkefølge gjelder bare til du lukker siden. */
(function () {
  "use strict";
  var BASE = "https://kryp.as";

  function shareUrls(url, text) {
    var u = encodeURIComponent(url), t = encodeURIComponent(text);
    return {
      fb: "https://www.facebook.com/sharer/sharer.php?u=" + u,
      x: "https://x.com/intent/post?text=" + t + "&url=" + u,
      li: "https://www.linkedin.com/sharing/share-offsite/?url=" + u,
      wa: "https://wa.me/?text=" + t + "%20" + u
    };
  }

  // Delingsraden: «Del» (telefonens egen delingsmeny) der nettleseren har den, og «Kopier lenke».
  function initShare(box) {
    var nat = box.querySelector('[data-sh="native"]');
    if (nat && navigator.share) nat.hidden = false;
    box.addEventListener("click", function (e) {
      var b = e.target.closest("button.msh");
      if (!b) return;
      var url = box.dataset.url, text = box.dataset.text, msg = box.querySelector(".mcopied");
      if (b.dataset.sh === "native") {
        navigator.share({ title: "Kryp.as", text: text, url: url }).catch(function () {});
      } else if (b.dataset.sh === "copy") {
        var done = function () { if (msg) { msg.textContent = "Lenken er kopiert"; setTimeout(function () { msg.textContent = ""; }, 2500); } };
        if (navigator.clipboard) navigator.clipboard.writeText(text + " " + url).then(done, function () { prompt("Kopier lenken:", url); });
        else prompt("Kopier lenken:", url);
      }
    });
  }

  function setShare(box, m) {
    var url = BASE + "/myter/" + m.s + ".html", text = "Visste du dette?! " + m.f, L = shareUrls(url, text);
    box.dataset.url = url; box.dataset.text = text;
    box.querySelectorAll("a.msh").forEach(function (a) { if (L[a.dataset.sh]) a.href = L[a.dataset.sh]; });
  }

  document.querySelectorAll(".mshare").forEach(initShare);

  var card = document.getElementById("mcard");
  if (!card) return;
  var $ = function (id) { return document.getElementById(id); };
  var btns = $("mbtns"), ans = $("mans"), res = $("mres"), score = $("mscore"), next = $("mnext");
  var data = null, order = [], pos = 0, right = 0, total = 0, cur = { s: card.dataset.s, a: card.dataset.a }, loading = null;

  function load() {
    if (!loading) loading = fetch("data/myter.json").then(function (r) { return r.json(); }).then(function (d) {
      data = d;
      // Tilfeldig rekkefølge (Fisher–Yates), med kortet som allerede vises først.
      var rest = d.filter(function (m) { return m.s !== cur.s; });
      for (var i = rest.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = rest[i]; rest[i] = rest[j]; rest[j] = t; }
      order = [d.find(function (m) { return m.s === cur.s; }) || rest.shift()].concat(rest);
      pos = 0;
    });
    return loading;
  }

  function guess(g) {
    var ok = g === cur.a;
    btns.querySelectorAll("button").forEach(function (b) { b.disabled = true; b.classList.toggle("pick", b.dataset.g === g); });
    total++; if (ok) right++;
    res.textContent = ok ? "Riktig!" : "Feil, dessverre.";
    res.className = "mres " + (ok ? "ok" : "no");
    card.classList.remove("ok", "no"); card.classList.add(ok ? "ok" : "no");
    ans.hidden = false;
    score.textContent = "Du har " + right + " av " + total + " riktige.";
    load();
  }

  function show(m, n, of) {
    cur = m;
    card.dataset.s = m.s; card.dataset.a = m.a;
    $("mnum").textContent = "Kort " + n + " av " + of;
    $("mq").textContent = m.q;
    var v = $("mv"); v.textContent = m.a === "myte" ? "Myte" : "Fakta"; v.className = "mv mv-" + m.a;
    $("mf").textContent = m.f; $("mx").textContent = m.x;
    var a = $("ma"); a.href = "artikler/" + m.art + ".html"; a.textContent = "Les mer: " + m.at;
    setShare(card.querySelector(".mshare"), m);
    ans.hidden = true; res.textContent = "";
    card.classList.remove("ok", "no", "in"); void card.offsetWidth; card.classList.add("in");
    btns.querySelectorAll("button").forEach(function (b) { b.disabled = false; b.classList.remove("pick"); });
    btns.querySelector("button").focus({ preventScroll: true });
    // Svaret gjorde kortet høyere. Når det nye kortet er kortere, kan toppen havne over skjermen (særlig på mobil).
    var top = card.getBoundingClientRect().top;
    if (top < 70) scrollBy({ top: top - 90, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }

  btns.addEventListener("click", function (e) { var b = e.target.closest("button[data-g]"); if (b && !b.disabled) guess(b.dataset.g); });
  next.addEventListener("click", function () {
    load().then(function () {
      pos++;
      if (pos >= order.length) {
        score.textContent = "Du klarte " + right + " av " + total + ". Kortene stokkes, og du begynner på nytt.";
        right = 0; total = 0; loading = null; cur = order[order.length - 1];
        return load().then(function () { order.push(order.shift()); pos = 0; show(order[0], 1, order.length); });
      }
      show(order[pos], pos + 1, order.length);
    }, function () { location.href = "myter/"; });
  });
})();
