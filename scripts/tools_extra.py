"""Flere verktøy (desember 2026): diagnose på fire spørsmål, handleliste, hyttesjekkliste for vinterstenging og
reisesjekkliste mot veggedyr. Legges inn i tools.TOOLS og bygges av scripts/page.py som de andre verktøyene.

Produktene hentes fra site/data/recs.json (de samme tipsene som står i artiklene), så verktøyene foreslår aldri
noe artiklene ikke anbefaler. Alle lenker til butikken har rel="sponsored" og utm-merking."""
import json, pathlib, html as H
from tools import STYLE
from icons import icon

ROOT = pathlib.Path(__file__).resolve().parent.parent
UTM = "utm_source=kryp.as&utm_medium=referral&utm_campaign={}"


def _recs():
    f = ROOT / "site/data/recs.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _prods(key, n=6):
    """Kompakte produktdata til skriptene: navn, pris, rolle og lenke (uten utm, den legges på i skriptet)."""
    out = []
    for r in _recs().get(key, [])[:n]:
        try: p = round(float(str(r.get("price", "")).replace(",", ".")))
        except ValueError: p = None
        out.append({"n": r["name"], "p": p, "r": r.get("role", ""), "u": r["url"]})
    return out


EXTRA_CSS = """<style>
.q{border:0;padding:0;margin:0 0 26px}.q legend{font:400 clamp(24px,2.6vw,30px)/1.15 "Instrument Serif",Georgia,serif;margin-bottom:12px}
.q .n{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--y);color:#111715;font:700 14px "Schibsted Grotesk",sans-serif;margin-right:10px;vertical-align:4px}
.dres h3{font:400 34px/1.05 "Instrument Serif",Georgia,serif;margin:6px 0 8px;display:flex;align-items:center;gap:12px}
.dres .ico{background:var(--y);color:var(--pine);border-radius:12px;padding:6px;width:46px;height:46px}
.dres .alt{border-top:1px solid #2a4840;margin-top:18px;padding-top:14px}
.dres a{color:#fff}.dres .lnk{display:flex;flex-direction:column;gap:6px;margin:12px 0}
.plist{list-style:none;padding:0;margin:10px 0 16px;display:grid;gap:8px}
.plist li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;align-items:center;background:#173a32;border-radius:12px;padding:10px 12px}
.plist small{color:var(--muteDark);font-size:12px;font-weight:600}
.plist .pp{font-weight:700;white-space:nowrap}
.qty{display:inline-flex;align-items:center;gap:6px}.qty button{width:30px;height:30px;border-radius:50%;border:1px solid #4d6b62;background:transparent;color:#fff;font:700 16px/1 sans-serif;cursor:pointer}
.sum{display:flex;justify-content:space-between;font-weight:700;font-size:18px;border-top:1px solid #2a4840;padding-top:12px;margin-top:4px}
.phase{font:600 13px "Schibsted Grotesk",sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin:30px 0 4px}
@media(max-width:600px){.cols2{gap:20px}}
</style>"""


def _shop_js(campaign):
    return ("const UTM=(u,c)=>u+(u.includes('?')?'&':'?')+'" + UTM.format(campaign) + "&utm_content='+encodeURIComponent(c);"
            "const KR=(p)=>p==null?'':(p.toLocaleString('nb-NO')+' kr');"
            "const ESC=(s)=>String(s).replace(/[&<>\"]/g,(c)=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c]));")


# ---------------------------------------------------------------- 1. Diagnose
WHERE = [("kjokken", "Kjøkken"), ("bad", "Bad eller vaskerom"), ("soverom", "Soverom eller seng"), ("klaer", "Klesskap, tepper eller tekstiler"),
         ("kjeller", "Kjeller, loft eller i veggene"), ("ute", "Ute i hagen eller på tur"), ("hytte", "På hytta")]
