"""Myte eller fakta: korte påstander om skadedyr med svar, til kortet på forsiden og én delbar side per påstand.

Hver påstand bygger på en fagartikkel på Kryp.as (feltet «art»), og svaret sier ikke mer enn artikkelen gjør.
Nye påstander: legg dem til i MYTHS og sjekk teksten mot artikkelen og kildene der.

Lager
- site/myter/<slug>.html: én side per påstand (svar, forklaring, lenke til artikkelen, delingsknapper).
  Delingsbildet og «Visste du dette?!»-tittelen settes i seo.py.
- site/myter/index.html: alle påstandene.
- site/data/myter.json: data til kortet på forsiden (assets/myte.js).
- Første kort på forsiden (mellom <!--myte--> og <!--/myte--> i site/index.html), så kortet vises uten å vente på skriptet.
"""
import datetime, html as H, json, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent / "site"
BASE = "https://kryp.as"

# slug, påstand, svar (myte/fakta), «Visste du dette?!»-setningen, forklaring, artikkel
MYTHS = [
    ("peppermynte-mot-mus", "Peppermynteolje holder musene borte.", "myte",
     "Peppermynteolje holder ikke mus borte.",
     "Ingen undersøkelser viser at det virker, og lukten er borte etter kort tid. Musene kommer inn fordi det finnes en åpning, og de blir fordi det finnes mat.",
     "husrad-mot-mus"),
    ("blyanthull", "En mus kan komme inn gjennom et hull på størrelse med en blyant.", "fakta",
     "En mus kommer inn gjennom et hull på størrelse med en blyant.",
     "Folkehelseinstituttet anbefaler å tette alle åpninger større enn 6 millimeter. Det er omtrent tykkelsen på en blyant.",
     "bli-kvitt-mus"),
    ("veggedyr-og-renhold", "Veggedyr får man fordi det er skittent hjemme.", "myte",
     "Veggedyr har ingenting med skitt å gjøre.",
     "Veggedyr lever av blod og trives like godt i et ryddig hjem som i et rotete. De kommer oftest inn med bagasje etter en reise eller med brukte møbler.",
     "veggedyr-hjemme"),
    ("ultralyd-mot-mus", "Et ultralydapparat i stikkontakten får musene til å flytte ut.", "myte",
     "Ultralydapparater får ikke musene til å flytte ut.",
     "FHI anbefaler dem ikke. Lyden går ikke gjennom vegger og møbler, og i tester vendte dyrene seg til den etter noen timer.",
     "ultralyd-mot-mus"),
    ("veggedyr-uten-mat", "Veggedyr kan overleve i over et år uten mat.", "fakta",
     "Veggedyr kan overleve i over et år uten mat.",
     "Ved 10 grader har voksne veggedyr levd i opptil 485 dager uten blod. En leilighet som har stått tom, er derfor ikke nødvendigvis fri for dem.",
     "veggedyr-hjemme"),
    ("katt-mot-mus", "Har du katt, slipper du mus.", "myte",
     "En katt holder ikke huset fritt for mus.",
     "Katten kan fange noen mus, men den tetter ingen hull og når ikke musene som bor inne i veggene. Feller og tetting er det som virker.",
     "husrad-mot-mus"),
    ("rotter-i-toalettet", "Rotter kan komme opp gjennom toalettet.", "fakta",
     "Rotter kan komme inn i huset gjennom toalettet.",
     "Rotter kan ta seg inn gjennom avløpet, også via toalettet. Der det er mange kloakkrotter, kan det monteres klaffer i vannlåsen.",
     "rotter-i-huset"),
    ("sukkermaur-og-gift", "Sukkermaur på kjøkkenet om våren må bekjempes med gift.", "myte",
     "Sukkermaur om våren trenger ingen gift.",
     "Som regel går det over av seg selv når det blir mer mat ute. Sett søt mat i tette bokser, tørk opp søl og tett der maurene kommer inn.",
     "maur-pa-kjokkenet"),
    ("vepsebol-neste-ar", "Vepsene flytter inn i det gamle bolet igjen neste år.", "myte",
     "Vepsene bruker aldri det gamle bolet på nytt.",
     "Alle stikkevepskolonier hos oss er ettårige. Bare unge dronninger overvintrer, og hver av dem bygger et nytt bol om våren.",
     "vepsebol"),
    ("musegift-forbudt", "Privatpersoner kan ikke lenger kjøpe musegift.", "fakta",
     "Privatpersoner kan ikke lenger kjøpe musegift.",
     "Fra juni 2026 er det forbudt å selge musegift til privatpersoner. Bruk klappfeller langs veggene, og tett der musene kommer inn.",
     "bli-kvitt-mus"),
    ("stokkmaur-spiser-tre", "Stokkmaur spiser treverket i huset.", "myte",
     "Stokkmaur spiser ikke treverk.",
     "Stokkmauren gnager ut rom til reiret i treverk og i isolasjon som isopor, men den spiser ikke veden. Fint, sagflisaktig gnag ved lister og karmer er et tegn å se etter.",
     "stokkmaur-eller-skogsmaur"),
    ("musebaesj-stovsuger", "Det er greit å støvsuge opp musebæsj.", "myte",
     "Musebæsj skal ikke støvsuges.",
     "Ekskrementer og urin skal fjernes med fuktig rengjøring. Støvsuger og kost virvler opp tørt støv fra gnagerne, og det kan smitte.",
     "rengjoring-etter-mus"),
    ("hoggorm-torrbitt", "Omtrent hvert tredje hoggormbitt er uten gift.", "fakta",
     "Omtrent hvert tredje hoggormbitt er uten gift.",
     "Rundt 30 prosent av bittene er tørrbitt. Du kan ikke vite det på forhånd, så ta alle bitt på alvor og ring 113 ved alvorlige symptomer.",
     "hoggorm"),
    ("veggedyr-hopper", "Veggedyr kan hoppe fra gulvet og opp i senga.", "myte",
     "Veggedyr kan ikke hoppe.",
     "Veggedyr kryper. Ser du små dyr som hopper i senga om våren, kan det være fuglelopper fra et reir under taket.",
     "fuglelopper-i-senga"),
    ("husmus-musepest", "Husmus sprer musepest.", "myte",
     "Husmus sprer ikke musepest.",
     "Musepest kommer fra klatremus, og i Nord-Norge fra rødmus. Rengjør likevel trygt etter alle mus, fordi de kan bære andre bakterier og parasitter.",
     "rengjoring-etter-mus"),
    ("flyvemaur-inne", "Mange flyvemaur inne om sommeren kan bety at reiret er i huset.", "fakta",
     "Mange flyvemaur inne om sommeren kan bety at maurreiret er i huset.",
     "Store mengder vingete maur innendørs, særlig i juli og august, tyder ofte på at reiret er i selve bygget. Da bør en skadedyrbekjemper se på det.",
     "maur-pa-kjokkenet"),
    ("torke-badet-skjeggkre", "Tørker du ut badet, forsvinner skjeggkreet.", "myte",
     "Tørking er ikke nok mot skjeggkre.",
     "Det hjelper mot sølvkre, men skjeggkre klarer seg også i tørre rom. Åte i små dråper langs listene i alle rom virker best.",
     "fukt-solvkre-skjeggkre"),
    ("farlige-edderkopper", "Det finnes edderkopper i norske hus som er farlige for mennesker.", "myte",
     "Ingen norske edderkopper er farlige for mennesker.",
     "De store husedderkoppene kan se skumle ut, men de er ufarlige og trenger ingen bekjempelse. Mange edderkopper kan bety mye annet småkryp, for eksempel i en fuktig kjeller.",
     "edderkopper-i-huset"),
    ("limfeller-ulovlig", "Limfeller er et lovlig valg mot mus.", "myte",
     "Limfeller mot mus er ikke lov.",
     "Mus og rotter er vernet av dyrevelferdsloven, og limfeller er ikke tillatt mot dem. Det samme gjelder bøtte med vann. Bruk klappfeller eller levendefeller.",
     "husrad-mot-mus"),
    ("hoggorm-fredet", "Hoggormen er fredet.", "fakta",
     "Hoggormen er fredet.",
     "Hoggorm er fredet, som de andre slangene i Norge. Du kan bare avlive den når det er nødvendig for å hindre skade på folk eller eiendom.",
     "hoggorm"),
    ("solvkre-og-fukt", "Mange sølvkre kan være et tegn på fukt.", "fakta",
     "Mange sølvkre kan være et tegn på fukt i huset.",
     "Sølvkre trives i fuktige, varme rom. Mange av dem kan tyde på fuktproblemer eller muggsopp, og da er det fukten du må gjøre noe med.",
     "fukt-solvkre-skjeggkre"),
]