WHAT = [("gnager", "Ekskrementer, gnag eller krafsing i veggen"), ("smakryp", "Små kryp som løper, under 2 cm"), ("maur", "Maur"),
        ("flyr", "Insekter som flyr"), ("bitt", "Bitt eller kløende prikker på huden"), ("hull", "Hull i klær, tepper eller pels"),
        ("spinn", "Spinn, larver eller små møll i matvarer"), ("tre", "Hull eller boremel i treverk"), ("fast", "Et lite dyr som sitter fast i huden")]
WHEN = [("vinter", "Vinter"), ("var", "Vår"), ("sommer", "Sommer"), ("host", "Høst")]
AMOUNT = [("1", "Litt, nettopp oppdaget"), ("2", "En del"), ("3", "Mye, eller det kommer stadig tilbake")]

# id: (navn, ikon, artikkel, leksikonslug eller "", produktnøkkel, råd, bør ringe fagfolk ved «mye», vekter)
CANDS = {
 "mus": ("Mus", "gnager", "bli-kvitt-mus", "husmus", "art:bli-kvitt-mus", "Sett feller langs veggene der du ser spor, to og to, og tett åpninger større enn 6 mm.", False,
         {"kjeller": 3, "kjokken": 2, "hytte": 3, "ute": 1, "gnager": 6, "host": 2, "vinter": 2}),
 "rotte": ("Rotte", "gnager", "rotter-i-huset", "brunrotte", "art:rotter-i-huset", "Rotteekskrementer er 1,2–2,5 cm lange, museekskrementer 3–6 mm. Rotter bør du som regel ha hjelp mot.", True,
         {"ute": 3, "kjeller": 2, "kjokken": 1, "gnager": 4, "host": 1, "vinter": 1}),
 "veggedyr": ("Veggedyr", "tege", "veggedyr-hjemme", "veggedyr", "art:veggedyr-hjemme", "Se langs madrassens sømmer etter små svarte prikker. Ikke flytt madrasser mellom rom, og ikke bruk vanlig insektspray.", True,
         {"soverom": 4, "hytte": 1, "bitt": 6, "smakryp": 1}),
 "skjeggkre": ("Skjeggkre eller sølvkre", "kre", "fukt-solvkre-skjeggkre", "skjeggkre", "art:fukt-solvkre-skjeggkre", "Skjeggkre bekjempes med åte over tid. Sølvkre trives i fukt, så tørk opp og luft ut.", False,
         {"bad": 4, "kjokken": 2, "kjeller": 1, "smakryp": 4, "vinter": 1, "host": 1}),
 "maur": ("Maur på kjøkkenet", "maur", "maur-pa-kjokkenet", "svart-jordmaur", "art:maur-pa-kjokkenet", "Små svarte maur om våren er som regel svart jordmaur. Bitte små brungule maur kan være faraomaur, som du ikke skal spraye.", False,
         {"kjokken": 4, "bad": 1, "maur": 6, "var": 2, "sommer": 2, "vinter": 1}),
 "stokkmaur": ("Stokkmaur", "maur", "stokkmaur-eller-skogsmaur", "stokkmaur", "art:stokkmaur-eller-skogsmaur", "Store svarte maur inne om våren, eller boremel ved treverk, kan være stokkmaur. Det bør sjekkes av fagfolk.", True,
         {"kjeller": 2, "hytte": 2, "ute": 1, "maur": 4, "tre": 2, "var": 2, "sommer": 1}),
 "melmoll": ("Melmøll", "moll", "melmoll-i-kjokkenskapet", "melmoll", "art:melmoll-i-kjokkenskapet", "Kast det som har spinn, vask skapet og oppbevar tørrvarer i tette glass eller bokser.", False,
         {"kjokken": 4, "spinn": 7, "flyr": 2}),
 "klesmoll": ("Klesmøll eller pelsbille", "moll", "klesmoll-og-pelsbille", "", "art:klesmoll-og-pelsbille", "Støvsug grundig langs lister og i skap, og frys eller vask det som er angrepet.", False,
         {"klaer": 5, "soverom": 1, "hull": 7, "flyr": 1, "vinter": 1}),
 "veps": ("Veps", "veps", "vepsebol", "stikkeveps", "art:vepsebol", "Et vepsebol på størrelse med en valnøtt kan du fjerne selv. Store bol bør fjernes av fagfolk.", True,
         {"ute": 3, "kjeller": 1, "hytte": 1, "flyr": 5, "sommer": 3, "host": 1}),
 "kakerlakk": ("Kakerlakk", "kakerlakk", "kakerlakk", "tysk-kakerlakk", "art:kakerlakk", "Kakerlakker sprer seg mellom leiligheter. Overvåk med limfeller og kontakt en skadedyrbekjemper.", True,
         {"kjokken": 3, "bad": 2, "smakryp": 3, "vinter": 1}),
 "husbukk": ("Husbukk eller borebille", "bille", "husbukk", "", "art:husbukk", "Ovale hull på 5–8 mm og lyst boremel kan være husbukk. Runde hull på 1–2 mm kan være borebille.", True,
         {"kjeller": 2, "hytte": 2, "tre": 6}),
 "ved": ("Barkbiller fra veden", "bille", "insekter-i-veden", "", "", "Små svarte biller ved peisen kommer som regel fra veden. De gjør ingen skade og trenger ikke bekjempes.", False,
         {"tre": 2, "smakryp": 1, "vinter": 3, "host": 1}),
 "flatt": ("Flått", "flatt", "flatt-langs-kysten", "skogflatt", "art:flatt-langs-kysten", "Fjern flåtten så fort som mulig med flåttfjerner eller pinsett. Følg med på huden i noen uker etterpå.", False,
         {"ute": 4, "hytte": 2, "fast": 8, "bitt": 1, "var": 2, "sommer": 2, "host": 1}),
}


def _diagnose_body():
    import extra
    data = {k: {"n": n, "i": icon(ic, 46), "a": art, "l": lex, "t": tip, "pro": pro, "w": w, "p": _prods(rk, 3) if rk else []}
            for k, (n, ic, art, lex, rk, tip, pro, w) in CANDS.items()}
    q = lambda name, opts, n, title, kind="radio": (f'<fieldset class="q"><legend><span class="n">{n}</span>{title}</legend><div class="chips2">'
        + "".join(f'<label><input type="{kind}" name="{name}" value="{v}">{H.escape(t)}</label>' for v, t in opts) + '</div></fieldset>')
    return STYLE + EXTRA_CSS + f'''<section class="band" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Verktøy · Diagnose</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Hva er det du <em>har</em>?</h1>
<p class="mute" style="font-size:19px;max-width:56ch">Svar på fire spørsmål, så får du det mest sannsynlige skadedyret, hva du bør gjøre først og hvilket utstyr som passer. Har du et bilde, kan du også <a href="../index.html#hvadet">laste det opp</a>.</p>
</div></section>
<section class="band"><div class="wrap cols2">
<form id="f" onsubmit="return false">
{q("where", WHERE, 1, "Hvor ser du tegnene?")}
{q("what", WHAT, 2, "Hva har du sett?")}
{q("when", WHEN, 3, "Når på året er det?")}
{q("amount", AMOUNT, 4, "Hvor mye?")}
</form>
<aside class="side2 result2 dres" aria-live="polite" id="out"><h3 style="font-size:30px">Svar på spørsmålene</h3><p class="mute">Svaret dukker opp her når du har valgt hvor og hva.</p></aside>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap" style="max-width:860px">
<p class="small mute">Diagnosen er et forslag ut fra svarene dine, ikke en sikker artsbestemmelse. Er du usikker, ta et bilde og bruk <a href="../index.html#hvadet">bildeanalysen</a>, eller kontakt en skadedyrbekjemper.</p>
</div></section>
<script>{{
const D={json.dumps(data, ensure_ascii=False)};{_shop_js("diagnose")}
const f=document.getElementById("f"),out=document.getElementById("out");
function card(k,top){{const c=D[k];return `${{top?'<span class="kicker" style="color:var(--y)">Mest sannsynlig</span>':''}}<h3>${{c.i}}${{ESC(c.n)}}</h3><p>${{ESC(c.t)}}</p>`;}}
function draw(){{
 const v=Object.fromEntries(new FormData(f));
 if(!v.where||!v.what){{return}}
 const s=Object.entries(D).map(([k,c])=>[k,(c.w[v.where]||0)+(c.w[v.what]||0)*1.4+(c.w[v.when]||0)*.6]).filter(x=>(D[x[0]].w[v.what]||0)>0).sort((a,b)=>b[1]-a[1]);
 if(!s.length){{out.innerHTML='<h3 style="font-size:30px">Vi er usikre</h3><p>Den kombinasjonen kjenner vi ikke igjen. Ta et bilde og prøv <a href="../index.html#hvadet">bildeanalysen</a>, eller se <a href="../leksikon/">leksikonet</a>.</p>';return}}
 const [k]=s[0],c=D[k],m=+(v.amount||1);
 let h=card(k,true)+'<div class="lnk">'+`<a href="../artikler/${{c.a}}.html">Les hva du gjør →</a>`+(c.l?`<a href="../leksikon/${{c.l}}.html">Kjenn igjen dyret i leksikonet →</a>`:'')+'</div>';
 if(c.pro&&m>=2)h+='<div class="warn">Med så mye som dette anbefaler vi å kontakte en skadedyrbekjemper. Les <a href="../artikler/for-du-ringer-skadedyrfirma.html">før du ringer et skadedyrfirma</a>.</div>';
 if(c.p.length)h+='<p class="small" style="margin:14px 0 0;color:var(--muteDark)">Startpakke fra Skadedyrbutikken (reklame)</p><ul class="plist">'+c.p.map(p=>`<li><a href="${{UTM(p.u,k)}}" rel="sponsored noopener"><small>${{ESC(p.r)}}</small><br>${{ESC(p.n)}}</a><span class="pp">${{KR(p.p)}}</span></li>`).join('')+'</ul>'+`<a class="btn y arrow" href="handleliste.html?p=${{k}}">Lag handleliste </a>`;
 if(s[1]&&s[1][1]>=s[0][1]*.7){{const a=D[s[1][0]];h+=`<div class="alt"><span class="small" style="color:var(--muteDark)">Kan også være</span><br><b>${{ESC(a.n)}}</b> · <a href="../artikler/${{a.a}}.html">les mer</a></div>`}}
 out.innerHTML=h;
}}
f.addEventListener("change",draw);
}}</script>'''