VERD = {"myte": "Myte", "fakta": "Fakta"}


def items():
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from articles import ARTICLES, EXTRA
    A = {a["slug"]: a for a in ARTICLES + EXTRA}
    out = []
    for slug, q, a, fact, exp, art in MYTHS:
        assert a in VERD, slug
        assert art in A, f"myths: ukjent artikkel {art} ({slug})"
        out.append({"s": slug, "q": q, "a": a, "f": fact, "x": exp, "art": art, "at": A[art]["title"], "img": A[art].get("img", "")})
    return out


def share_text(m):
    return f"Visste du dette?! {m['f']}"


def share_links(m, base):
    """Statiske delingslenker (Facebook, X, LinkedIn, WhatsApp) + kopier lenke. myte.js oppdaterer dem når kortet byttes."""
    u = f"{BASE}/myter/{m['s']}.html"
    qu, qt = urllib.parse.quote(u, safe=""), urllib.parse.quote(share_text(m), safe="")
    links = [("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={qu}", "fb"),
             ("X", f"https://x.com/intent/post?text={qt}&url={qu}", "x"),
             ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={qu}", "li"),
             ("WhatsApp", f"https://wa.me/?text={qt}%20{qu}", "wa")]
    a = "".join(f'<a class="msh" data-sh="{k}" href="{H.escape(h)}" target="_blank" rel="noopener nofollow">{n}</a>' for n, h, k in links)
    return (f'<div class="mshare" data-url="{H.escape(u)}" data-text="{H.escape(share_text(m))}"><b>Visste du dette?! Del det:</b>'
            f'<button type="button" class="msh" data-sh="native" hidden>Del</button>{a}'
            f'<button type="button" class="msh" data-sh="copy">Kopier lenke</button><span class="mcopied small" aria-live="polite"></span></div>')