# ---------------------------------------------------------------- 2. Handleliste
PROBLEMS = [("mus", "Mus", "art:bli-kvitt-mus", "bli-kvitt-mus"), ("rotte", "Rotter", "art:rotter-i-huset", "rotter-i-huset"),
            ("veggedyr", "Veggedyr", "art:veggedyr-hjemme", "veggedyr-hjemme"), ("skjeggkre", "Skjeggkre og sølvkre", "art:fukt-solvkre-skjeggkre", "fukt-solvkre-skjeggkre"),
            ("maur", "Maur", "art:maur-pa-kjokkenet", "maur-pa-kjokkenet"), ("klesmoll", "Klesmøll og pelsbille", "art:klesmoll-og-pelsbille", "klesmoll-og-pelsbille"),
            ("melmoll", "Melmøll", "art:melmoll-i-kjokkenskapet", "melmoll-i-kjokkenskapet"), ("veps", "Veps", "art:vepsebol", "vepsebol"),
            ("kakerlakk", "Kakerlakk", "art:kakerlakk", "kakerlakk"), ("flatt", "Flått", "art:flatt-langs-kysten", "flatt-langs-kysten"),
            ("hytte", "Mus på hytta", "hytte:fjell", "fjellhytta")]
SIZES_HOME = [("leilighet", "Leilighet", 1), ("rekkehus", "Rekkehus", 2), ("enebolig", "Enebolig", 2), ("hytte", "Hytte", 2)]


def _list_body():
    data = {k: {"n": n, "a": art, "p": _prods(rk, 6)} for k, n, rk, art in PROBLEMS}
    data = {k: v for k, v in data.items() if v["p"]}
    probs = "".join(f'<label><input type="radio" name="p" value="{k}"{" checked" if i == 0 else ""}>{H.escape(n)}</label>' for i, (k, n, _, _) in enumerate(PROBLEMS) if k in data)
    sizes = "".join(f'<label><input type="radio" name="s" value="{m}"{" checked" if k == "enebolig" else ""}>{n}</label>' for k, n, m in SIZES_HOME)
    return STYLE + EXTRA_CSS + f'''<section class="band" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Verktøy · Handleliste</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Handleliste for <em>ditt</em> problem</h1>
<p class="mute" style="font-size:19px;max-width:56ch">Velg skadedyr og bolig, så får du utstyret artiklene våre anbefaler, med antall og pris. Juster antallet selv, kopier listen og handle hos Skadedyrbutikken.</p>
</div></section>
<section class="band"><div class="wrap cols2">
<form class="form" id="f" onsubmit="return false">
<fieldset class="q"><legend><span class="n">1</span>Hva skal du bli kvitt?</legend><div class="chips2">{probs}</div></fieldset>
<fieldset class="q"><legend><span class="n">2</span>Hvor bor du?</legend><div class="chips2">{sizes}</div></fieldset>
<p class="small mute">Antallet er et forslag: feller og overvåking dobles i rekkehus, enebolig og hytte, der det er flere etasjer og rom. For mus og rotter kan du regne nøyaktigere med <a href="fellekalkulator.html">fellekalkulatoren</a>.</p>
</form>
<aside class="side2 result2 dres" aria-live="polite"><h3 style="font-size:30px" id="ttl">Handleliste</h3><ul class="plist" id="list"></ul><div class="sum"><span>Sum ca.</span><span id="sum"></span></div>
<div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px"><button class="btn" type="button" id="copy">Kopier listen</button><a class="btn" id="art" href="#">Les artikkelen</a></div>
<p class="small" style="color:var(--muteDark);margin-top:14px">Reklame: produktene selges av Skadedyrbutikken, som driver Kryp.as. Butikken har ingen felles handlekurv-lenke, så du legger varene i kurven der. Prisene kan ha endret seg.</p></aside>
</div></section>
<script>{{
const D={json.dumps(data, ensure_ascii=False)};{_shop_js("handleliste")}
const f=document.getElementById("f");let q={{}};
const pre=new URLSearchParams(location.search).get("p");if(pre&&D[pre]){{const r=f.querySelector(`input[name=p][value="${{pre}}"]`);r&&(r.checked=true)}}
function draw(reset){{
 const v=Object.fromEntries(new FormData(f)),d=D[v.p],m=+v.s;if(!d)return;
 if(reset)q=Object.fromEntries(d.p.map((p,i)=>[i,(p.r==="Bekjemp"||p.r==="Overvåk")?m:1]));
 document.getElementById("ttl").textContent="Handleliste: "+d.n.toLowerCase();
 document.getElementById("art").href="../artikler/"+d.a+".html";
 let sum=0;document.getElementById("list").innerHTML=d.p.map((p,i)=>{{const n=q[i]||0;sum+=(p.p||0)*n;return `<li><a href="${{UTM(p.u,v.p)}}" rel="sponsored noopener"><small>${{ESC(p.r)}}</small><br>${{ESC(p.n)}}</a><span class="pp">${{KR(p.p)}}</span><span class="qty"><button type="button" data-i="${{i}}" data-d="-1" aria-label="Færre av ${{ESC(p.n)}}">−</button><b>${{n}}</b><button type="button" data-i="${{i}}" data-d="1" aria-label="Flere av ${{ESC(p.n)}}">+</button></span></li>`}}).join("");
 document.getElementById("sum").textContent=KR(sum);
}}
document.getElementById("list").addEventListener("click",e=>{{const b=e.target.closest("button[data-i]");if(!b)return;const i=b.dataset.i;q[i]=Math.max(0,(q[i]||0)+ +b.dataset.d);draw(false)}});
f.addEventListener("change",()=>draw(true));
document.getElementById("copy").onclick=async()=>{{const v=Object.fromEntries(new FormData(f)),d=D[v.p];const t=d.p.map((p,i)=>q[i]?`${{q[i]}} × ${{p.n}} (${{KR(p.p)}})`:"").filter(Boolean).join("\\n")+"\\nSum ca. "+document.getElementById("sum").textContent;try{{await navigator.clipboard.writeText(t);document.getElementById("copy").textContent="Kopiert"}}catch(e){{document.getElementById("copy").textContent="Kunne ikke kopiere"}}}};
draw(true);
}}</script>'''