def card(m, n, total):
    """Første kort på forsiden. Svaret ligger klart i HTML-en og vises når du har gjettet."""
    return f'''<!--myte-->
<section class="band myte" id="myte"><div class="wrap mgrid">
  <div class="mintro"><span class="kicker">Myte eller fakta?</span><h2>Hva tror <em>du?</em></h2>
    <p class="mute">Påstander om skadedyr som folk deler med hverandre. Gjett, og se hva fagartiklene og Folkehelseinstituttet sier.</p>
    <p class="mscore small" id="mscore" aria-live="polite"></p>
    <p class="small"><a href="myter/">Alle {total} påstander</a></p></div>
  <div class="mdeck"><article class="mcard" id="mcard" data-s="{m["s"]}" data-a="{m["a"]}" aria-labelledby="mq">
    <span class="mnum small" id="mnum">Kort {n} av {total}</span>
    <p class="mq" id="mq">{H.escape(m["q"])}</p>
    <div class="mbtns" id="mbtns"><button type="button" class="btn" data-g="myte">Myte</button><button type="button" class="btn" data-g="fakta">Fakta</button></div>
    <noscript><p class="small"><a href="myter/{m["s"]}.html" style="color:inherit">Se svaret</a></p></noscript>
    <div class="mans" id="mans" hidden>
      <p class="mres" id="mres" aria-live="polite"></p>
      <p class="mverd"><span class="mv mv-{m["a"]}" id="mv">{VERD[m["a"]]}</span> <span id="mf">{H.escape(m["f"])}</span></p>
      <p class="mexp" id="mx">{H.escape(m["x"])}</p>
      <p class="small"><a id="ma" href="artikler/{m["art"]}.html">Les mer: {H.escape(m["at"])}</a></p>
      {share_links(m, "")}
      <button type="button" class="btn y arrow" id="mnext">Nytt kort </button>
    </div>
  </article></div>
</div></section>
<!--/myte-->'''