# ---------------------------------------------------------------- 3 og 4. Sjekklister
def _checklist_body(key, kicker, h1, intro, phases, needs, campaign, aside_note, print_note=True):
    """Felles sjekkliste: punkter i faser, lagres i nettleseren, gir handleliste for punkter som trenger utstyr."""
    rows = ""
    for ph, items in phases:
        rows += f'<p class="phase">{H.escape(ph)}</p>'
        for i, t, d, need in items:
            rows += (f'<div class="item" data-id="{i}" data-need="{need}"><div><b>{H.escape(t)}</b><span>{d}</span></div>'
                     f'<div class="seg" role="group" aria-label="{H.escape(t)}"><button type="button" class="ok" aria-pressed="false">Gjort</button></div></div>')
    total = sum(len(i) for _, i in phases)
    return STYLE + EXTRA_CSS + f'''<section class="band" style="padding-bottom:0"><div class="wrap tool-hero">
<div><span class="kicker">{kicker}</span><h1 style="font-size:clamp(40px,5.4vw,72px)">{h1}</h1>
<p class="mute" style="font-size:19px;max-width:52ch">{intro}</p></div>
<div class="prog"><span class="small mute">Gjort</span><div class="big"><span id="done">0</span> / {total}</div><div class="pbar2"><i id="pbar" style="width:0"></i></div><span class="small mute" id="pmsg">Lagres i nettleseren din.</span></div>
</div></section>
<section class="band"><div class="wrap cols2"><div>{rows}</div>
<aside class="side2" aria-live="polite"><h3>Det du trenger</h3><div id="list"></div>
<div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn" type="button" onclick="print()">Skriv ut</button><button class="btn" type="button" id="reset">Nullstill</button></div>
<p class="small mute" style="margin-top:14px">{aside_note}</p></aside>
</div></section>
<script>{{
const NEEDS={json.dumps(needs, ensure_ascii=False)};{_shop_js(campaign)}
let st={{}};try{{st=JSON.parse(localStorage.getItem("{key}"))||{{}}}}catch(e){{}}
const items=[...document.querySelectorAll(".item")];
function save(){{try{{localStorage.setItem("{key}",JSON.stringify(st))}}catch(e){{}}}}
function render(){{
 items.forEach(it=>it.querySelector(".ok").setAttribute("aria-pressed",!!st[it.dataset.id]));
 const n=items.filter(it=>st[it.dataset.id]).length;document.getElementById("done").textContent=n;document.getElementById("pbar").style.width=(100*n/items.length)+"%";
 document.getElementById("pmsg").textContent=n===items.length?"Ferdig!":"Lagres i nettleseren din.";
 const need=[...new Set(items.filter(it=>!st[it.dataset.id]&&it.dataset.need).map(it=>it.dataset.need))];
 document.getElementById("list").innerHTML=need.length?'<ul class="plist">'+need.map(k=>`<li><a href="${{UTM(NEEDS[k][1],k)}}" rel="sponsored noopener">${{ESC(NEEDS[k][0])}}</a></li>`).join("")+'</ul><p class="small mute" style="margin-top:-6px">Reklame: lenkene går til Skadedyrbutikken.</p>':'<p class="mute">Du har det du trenger.</p>';
}}
items.forEach(it=>it.querySelector(".ok").addEventListener("click",()=>{{if(st[it.dataset.id])delete st[it.dataset.id];else st[it.dataset.id]=1;save();render()}}));
document.getElementById("reset").onclick=()=>{{st={{}};save();render()}};
render();
}}</script>'''


SHOPCAT = "https://skadedyrbutikken.no/produkter/{}"


def _cabin_body():
    phases = [
        ("Ute", [("ute-tett", "Tett åpninger større enn 6 mm", "Under kledningen, rundt rør og kabler og under dører. Bruk metallnetting, musebørster og tettepasta, ikke bare byggskum.", "tett"),
                 ("ute-ventil", "Netting på lufteventiler", "Åpne ventiler må ha finmasket metallnetting.", "netting"),
                 ("ute-ved", "Ved, materialer og fuglemat bort fra veggen", "Det gir musene skjul og mat rett ved inngangen. Se <a href=\"../artikler/fuglemating-uten-rotter.html\">fuglemating uten rotter og mus</a>.", ""),
                 ("ute-bod", "Sjekk bod og uthus", "Mat, fuglefrø og ved med mye ekskrementer i boden trekker musene til hytta.", "")]),
        ("Inne", [("inne-mat", "Ta med maten hjem", "Også tørrvarer, krydder og godteri. Det som blir igjen, skal i tette bokser.", "bokser"),
                  ("inne-tekstil", "Pakk puter, dyner og tekstiler", "Legg dem i tette poser eller kasser, så blir de ikke reirmateriale.", ""),
                  ("inne-vask", "Sjekk under vasken og rørgjennomføringer", "En vanlig vei inn. Tett med tettepasta eller netting.", "tett"),
                  ("inne-feller", "Sett feller som kan stå mens hytta er tom", "Flerfangstfeller og klappfeller i fellebokser langs veggene der du har sett spor før.", "feller")]),
        ("Når du drar", [("dra-dorer", "Lukk dører, luker og pipespjeld helt", "Også kjellerluke og boddør.", "borste"),
                         ("dra-noter", "Noter hvor du fikk fangst eller fant spor", "Da vet du hvor du skal tette neste gang.", "")]),
        ("Når du kommer tilbake", [("tilb-luft", "Luft ut før du rydder", "Åpne vinduer og dører en stund først.", ""),
                                   ("tilb-vask", "Vask med fukt, ikke kost eller støvsug", "Bruk hansker, og munnbind der det er mye ekskrementer. Se <a href=\"../artikler/rengjoring-etter-mus.html\">rengjøring etter mus</a>.", "hygiene"),
                                   ("tilb-feller", "Sjekk og tøm fellene", "Sett dem tilbake på samme sted.", "")]),
    ]
    needs = {"tett": ("Tettepasta og tetteremser for gnagere", SHOPCAT.format("gnagere")), "netting": ("Metallnetting til ventiler", SHOPCAT.format("gnagere")),
             "bokser": ("Tette oppbevaringsbokser", SHOPCAT.format("hus-og-hage")), "feller": ("Musefeller som kan stå mens hytta er tom", SHOPCAT.format("gnagere")),
             "borste": ("Børstelister til dører", SHOPCAT.format("gnagere")), "hygiene": ("Hansker, munnbind og rengjøring etter mus", SHOPCAT.format("gnagere"))}
    return _checklist_body("sg-hytte", "Verktøy · Sjekkliste", "Steng hytta for <em>vinteren</em>",
                           "Gå gjennom listen før du stenger hytta for vinteren, og når du kommer tilbake. Kryss av underveis, så ser du hva du trenger. Listen lagres i nettleseren, og du kan skrive den ut.",
                           phases, needs, "hyttesjekk", 'Les mer i <a href="../artikler/fjellhytta.html" style="color:var(--y)">Fjellhytta</a> og <a href="../artikler/hytta-ved-sjoen.html" style="color:var(--y)">Hytta ved sjøen</a>, og regn ut antall feller med <a href="fellekalkulator.html" style="color:var(--y)">fellekalkulatoren</a>.')