def page(m, others):
    v = VERD[m["a"]]
    more = "".join(f'<li><a href="{o["s"]}.html">{H.escape(o["q"])}</a></li>' for o in others)
    body = f'''<section class="band"><div class="wrap art mpage">
<p class="small mute"><a href="../index.html">Kryp.as</a> · <a href="./">Myte eller fakta</a></p>
<span class="kicker">Myte eller fakta?</span>
<h1 class="mh1">«{H.escape(m["q"].rstrip("."))}»</h1>
<p class="mverd"><span class="mv mv-{m["a"]}">{v}</span> <b>{H.escape(m["f"])}</b></p>
<p class="lead">{H.escape(m["x"])}</p>
<p><a class="btn arrow" href="../artikler/{m["art"]}.html">Les mer: {H.escape(m["at"])} </a></p>
{share_links(m, "../")}
<div class="box"><b>Test deg selv</b>Klarer du flere? Gjett på nye påstander om mus, maur, veggedyr og andre skadedyr på forsiden. <a href="../index.html#myte">Trekk et nytt kort →</a></div>
<h2>Flere myter og fakta</h2>
<ul>{more}</ul>
</div></section>
<script src="../assets/myte.js" defer></script>
'''
    title = f"{'Myte' if m['a'] == 'myte' else 'Fakta'}: {m['q'].rstrip('.')} – Kryp.as"
    if len(title) > 70: title = f"{'Myte' if m['a'] == 'myte' else 'Fakta'}: {m['q'].rstrip('.')}"
    desc = f"{m['f']} {m['x']}"
    if len(desc) > 160: desc = desc[:157].rsplit(" ", 1)[0].rstrip(",.") + " …"
    return title, desc, body


def index_page(all_):
    rows = "".join(f'<li class="mrow"><span class="mv mv-{m["a"]}">{VERD[m["a"]]}</span><a href="{m["s"]}.html">{H.escape(m["q"])}</a></li>' for m in all_)
    n_m = sum(m["a"] == "myte" for m in all_)
    body = f'''<section class="band"><div class="wrap art mpage">
<span class="kicker">Myte eller fakta?</span>
<h1 class="mh1">Myter og fakta om skadedyr</h1>
<p class="lead">Peppermynte mot mus, vepsebol som brukes på nytt og veggedyr som hopper. Her er {len(all_)} påstander folk ofte deler, og hva fagartiklene og Folkehelseinstituttet sier om dem. {n_m} av dem er myter.</p>
<p><a class="btn y arrow" href="../index.html#myte">Gjett selv, ett kort om gangen </a></p>
<ul class="mlist">{rows}</ul>
</div></section>
'''
    return ("Myte eller fakta? Påstander om skadedyr – Kryp.as",
            f"Holder peppermynte mus borte? Kan veggedyr hoppe? {len(all_)} vanlige påstander om skadedyr, med svar fra fagartiklene på Kryp.as og FHI.", body)


def build(head, foot):
    all_ = items()
    out = ROOT / "myter"; out.mkdir(exist_ok=True)
    for m in all_:
        others = [o for o in all_ if o["s"] != m["s"]]
        t, d, b = page(m, others)
        (out / f"{m['s']}.html").write_text(head(H.escape(t), H.escape(d), "../") + b + foot("../"), encoding="utf-8")
    t, d, b = index_page(all_)
    (out / "index.html").write_text(head(H.escape(t), H.escape(d), "../") + b + foot("../"), encoding="utf-8")
    (ROOT / "data" / "myter.json").write_text(json.dumps([{k: m[k] for k in ("s", "q", "a", "f", "x", "art", "at")} for m in all_],
                                                         ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # Forsiden: dagens kort (byttes hver dag forsiden bygges), så første visning ikke venter på skriptet.
    i = datetime.date.today().toordinal() % len(all_)
    idx = ROOT / "index.html"
    h = idx.read_text(encoding="utf-8")
    new = card(all_[i], 1, len(all_))
    h2 = re.sub(r"<!--myte-->.*?<!--/myte-->", lambda _: new, h, count=1, flags=re.S)
    if h2 == h and "<!--myte-->" not in h:
        raise SystemExit("myths: fant ikke <!--myte--> i site/index.html")
    idx.write_text(h2, encoding="utf-8")
    return all_