def _travel_body():
    phases = [
        ("Før du drar", [("for-poser", "Pakk klærne i lukkede poser", "Da er det enkelt å holde dem atskilt og vaske alt når du kommer hjem.", "poser"),
                         ("for-lykt", "Sjekk at mobilen har lommelykt", "Du trenger den til to-minutters-sjekken.", "")]),
        ("Når du kommer fram", [("fram-bag", "Sett bagasjen på badet eller bagasjestativet", "Ikke på sengen eller gulvet ved sengen.", ""),
                                ("fram-seng", "Sjekk madrassens sømmer og kanter", "Trekk av lakenet i ett hjørne og lys langs sømmene og under kanten.", ""),
                                ("fram-prikk", "Se etter små svarte, brune eller grå prikker", "Ekskrementer er det tegnet du oftest finner. Se også etter dyr, hvite egg og tomme skall.", ""),
                                ("fram-gavl", "Se bak sengegavlen og langs stoppede møbler", "Veggedyr gjemmer seg i sprekker nær der folk sover.", ""),
                                ("fram-funn", "Finner du noe: ikke flytt inn", "Si fra i resepsjonen og be om et annet rom, helst ikke vegg i vegg med det første.", "")]),
        ("Mens du bor der", [("bo-lukket", "Hold kofferten lukket", "Og la den stå borte fra sengen.", ""),
                             ("bo-klaer", "Ikke legg klær og vesker på sengen", "", "")]),
        ("Når du kommer hjem", [("hjem-pakk", "Pakk ut på badet eller i gangen", "Ikke på soverommet.", ""),
                                ("hjem-vask", "Vask klærne på minst 60 grader", "Eller tørketrommel over 50 grader i minst to timer.", ""),
                                ("hjem-frys", "Frys det som ikke tåler varme", "Minus 18 grader i tre døgn, gjennom hele gjenstanden.", ""),
                                ("hjem-felle", "Sett feller under sengebeina noen uker", "Da oppdager du det tidlig hvis noe har fulgt med.", "feller")]),
    ]
    needs = {"poser": ("Vannløselige vaskeposer og tette poser", SHOPCAT.format("insekter")),
             "feller": ("Veggedyrfeller til sengebein og veggedyrdetektor", SHOPCAT.format("insekter"))}
    return _checklist_body("sg-reise", "Verktøy · Reise", "Ikke ta med <em>veggedyr</em> hjem",
                           "To minutter med lommelykt når du sjekker inn, kan spare deg for mye bry. Kryss av underveis. Listen lagres på mobilen din.",
                           phases, needs, "reisesjekk", 'Bitt eller prikker i senga etter reisen? Les <a href="../artikler/veggedyr-hjemme.html" style="color:var(--y)">Veggedyr hjemme</a> og <a href="../artikler/veggedyr-pa-reise.html" style="color:var(--y)">Veggedyr på reise</a>.')


TOOLS_EXTRA = {
 "diagnose": ("Hvilket skadedyr har jeg? Diagnose på fire spørsmål", "Svar på fire spørsmål om hvor, hva, når og hvor mye, og få det mest sannsynlige skadedyret, hva du bør gjøre først og hvilket utstyr som passer.", _diagnose_body),
 "handleliste": ("Handleliste mot skadedyr: utstyr, antall og pris", "Velg skadedyr og bolig, og få en handleliste med utstyret artiklene på Kryp.as anbefaler, med antall og pris.", _list_body),
 "hyttesjekk": ("Steng hytta for vinteren: sjekkliste mot mus", "Sjekkliste for å stenge hytta for vinteren og åpne den igjen: tetting, mat, feller og trygg rengjøring etter mus. Kan skrives ut.", _cabin_body),
 "reisesjekk": ("Reisesjekkliste mot veggedyr: hotell, hytte og hjemkomst", "Sjekklisten for mobilen: slik sjekker du hotellrommet for veggedyr og pakker ut når du kommer hjem.", _travel_body),
}
