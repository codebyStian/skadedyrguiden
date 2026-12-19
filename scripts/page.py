"""Felles topp/bunn for undersider. Kjør: python scripts/page.py"""
import json, pathlib, html as H
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent / "site"
SHOP = "https://skadedyrbutikken.no/produkter/{}?utm_source=kryp.as&utm_medium=referral&utm_campaign={}"

from hubs import hub_link


def head(title, desc, base):
    return f'''<!DOCTYPE html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="color-scheme" content="light">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Schibsted+Grotesk:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}assets/site.css">
</head>
<body>
<a class="skip" href="#innhold">Hopp til innholdet</a>
<header class="top"><div class="wrap">
  <a class="logo" href="{base}index.html">Kryp.as<i></i></a>
  <nav class="nav" aria-label="Hovedmeny"><a href="{base}leksikon/index.html">Kjenn igjen</a><a href="{base}artikler/index.html">Råd og løsninger</a><a href="{base}index.html#hvadet">Hva er det?</a><a href="{base}podkast.html">Podkast</a><a href="{base}sporsmal-og-svar.html">Spørsmål og svar</a></nav>
  <button class="sbtn" type="button" data-search aria-label="Søk i Kryp.as" title="Søk (/)"><svg width="19" height="19" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="m20 20-3.5-3.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>
  <a class="btn y arrow" href="https://skadedyrbutikken.no/?utm_source=kryp.as&utm_medium=referral&utm_campaign=header">Butikken </a>
</div></header>
<main id="innhold" tabindex="-1">
'''

def foot(base):
    return f'''</main>
<footer class="band"><div class="wrap">
  <div class="cols">
    <div><a class="logo" href="{base}index.html">Kryp.as<i></i></a><p>Kunnskap om skadedyr i hus, hage og bedrift. Drives av Skadedyrbutikken AS, en del av Rentokil-konsernet.</p></div>
    <div><h2>Les</h2><ul><li><a href="{base}leksikon/index.html">Kjenn igjen (leksikon)</a></li><li><a href="{base}artikler/index.html">Råd og løsninger</a></li><li><a href="{base}tema/index.html">Temaer</a></li><li><a href="{base}podkast.html">Podkast</a></li></ul></div>
    <div><h2>Verktøy</h2><ul><li><a href="{base}index.html#hvadet">Hva er det?</a></li><li><a href="{base}index.html#kalender">Sesongkalender</a></li><li><a href="{base}myter/">Myte eller fakta</a></li><li><a href="{base}om-kryp.html">Om Kryp.as</a></li></ul></div>
    <div><h2>Handle</h2><ul><li><a href="{SHOP.format('gnagere','footer')}">Gnagere</a></li><li><a href="{SHOP.format('insekter','footer')}">Insekter</a></li><li><a href="https://skadedyrbutikken.no/kundeservice/frakt-og-levering?utm_source=kryp.as&utm_medium=referral&utm_campaign=footer">Frakt og levering</a></li></ul></div>
  </div>
  <div class="base"><p>© 2026 Skadedyrbutikken AS. Tekst og redaksjonelt innhold er vårt med mindre annet er oppgitt. Illustrasjonsbildene er KI-genererte. Artsfoto er ekte fotografier med fri lisens (CC BY eller CC BY-SA) og er kreditert under «Kilder, foto og lisenser». Kopiering av tekst eller bilder krever skriftlig tillatelse, med unntak av korte sitater med kildehenvisning.</p><a href="{base}kilder-og-lisenser.html" style="color:inherit">Kilder, foto og lisenser</a><p class="legal">Kryp.as drives av Skadedyrbutikken AS, en del av Rentokil-konsernet · org.nr. 896 736 302 · Rambergveien 1, 3115 Tønsberg · <a href="mailto:post@skadedyrbutikken.no">post@skadedyrbutikken.no</a> · <a href="{base}personvern.html">Personvern</a> · <a href="{base}tilgjengelighet.html">Tilgjengelighet</a></p></div>
</div></footer>
<script src="{base}assets/nl.js" defer></script>
<script src="{base}assets/search.js" defer></script>
</body>
</html>
'''

_RECS = None


def tables_a11y(h):
    """Tabeller i artiklene: kolonneoverskrifter med scope, og første celle i hver rad som radoverskrift.
    Radoverskriftene vises halvfete (se .tbl i site.css). Tabeller uten klasse får samme stil i en ramme (.tblw)."""
    import re
    h = re.sub(r"<table>(?=.*?</table>)", '<table class="tbl">', h, flags=re.S)
    def one(t):
        head, sep, body = t.partition("<tbody>")
        head = re.sub(r"<th>(?=[^<]*</th>)", '<th scope="col">', head.replace("<thead><tr><th></th>", "<thead><tr><td></td>"))
        return head + sep + re.sub(r"<tr><td>(.*?)</td>", r'<tr><th scope="row">\1</th>', body)
    return re.sub(r'<table class="tbl">.*?</table>', lambda m: '<div class="tblw">' + one(m.group(0)) + '</div>', h, flags=re.S)


def kjenn(slug):
    """«Kjenn igjen dyret»: lenker fra artikkelen til leksikonsidene for artene den handler om (fra extra.REL)."""
    import extra
    kb = {x["id"]: x for x in json.loads((ROOT.parent / "kb/species.json").read_text())["species"]}
    ids = [i for i, arts in extra.REL.items() if slug in arts and i in kb and i in extra.SLUG]
    if not ids: return ""
    photos = json.loads((ROOT / "data/photos.json").read_text()) if (ROOT / "data/photos.json").exists() else {}
    def kred(i):
        """Kort fotokreditering under miniatyrbildet: fotograf og lisens (CC BY-SA krever kreditering der bildet vises)."""
        p = photos.get(i)
        if not p: return ""
        a = p.get("author") or ""
        who = "iNaturalist-bruker" if not a or a.lower().startswith("no rights") else a
        return f'<small class="kjc">Foto: {H.escape(who)}{" (beskåret)" if p.get("cropped") else ""} · {H.escape(p.get("license", ""))}</small>'
    card = lambda i: (f'<a href="../leksikon/{extra.SLUG[i]}.html">'
                      + (f'<img src="../assets/img/foto-{i}.webp" alt="" loading="lazy" width="64" height="64">' if (ROOT / f"assets/img/foto-{i}.webp").exists() else "")
                      + f'<span><b>{H.escape(kb[i]["name"])}</b><em>{H.escape(kb[i]["latin"])}</em>{kred(i)}</span></a>')
    return f'<aside class="kjenn" aria-label="Kjenn igjen dyret"><span class="kicker">Kjenn igjen dyret</span><div>{"".join(card(i) for i in ids)}</div></aside>'


def recs_for(key):
    global _RECS
    if _RECS is None:
        f = pathlib.Path(__file__).resolve().parent.parent / "site/data/recs.json"
        _RECS = json.loads(f.read_text()) if f.exists() else {}
    return _RECS.get(key) or []


def utm(url, camp):
    return url + ("&" if "?" in url else "?") + f"utm_source=kryp.as&utm_medium=referral&utm_campaign={camp}"


def price(p):
    try: return f"{float(str(p).replace(',', '.')):,.0f} kr".replace(",", " ")
    except Exception: return ""


AD_LABEL = "Reklame · produkter fra Skadedyrbutikken, som driver Kryp.as"


def rimg(r, base="../"):
    """Produktbilde: lokal kopi med faste mål (scripts/shop_images.py) når den finnes, ellers originalen.
    alt er produktnavnet: Bing varsler om bilder uten alt-tekst, og bildesøket bruker den."""
    alt = H.escape(r.get("name", ""))
    if r.get("img") and (ROOT / r["img"]).exists():
        return f'<img src="{base}{H.escape(r["img"])}" alt="{alt}" loading="lazy" decoding="async" width="{r["w"]}" height="{r["h"]}">'
    if r.get("image"):
        return f'<img src="{H.escape(r["image"])}" alt="{alt}" loading="lazy" decoding="async" width="400" height="400" onerror="this.remove()">'
    return ""


def recs(key, camp, title="Riktig utstyr", compact=False, base="../"):
    """Produktkort valgt av produktagenten (scripts/products_match.py). Tom streng hvis ingen tips finnes."""
    items = recs_for(key)
    if not items: return ""
    cards = "".join(f'''<a class="rc{" rc1" if n == 0 else ""}" href="{H.escape(utm(r["url"], camp))}" rel="sponsored noopener">
<div class="rci">{rimg(r, base)}{'<span class="rcs">Start her</span>' if n == 0 and len(items) > 2 else ""}</div>
<div class="rcb"><span class="rcr">{H.escape(r.get("role", ""))}</span><b>{H.escape(r["name"])}</b><span class="rcw">{H.escape(r.get("why", ""))}</span>
<span class="rcp">{price(r.get("price"))}<i>Se produktet →</i></span></div></a>''' for n, r in enumerate(items))
    return f'''<section class="recs{" cmp" if compact else ""}"><div class="rch"><h2>{title}</h2><span class="small mute ad">{AD_LABEL}</span></div><div class="rcg">{cards}</div></section>'''


def prod(title, text, cat, camp):
    return f'''<div class="prod"><div><b>{title}</b><span>{text}</span></div><a class="btn y arrow" href="{SHOP.format(cat,camp)}">Se utvalget </a></div>'''

# Markerer avsnittet du leser i innholdslisten (bare på brede skjermer, der listen står i margen).
TOC_JS = """<script>addEventListener('DOMContentLoaded',()=>{const t=document.querySelector('.toc');if(!t||!('IntersectionObserver' in window))return;const L=new Map([...t.querySelectorAll('a')].map(a=>[a.getAttribute('href').slice(1),a]));
const o=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){L.forEach(a=>a.removeAttribute('aria-current'));const a=L.get(e.target.id);a&&a.setAttribute('aria-current','true')}})},{rootMargin:'0px 0px -70% 0px'});
L.forEach((a,id)=>{const h=document.getElementById(id);h&&o.observe(h)})})</script>"""

ARTICLES = {}  # alle artikler bygges nå fra scripts/articles.py + content/artikler/

# «Les også»: håndplukket etter tema, så hver artikkel får lenker fra artikler som faktisk handler om noe beslektet
# (og ingen artikkel blir stående med bare én eller to lenker inn). Resten fylles fra samme kategori og region.
RELATED = {
    "manedens-skadedyr-januar": ["maur-pa-kjokkenet", "kakerlakk", "klesmoll-og-pelsbille"],
    "fuglemating-uten-rotter": ["rotter-i-huset", "tegn-pa-mus", "tett-huset-mot-mus"],
    "insekter-i-veden": ["husbukk", "stripet-borebille", "stokkmaur-eller-skogsmaur"],
    "husbukk": ["stripet-borebille", "stokkmaur-eller-skogsmaur", "fukt-solvkre-skjeggkre"],
    "stripet-borebille": ["husbukk", "fukt-solvkre-skjeggkre", "klesmoll-og-pelsbille"],
    "stokkmaur-eller-skogsmaur": ["maur-pa-kjokkenet", "husbukk", "vepsebol"],
    "klesmoll-og-pelsbille": ["melmoll-i-kjokkenskapet", "fukt-solvkre-skjeggkre", "stripet-borebille"],
    "fukt-solvkre-skjeggkre": ["tusenbein-og-skrukketroll", "klesmoll-og-pelsbille", "stripet-borebille"],
    "veggedyr-pa-reise": ["veggedyr-hjemme", "klesmoll-og-pelsbille", "fukt-solvkre-skjeggkre"],
    "fluer-om-hosten": ["humler-og-bier-i-veggen", "klesmoll-og-pelsbille", "fukt-solvkre-skjeggkre"],
    "humler-og-bier-i-veggen": ["vepsebol", "flaggermus-pa-loftet", "fluer-om-hosten"],
    "vepsebol": ["humler-og-bier-i-veggen", "stokkmaur-eller-skogsmaur", "hoggorm"],
    "brunskogsnegl": ["grevling-pa-tomta", "hoggorm", "maker-pa-taket"],
    "grevling-pa-tomta": ["hoggorm", "brunskogsnegl", "rotter-i-byen"],
    "hoggorm": ["flatt-langs-kysten", "grevling-pa-tomta", "brunskogsnegl"],
    "flatt-langs-kysten": ["hoggorm", "brunskogsnegl", "grevling-pa-tomta"],
    "maker-pa-taket": ["flaggermus-pa-loftet", "brunskogsnegl", "hytta-ved-sjoen"],
    "flaggermus-pa-loftet": ["musebaesj", "maker-pa-taket", "humler-og-bier-i-veggen"],
    "musebaesj": ["rengjoring-etter-mus", "flaggermus-pa-loftet", "mus-i-veggen"],
    "rengjoring-etter-mus": ["musebaesj", "hytta-ved-sjoen", "mus-om-hosten"],
    "mus-i-veggen": ["mus-om-hosten", "husbukk", "flaggermus-pa-loftet"],
    "mus-om-hosten": ["musefeller", "mus-i-veggen", "rengjoring-etter-mus"],
    "mus-pa-garden": ["mus-i-bilen", "smagnagerar", "rotter-i-byen"],
    "smagnagerar": ["mus-pa-garden", "fjellhytta", "rengjoring-etter-mus"],
    "rotter-i-byen": ["rotter-i-huset", "mus-pa-garden", "musebaesj"],
    "hytta-ved-sjoen": ["fjellhytta", "rengjoring-etter-mus", "maker-pa-taket"],
    "fjellhytta": ["hytta-ved-sjoen", "manedens-skadedyr-desember", "smagnagerar"],
    # nyere artikler
    "rotter-i-huset": ["rotter-i-byen", "musebaesj", "rengjoring-etter-mus"],
    "veggedyr-hjemme": ["veggedyr-pa-reise", "for-du-ringer-skadedyrfirma", "klesmoll-og-pelsbille"],
    "maur-pa-kjokkenet": ["stokkmaur-eller-skogsmaur", "melmoll-i-kjokkenskapet", "kakerlakk"],
    "melmoll-i-kjokkenskapet": ["manedens-skadedyr-desember", "maur-pa-kjokkenet", "klesmoll-og-pelsbille"],
    "kakerlakk": ["for-du-ringer-skadedyrfirma", "melmoll-i-kjokkenskapet", "veggedyr-hjemme"],
    "edderkopper-i-huset": ["spissmus", "tusenbein-og-skrukketroll", "fluer-om-hosten"],
    "tusenbein-og-skrukketroll": ["edderkopper-i-huset", "fukt-solvkre-skjeggkre", "stripet-borebille"],
    "skadedyr-ved-boligkjop": ["husbukk", "stripet-borebille", "rotter-i-huset"],
    "ultralyd-mot-mus": ["musefeller", "mus-om-hosten", "rotter-i-huset"],
    "musefeller": ["mus-om-hosten", "ultralyd-mot-mus", "rengjoring-etter-mus"],
    "mus-i-bilen": ["musefeller", "rengjoring-etter-mus", "ultralyd-mot-mus"],
    "spissmus": ["musebaesj", "mus-om-hosten", "edderkopper-i-huset"],
    "bli-kvitt-mus": ["tegn-pa-mus", "musefeller", "tett-huset-mot-mus"],
    "tett-huset-mot-mus": ["bli-kvitt-mus", "mus-om-hosten", "rotter-i-huset"],
    "tegn-pa-mus": ["musebaesj", "bli-kvitt-mus", "mus-i-veggen"],
    "bitt-om-natten": ["veggedyr-hjemme", "skadedyr-barn-og-kjaeledyr", "maker-pa-taket"],
    "sma-kryp-i-huset": ["fukt-solvkre-skjeggkre", "melmoll-i-kjokkenskapet", "fluer-om-hosten"],
    "vand-i-hagen": ["grevling-pa-tomta", "rotter-i-huset", "brunskogsnegl"],
    "lukt-av-dod-mus": ["bli-kvitt-mus", "rengjoring-etter-mus", "fluer-om-hosten"],
    "husrad-mot-mus": ["ultralyd-mot-mus", "bli-kvitt-mus", "musefeller"],
    "manedens-skadedyr-desember": ["maur-pa-kjokkenet", "melmoll-i-kjokkenskapet", "fjellhytta"],
}

ABOUT = '''<section class="band"><div class="wrap art">
<span class="kicker">Om oss</span><h1>Om Kryp.as</h1>
<p class="lead">Kryp.as er en norsk fagside om skadedyr i hus, hage, hytte og bedrift. Siden drives av Skadedyrbutikken, nettbutikken for skadedyrkontroll, som er en del av Rentokil-konsernet.</p>
<h2 id="hva">Hva du finner her</h2>
<ul><li><b>Råd og løsninger:</b> artikler om konkrete problemer – hva du gjør, hvordan du forebygger og når du bør få hjelp. For eksempel – mus i veggen, veggedyr på reise, stokkmaur, vepsebol, flått og mye mer.</li>
<li><b>Kjenn igjen:</b> skadedyrleksikonet med kjennetegn, bilder og forvekslingsarter – én side per dyr.</li>
<li><b>Verktøy</b>: bildeanalyse som foreslår art, fellekalkulator og sjekklisten «Tett huset».</li>
<li><b>Podkasten</b> «Kryp &amp; kunnskap».</li></ul>
<h2 id="forfattere">Hvem skriver artiklene?</h2>
<p>Artiklene skrives av to autoriserte skadedyrbekjempere med over 25 års erfaring hver. Hver artikkel viser hvem som har skrevet den.</p>
{AUTHORBOX}
<h2 id="kilder">Slik skriver vi</h2>
<ul><li><b>Primærkilder først.</b> Fakta om biologi, helse og bekjempelse bygger på Folkehelseinstituttets skadedyrhåndbok og smittevernhåndbok, Miljødirektoratet, Mattilsynet, kommunene, NIBIO og NINA. Hver artikkel lister kildene den bygger på.</li>
<li><b>Tall fra FHI.</b> Skadedyrstatistikken er FHIs tall for antall bekjempelser hos skadedyrfirmaer. Den gjelder 11 utvalgte skadeinsekter – mus og rotter er ikke med. Vi bruker de to siste hele årene FHI har publisert.</li>
<li><b>Hjelp deg selv først.</b> Vi forklarer hva du kan gjøre selv, og sier tydelig fra når det er lurt å få hjelp av lege, veterinær eller godkjent skadedyrbekjemper.</li>
<li><b>Datert og oppdatert.</b> Hver artikkel viser når den sist ble oppdatert.</li>
<li><b>Faglig ansvar.</b> Hver artikkel har en navngitt fagforfatter med egen side, der godkjenningene og alle artiklene står. Når en artikkel er gjennomgått faglig på nytt, står det øverst i artikkelen med navn og dato.</li>
<li><b>KI som verktøy.</b> Vi bruker KI-verktøy i skrivearbeidet og til illustrasjonsbildene. Fakta skal kunne spores til kildene som er lenket i artikkelen, og illustrasjonene er merket som KI-genererte.</li></ul>
<h2 id="produkter">Produkter og lenker</h2>
<p>All handel skjer hos Skadedyrbutikken. Produktene som vises i artiklene, er valgt fordi de passer til problemet artikkelen handler om, og er merket «kjøp hos Skadedyrbutikken». Vi anbefaler ikke ultralydapparater mot gnagere, og vi viser ikke musegift, som etter juni 2026 ikke kan selges til privatpersoner.</p>
<h2 id="feil">Har du funnet en feil?</h2>
<p>Skriv til <a href="mailto:post@skadedyrbutikken.no?subject=Feil%20p%C3%A5%20Kryp.as">post@skadedyrbutikken.no</a>, så retter vi det.</p>
<h2 id="kontakt">Kontakt og utgiver</h2>
<p>Kryp.as utgis av Skadedyrbutikken AS, en del av Rentokil-konsernet<br>Org.nr. 896 736 302<br>Rambergveien 1, 3115 Tønsberg<br>E-post: <a href="mailto:post@skadedyrbutikken.no">post@skadedyrbutikken.no</a></p>
<p class="small mute"><a href="kilder-og-lisenser.html">Kilder, foto og lisenser</a> · <a href="personvern.html">Personvern</a> · <a href="tilgjengelighet.html">Tilgjengelighet</a></p>
</div></section>
'''

COMPANY = "Skadedyrbutikken AS, en del av Rentokil-konsernet, org.nr. 896 736 302, Rambergveien 1, 3115 Tønsberg"

# Fagforfatterne bak artiklene. Bildene ligger i site/assets/img/<slug>.webp (192 px) og <slug>-400.webp; uten bilde vises initialene.
# Hvem som har skrevet hver artikkel, står i scripts/articles.py (feltet "author", standard Kenneth).
AUTHORS = {
 "kenneth-ervik": {"name": "Kenneth Ervik", "slug": "kenneth-ervik", "ini": "KE",
          "titles": ["Autorisert skadedyrbekjemper", "Sertifisert inneklimaveileder", "Takstmann", "Ansatt i Skadedyrbutikken"],
          "bio": "Kenneth har vært autorisert skadedyrbekjemper siden 2002 og har jobbet med skadedyr, fukt og inneklima i boliger, hytter og bedrifter i over 25 år. Han satt i ekspertgruppen for FHIs forskningsprosjekt om skjeggkre og har skrevet boka «Effektiv bekjempelse av maur».",
          "creds": ["<b>Autorisert skadedyrbekjemper</b> (Folkehelseinstituttet) siden 2002", "<b>Sertifisert inneklimaveileder</b> (Teknologisk Institutt, Kiwa) siden 2012",
                    "<b>Sertifisert takstmann</b> (Norges Eiendomsakademi) siden 2014", "Med på å starte Tønsberg Skadedyrkontroll i 2001, Skadedyrbutikken i 2011 og Nokas Skadedyrkontroll i 2015",
                    "Medlem av ekspertgruppen i Folkehelseinstituttets forskningsprosjekt om skjeggkre", "Forfatter av boka «Effektiv bekjempelse av maur», og av e-bøker om mus, skjeggkre og møll",
                    "Brukt som fagkilde av blant andre TV 2, Dagbladet/DinSide, Bergens Tidende og ViiVilla"]},
 "trond-evensen": {"name": "Trond Evensen", "slug": "trond-evensen", "ini": "TE",
          "titles": ["Autorisert skadedyrbekjemper", "Gründer av Skadedyrbutikken"],
          "bio": "Trond har vært autorisert skadedyrbekjemper siden 2002. Han var med på å starte Tønsberg Skadedyrkontroll i 2001 og startet Skadedyrbutikken i 2011. Han svarer også på kundetelefonen, så han hører hver dag hva folk lurer på når skadedyrene kommer.",
          "creds": ["<b>Autorisert skadedyrbekjemper</b> (Folkehelseinstituttet) siden 2002",
                    "Med på å starte Tønsberg Skadedyrkontroll i 2001, som senere ble en del av Nokas og i 2023 ble kjøpt av Rentokil Initial",
                    "Startet Skadedyrbutikken i 2011", "Forfatter av e-boka «Effektiv bekjempelse av sølvkre»",
                    "Svarer på kundetelefonen hos Skadedyrbutikken"]},
}
AUTHOR = AUTHORS["kenneth-ervik"]
AUTHOR_PROFILE = "https://skadedyrbutikken.no/kundeservice/vaare-ansatte?utm_source=kryp.as&amp;utm_medium=referral&amp;utm_campaign=forfatter"


# Kenneths egne bøker, vist på sidene der de passer (i forfatterboksen i artikler, i sidekolonnen i leksikonet).
BOOK_TITLES = {"book:maur": "Effektiv bekjempelse av maur", "book:mus": "Effektiv bekjempelse av mus",
               "book:skjeggkre": "Effektiv bekjempelse av skjeggkre", "book:moll": "Effektiv bekjempelse av møll",
               "book:solvkre": "Effektiv bekjempelse av sølvkre"}
BOOK_KICKER = {"book:solvkre": "Av Trond Evensen, skadedyrbekjemper"}  # standard: Kenneth
BOOK_FOR = {**{k: "book:maur" for k in ("maur-pa-kjokkenet", "stokkmaur-eller-skogsmaur", "stokkmaur", "skogsmaur", "jordmaur")},
            **{k: "book:mus" for k in ("mus-i-veggen", "mus-om-hosten", "musebaesj", "rengjoring-etter-mus", "mus-pa-garden", "fjellhytta",
                                       "hytta-ved-sjoen", "hytta-for-vinteren", "smagnagerar", "mus", "skogmus", "bli-kvitt-mus", "tett-huset-mot-mus", "tegn-pa-mus")},
            **{k: "book:skjeggkre" for k in ("fukt-solvkre-skjeggkre", "skjeggkre")},
            **{k: "book:moll" for k in ("melmoll-i-kjokkenskapet", "klesmoll-og-pelsbille", "melmoll")},
            "solvkre": "book:solvkre"}  # Tronds bok kun på leksikonsiden for sølvkre


def book_card(key, camp, base="../", cls="book"):
    """Kort for en av Kenneths bøker. Tom streng hvis siden ikke har en bok som passer."""
    items = recs_for(BOOK_FOR.get(key, ""))
    if not items: return ""
    r = items[0]; t = BOOK_TITLES[BOOK_FOR[key]]
    u = H.escape(utm(r["url"], camp))
    return (f'<div class="{cls}"><a class="bkc" href="{u}" rel="sponsored noopener" tabindex="-1" aria-hidden="true">{rimg(r, base)}</a>'
            f'<div><span class="kicker">{BOOK_KICKER.get(BOOK_FOR[key], "Fra fagforfatteren")}</span><b>«{H.escape(t)}»</b><p>{H.escape(r["why"])}</p>'
            f'<div class="bkf"><a class="btn y arrow" href="{u}" rel="sponsored noopener">{H.escape(r["role"])} · {price(r["price"])} </a>'
            f'<span class="small mute">Reklame · selges av Skadedyrbutikken</span></div></div></div>')


def author_box(base="../", book="", who="kenneth-ervik", link=True, anchor=False):
    a = AUTHORS.get(who, AUTHOR)
    pic = (f'<img src="{base}assets/img/{a["slug"]}.webp" alt="Portrett av {a["name"]}" width="96" height="96" loading="lazy" decoding="async" srcset="{base}assets/img/{a["slug"]}.webp 192w, {base}assets/img/{a["slug"]}-400.webp 400w" sizes="96px">'
           if (ROOT / f'assets/img/{a["slug"]}.webp').exists() else f'<span class="aav" aria-hidden="true">{a["ini"]}</span>')
    more = f'<a class="small" href="{base}forfatter/{a["slug"]}.html">Mer om {a["name"].split()[0]} og artiklene hans →</a>' if link else ""
    return (f'<aside class="authorbox"{f' id="{a["slug"]}"' if anchor else ""} aria-label="Om {a["name"]}">{pic}<div><span class="kicker">{"Skrevet av" if link else "Fagforfatter"}</span>'
            f'<b class="aname">{a["name"]}</b><span class="atitles">{" · ".join(a["titles"])}</span>'
            f'<p>{a["bio"]}</p>{more}</div>{book}</aside>')


def reviewed(a):
    """«Faglig gjennomgått av …» – vises bare når artikkelen faktisk er gjennomgått (feltet "reviewed" i content-fila)."""
    r = a.get("reviewed")
    if not r or r.get("by") not in AUTHORS: return ""
    who = AUTHORS[r["by"]]; d = _dt.date.fromisoformat(r["date"])
    return (f'<span>Faglig gjennomgått av <a href="../forfatter/{who["slug"]}.html" style="color:inherit;text-decoration:underline;text-underline-offset:2px">{who["name"]}</a> '
            f'<time datetime="{r["date"]}">{d.day}. {MND[d.month - 1]} {d.year}</time></span>')


def author_pages(head, foot, articles):
    """Egen side per fagforfatter: godkjenninger, erfaring og alle artiklene de har skrevet eller gjennomgått."""
    out = ROOT / "forfatter"; out.mkdir(exist_ok=True)
    for k, a in AUTHORS.items():
        mine = [x for x in articles if x.get("author", "kenneth-ervik") == k and x.get("title")]
        rev = [x for x in articles if (x.get("reviewed") or {}).get("by") == k and x.get("author") != k]
        li = lambda xs: "".join(f'<li><a href="../artikler/{x["slug"]}.html">{H.escape(x["title"])}</a></li>' for x in sorted(xs, key=lambda x: x["title"]))
        first = a["name"].split()[0]
        body = (f'<section class="band"><div class="wrap art"><span class="kicker">Fagforfatter</span><h1>{a["name"]}</h1>'
                f'<p class="lead">{" · ".join(a["titles"])}</p>'
                + author_box("../", who=k, link=False)
                + f'<h2 id="erfaring">Godkjenninger og erfaring</h2><ul>' + "".join(f"<li>{c}</li>" for c in a["creds"]) + "</ul>"
                + f'<h2 id="artikler">Artikler av {first} ({len(mine)})</h2><ul class="src">{li(mine)}</ul>'
                + (f'<h2 id="gjennomgatt">Artikler {first} har gjennomgått faglig</h2><ul class="src">{li(rev)}</ul>' if rev else "")
                + f'<h2 id="slik">Slik jobber vi</h2><p>Alle artiklene på Kryp.as skrives eller kontrolleres av en autorisert skadedyrbekjemper. Fakta bygger på kildene som er lenket i hver artikkel, og vi skriver når artikkelen sist ble oppdatert. Les mer om <a href="../om-kryp.html#kilder">hvordan vi skriver</a> og om <a href="../om-kryp.html#produkter">produkter og lenker</a>.</p>'
                + f'<p class="small mute"><a href="{AUTHOR_PROFILE}" rel="noopener">{first} hos Skadedyrbutikken →</a></p></div></section>')
        desc = f'{a["name"]} er {a["titles"][0].lower()} med over 25 års erfaring. Her er godkjenningene hans og alle artiklene han har skrevet på Kryp.as.'
        (out / f"{k}.html").write_text(head(f'{a["name"]}, {a["titles"][0].lower()} – Kryp.as', desc, "../") + body + foot("../"), encoding="utf-8")


def authors_section():
    """Om Kryp.as: begge forfatterne med godkjenninger."""
    out = ""
    for k, a in AUTHORS.items():
        out += author_box("", who=k, link=False, anchor=True) + f'<h3>{a["name"].split()[0]}s godkjenninger og erfaring</h3><ul>' + "".join(f"<li>{c}</li>" for c in a["creds"]) + "</ul>"
        out += f'<p class="small"><a href="forfatter/{k}.html">Alle artiklene til {a["name"].split()[0]} →</a></p>'
    return out + f'<p class="small mute"><a href="{AUTHOR_PROFILE}" rel="noopener">Fagfolkene hos Skadedyrbutikken →</a></p>'


PRIVACY = '''<section class="band"><div class="wrap art">
<span class="kicker">Personvern</span><h1>Personvernerklæring</h1>
<p class="lead">Kryp.as samler inn så lite som mulig. Vi har ingen annonser, og vi setter ingen informasjonskapsler (cookies). For å gjøre sidene bedre bruker vi Microsoft Clarity til å se hvordan sidene brukes. Her står det hva som skjer når du bruker sidene og verktøyene.</p>
<p class="small mute">Sist oppdatert 10. desember 2026</p>
<h2 id="ansvarlig">Hvem er ansvarlig?</h2>
<p>Behandlingsansvarlig er {COMPANY}. Spørsmål om personvern sender du til <a href="mailto:post@skadedyrbutikken.no">post@skadedyrbutikken.no</a>.</p>
<h2 id="lese">Når du leser sidene</h2>
<p>Kryp.as ligger på GitHub Pages (GitHub Inc., USA). Som alle nettjenester mottar GitHub IP-adressen din for å kunne sende deg siden, og kan lagre den i logger for drift og sikkerhet. Vi har ikke tilgang til disse loggene og bruker dem ikke. GitHub opplyser at overføringer til USA skjer etter EU–US Data Privacy Framework. Se <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHubs personvernerklæring</a>.</p>
<p>Skrifter, bilder, lyd og skript hentes fra kryp.as selv, med ett unntak: statistikkskriptet fra Microsoft Clarity (se under). Ellers henter siden ikke noe fra Google eller andre tredjeparter når du leser.</p>
<h2 id="statistikk">Besøksstatistikk med Microsoft Clarity</h2>
<p>Vi bruker Microsoft Clarity fra Microsoft Corporation (USA) for å forstå hvordan sidene blir brukt, og hva vi bør gjøre bedre. Clarity registrerer hvordan du bruker siden: hvilke sider du ser, klikk, rulling og musebevegelser, omtrent hvor i verden du er (land), og hva slags enhet og nettleser du bruker. Ut fra dette lager Clarity varmekart og opptak av økter som vi kan spille av. Det du skriver i skjemafelt, blir skjult før noe sendes til Microsoft.</p>
<p>Clarity setter ingen informasjonskapsler hos oss. Derfor blir besøkene dine ikke koblet sammen fra side til side eller fra gang til gang. Opptakene slettes etter 30 dager, og samlet statistikk og varmekart etter 9 måneder. Grunnlaget er vår berettigede interesse i å forbedre nettstedet (personvernforordningen artikkel 6 nr. 1 bokstav f). Microsoft opplyser at overføringer til USA skjer etter EU–US Data Privacy Framework. Se <a href="https://www.microsoft.com/privacy/privacystatement" rel="noopener">Microsofts personvernerklæring</a>.</p>
<p>Vil du ikke være med i statistikken, kan du blokkere clarity.ms med en innholdsblokkerer i nettleseren. Sidene virker like godt uten.</p>
<h2 id="nettleseren">Det som lagres i nettleseren din</h2>
<p>Vi bruker ikke informasjonskapsler, heller ikke til statistikk. Noen verktøy lagrer et valg i nettleserens lokale lagring (localStorage), men bare når du selv gjør valget. Det sendes ikke til oss.</p>
<ul><li><b>sg-loc</b> og <b>sg-hero</b>: stedet du har valgt med «Vis det som gjelder der jeg bor», og bildet som hører til. Slettes med knappen «Glem» ved siden av stedet.</li>
<li><b>sg-fx</b>: at du har stoppet animasjonen øverst på forsiden.</li></ul>
<p>Du kan også slette alt i nettleserens innstillinger for nettstedsdata.</p>
<h2 id="sted">«Vis det som gjelder der jeg bor»</h2>
<p>Når du trykker på knappen, spør nettleseren om lov til å bruke posisjonen din. Posisjonen brukes i nettleseren til å finne fylket ditt. For å vise lokalt vær sendes posisjonen, avrundet til omtrent én kilometer, til Meteorologisk institutt (<a href="https://api.met.no/" rel="noopener">MET Norge</a>). Svarer ikke MET, brukes Open-Meteo (Sveits) i stedet. Velger du fylke i kartet, sendes ingen posisjon. Vi lagrer ikke posisjonen.</p>
<h2 id="bildeanalyse">Bildeanalysen «Finn ut hvilket dyr det er»</h2>
<p>Bildet du laster opp, sendes til tjenesten vår hos Cloudflare (Cloudflare Inc.), som sender det videre til KI-modeller for analyse: Google Gemini (Google LLC) og, som reserve, Cloudflare Workers AI. Bildet brukes bare til å lage svaret ditt. Vi lagrer det ikke, og det knyttes ikke til deg. Begge leverandørene opplyser at overføringer til USA skjer etter EU–US Data Privacy Framework.</p>
<p>Ikke last opp bilder der personer, bilskilt eller andre personopplysninger synes.</p>
<h2 id="misbruk">Grenser mot misbruk</h2>
<p>For å hindre misbruk og store kostnader har bildeanalysen og påmeldingen til nyhetsbrevet et tak på hvor mange ganger de kan brukes. Tjenesten teller derfor kall per IP-adresse. IP-adressen lagres ikke som den er, bare som en enveis-hash sammen med dagens dato, og tellingen slettes neste døgn. Grunnlaget er vår berettigede interesse i å beskytte tjenesten (personvernforordningen artikkel 6 nr. 1 bokstav f).</p>
<h2 id="nyhetsbrev">Nyhetsbrevet Skadedyrbrevet</h2>
<p>Melder du deg på, lagrer vi e-postadressen din, datoen du bekreftet og at påmeldingen kom fra Kryp.as. Grunnlaget er samtykket ditt (personvernforordningen artikkel 6 nr. 1 bokstav a). Adressen ligger hos e-posttjenesten Brevo (Sendinblue SAS, Frankrike), som sender brevene for oss. Du må bekrefte adressen før du får brev, og du kan melde deg av med lenken i hver e-post. Da fjernes du fra listen.</p>
<h2 id="lenker">Lenker til Skadedyrbutikken</h2>
<p>Lenkene til nettbutikken har en kode (utm_source=kryp.as) som forteller butikken at du kom fra Kryp.as. Når du er i butikken, gjelder <a href="https://skadedyrbutikken.no/kundeservice/personvernregler?utm_source=kryp.as&amp;utm_medium=referral&amp;utm_campaign=personvern" rel="noopener">personvernreglene til Skadedyrbutikken</a>.</p>
<h2 id="rettigheter">Rettighetene dine</h2>
<p>Du kan be om innsyn i, retting av og sletting av opplysninger om deg, og du kan trekke tilbake samtykket ditt når som helst. Skriv til <a href="mailto:post@skadedyrbutikken.no">post@skadedyrbutikken.no</a>. Mener du at vi behandler opplysninger i strid med reglene, kan du klage til <a href="https://www.datatilsynet.no/" rel="noopener">Datatilsynet</a>.</p>
</div></section>
'''.replace("{COMPANY}", COMPANY)



A11Y = '''<section class="band"><div class="wrap art">
<span class="kicker">Tilgjengelighet</span><h1>Tilgjengelighetserklæring</h1>
<p class="lead">Kryp.as skal kunne brukes av alle, også med skjermleser, tastatur, forstørrelse eller på en liten skjerm. Målet er at sidene oppfyller WCAG 2.1 på nivå AA, slik forskrift om universell utforming av IKT krever, og vi følger også WCAG 2.2 der vi kan.</p>
<p class="small mute">Sist oppdatert 28. november 2026</p>
<h2 id="status">Slik har vi testet</h2>
<ul><li>Alle sidene er testet automatisk med axe-core mot WCAG 2.0, 2.1 og 2.2 på nivå A og AA, både i mobil- og skjermbredde. Testen fant ingen feil.</li>
<li>Vi har sjekket manuelt at sidene kan brukes med tastatur, at fokus vises tydelig, at innholdet tilpasser seg 320 piksler bredde uten sideveis rulling, og at teksten kan forstørres.</li>
<li>Animasjonen øverst på forsiden kan stoppes med en knapp, og den vises ikke hvis du har slått av bevegelse i innstillingene på maskinen eller telefonen.</li>
<li>Alle podkastepisodene har fullstendig tekstversjon («Les hele samtalen»).</li>
<li>Bildene har tekstalternativ. Bilder som bare pynter, er merket slik at skjermlesere hopper over dem.</li></ul>
<p>Automatiske tester finner ikke alle feil. Finner du noe som ikke fungerer for deg, vil vi gjerne vite det.</p>
<h2 id="kjente">Kjente begrensninger</h2>
<ul><li>Bildeanalysen gir et KI-forslag basert på bildet ditt. Kan du ikke bruke bilde, kan du velge tegnene du har sett i fanen «Velg tegn i stedet».</li>
<li>Kartet over Norge kan brukes med tastatur (Tab og Enter). Du kan også bruke knappen «Vis det som gjelder der jeg bor».</li></ul>
<h2 id="tilbakemelding">Gi oss beskjed</h2>
<p>Skriv til <a href="mailto:post@skadedyrbutikken.no?subject=Tilgjengelighet%20p%C3%A5%20Kryp.as">post@skadedyrbutikken.no</a> og fortell hvilken side det gjelder og hva som ikke fungerte. Vi svarer så raskt vi kan.</p>
<p>Får du ikke svar, eller er du ikke fornøyd med svaret, kan du kontakte <a href="https://www.uutilsynet.no/" rel="noopener">Tilsynet for universell utforming av ikt</a>.</p>
<p class="small mute">Kryp.as drives av {COMPANY}.</p>
</div></section>
'''.replace("{COMPANY}", COMPANY)

PODCAST_T = '''<section class="band dark"><div class="wrap ahero">
<div><span class="kicker">Podkast</span><h1>Kryp &amp; kunnskap</h1>
<p class="mute" style="font-size:19px;max-width:44ch">En podkast om skadedyr i hus, hage og bedrift. To programledere, ett skadedyr per episode, og konkrete råd du kan bruke samme dag.</p></div>
<div class="ph"><img src="assets/img/studio.webp" alt="Podkaststudio" onerror="this.remove()"></div>
</div></section>
<section class="band"><div class="wrap" style="max-width:900px">
{PLAYER}
<h2 style="margin-top:64px">Alle episoder</h2>
{EPISODES}
<p class="small mute" style="margin-top:18px">Stemmene er laget med kunstig intelligens (Gemini). Manus er skrevet fra fagartiklene.</p>
</div></section>
'''

def episodes():
    import html
    eps = []
    for f in sorted((pathlib.Path(__file__).resolve().parent.parent / "podcast").glob("*.txt")):
        lines = f.read_text().splitlines()
        meta = {l[2:].split(":", 1)[0].strip(): l.split(":", 1)[1].strip() for l in lines if l.startswith("# ") and ":" in l and l[2:].split(":", 1)[0].strip() in ("title", "desc", "article")}
        rows = [l.split(":", 1) for l in lines if l.strip() and not l.startswith("#")]
        eps.append({"n": int(f.stem[:2]), "slug": f.stem, "page": f.stem[3:] if f.stem[2:3] == "-" else f.stem,
                    "title": meta.get("title", f.stem), "desc": meta.get("desc", ""),
                    "articles": [x.strip() for x in meta.get("article", "").split(",") if x.strip()],
                    "audio": (ROOT / "assets/podcast" / (f.stem + ".mp3")).exists(),
                    "tr": "".join(f'<p><b>{html.escape(n)}</b> {html.escape(t.strip())}</p>' for n, t in rows)})
    # En episode om en artikkel som er planlagt publisert senere, venter til artikkelen er ute (se SCHEDULED i articles.py).
    import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from articles import SCHEDULED
    later = {a["slug"] for a in SCHEDULED}
    return [e for e in eps if not (e["articles"] and e["articles"][0] in later)]


def episode_list():
    import html
    import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from articles import ARTICLES as _A
    T = {a["slug"]: a["title"] for a in _A}
    rel = lambda e: "".join(f'<a class="small" href="artikler/{s}.html">Les artikkelen: {html.escape(T[s])} →</a><br>' for s in e["articles"] if s in T)
    return '<div style="display:grid;gap:14px">' + "".join(f'''<div id="ep-{e["n"]}" style="border-bottom:1px solid var(--line);padding:20px 0;scroll-margin-top:90px"><span class="small mute">Episode {e["n"]}</span><br><b><a href="podkast/{e["page"]}.html">{html.escape(e["title"])}</a></b><br><span class="small mute">{html.escape(e["desc"])}</span><br>{rel(e)}
<audio controls preload="none" src="assets/podcast/{e["slug"]}.mp3" style="width:100%;margin-top:10px"></audio>
<details class="trans"><summary>Les hele samtalen</summary>{e["tr"]}</details></div>''' for e in reversed(episodes()) if e["audio"]) + '</div>'


def episode_pages():
    """Én side per episode (podkast/<slug>.html) med lyd, hele samtalen og lenker til artiklene, så hver episode kan finnes i søk."""
    import html, sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from articles import ARTICLES as _A
    T = {a["slug"]: a["title"] for a in _A}
    eps = [e for e in episodes() if e["audio"]]
    (ROOT / "podkast").mkdir(exist_ok=True)
    for i, e in enumerate(eps):
        rel = "".join(f'<li><a href="../artikler/{s}.html">{html.escape(T[s])}</a></li>' for s in e["articles"] if s in T)
        prv = eps[i - 1] if i else None
        nxt = eps[i + 1] if i + 1 < len(eps) else None
        nav = ((f'<a href="{prv["page"]}.html">← Episode {prv["n"]}: {html.escape(prv["title"])}</a>' if prv else "") +
               (f'<a href="{nxt["page"]}.html" style="margin-left:auto">Episode {nxt["n"]}: {html.escape(nxt["title"])} →</a>' if nxt else ""))
        body = f'''<section class="band"><div class="wrap" style="max-width:900px">
<p class="small"><a href="../podkast.html">Kryp &amp; kunnskap</a> · Episode {e["n"]}</p>
<h1 style="font-size:clamp(32px,4.4vw,52px)">{html.escape(e["title"])}</h1>
<p class="mute" style="font-size:19px;max-width:52ch">{html.escape(e["desc"])}</p>
<audio controls preload="none" src="../assets/podcast/{e["slug"]}.mp3" style="width:100%;margin:18px 0"></audio>
{('<h2 style="font-size:24px">Les artikkelen</h2><ul>' + rel + '</ul>') if rel else ""}
<h2 style="font-size:24px">Hele samtalen</h2>
<div class="trans">{e["tr"]}</div>
<nav class="small" aria-label="Andre episoder" style="display:flex;gap:16px;flex-wrap:wrap;margin-top:40px;border-top:1px solid var(--line);padding-top:16px">{nav}</nav>
<p class="small mute" style="margin-top:18px">Stemmene er laget med kunstig intelligens (Gemini). Manus er skrevet fra fagartiklene på Kryp.as. <a href="../podkast.html">Alle episoder</a></p>
</div></section>
'''
        title = f'{e["title"]} – Kryp & kunnskap #{e["n"]}'
        if len(title) > 70: title = e["title"][:70]
        (ROOT / "podkast" / f'{e["page"]}.html').write_text(head(html.escape(title), html.escape(e["desc"]), "../") + body + foot("../"), encoding="utf-8")


def player():
    import html
    e = [x for x in episodes() if x["audio"]][-1]
    tr = e["tr"]
    return f'''<div class="player" id="pl">
<span class="kicker">Episode {e["n"]} · Nyeste</span>
<h2 style="font-size:clamp(30px,3.6vw,44px)">{html.escape(e["title"])}</h2>
<p class="mute">{html.escape(e["desc"])}</p>
<audio id="au" preload="none" src="assets/podcast/{e["slug"]}.mp3"></audio>
<div class="pbar"><button class="pbtn" id="pb" type="button" aria-label="Spill av"><svg viewBox="0 0 24 24" width="22" height="22"><path id="pi" d="M7 4.5v15l13-7.5z" fill="currentColor"/></svg></button>
<div class="ptrack"><input id="ps" type="range" min="0" max="1000" value="0" aria-label="Posisjon"><div class="ptime"><span id="pc">0:00</span><span id="pd">–:––</span></div></div></div>
<p class="small mute" id="pmsg" style="margin:10px 0 0"></p>
<details class="trans"><summary>Les hele samtalen</summary>{tr}</details>
</div>
<script>{{
const a=document.getElementById('au'),b=document.getElementById('pb'),i=document.getElementById('pi'),s=document.getElementById('ps'),c=document.getElementById('pc'),d=document.getElementById('pd');
const f=t=>isFinite(t)?Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0'):'–:––';
b.onclick=()=>{{if(a.paused){{a.play().catch(()=>{{document.getElementById('pmsg').textContent='Lyden er ikke klar ennå.'}})}}else a.pause()}};
a.onplay=()=>{{i.setAttribute('d','M7 4.5h3.5v15H7zM13.5 4.5H17v15h-3.5z');b.setAttribute('aria-label','Pause')}};
a.onpause=()=>{{i.setAttribute('d','M7 4.5v15l13-7.5z');b.setAttribute('aria-label','Spill av')}};
a.onloadedmetadata=()=>{{d.textContent=f(a.duration)}};
a.ontimeupdate=()=>{{c.textContent=f(a.currentTime);if(a.duration)s.value=1000*a.currentTime/a.duration}};
s.oninput=()=>{{if(a.duration)a.currentTime=s.value/1000*a.duration}};
a.onerror=()=>{{document.getElementById('pmsg').textContent='Lyden lages fortsatt. Prøv igjen om litt.'}};
// Varigheten hentes etter at siden er lastet, så lydfilen ikke konkurrerer med tekst og bilder om båndbredden.
const md=()=>{{if(a.paused&&!a.currentTime&&a.preload==='none'){{a.preload='metadata';a.load()}}}};document.readyState==='complete'?md():addEventListener('load',md,{{once:true}});
}}</script>'''


def regional_pages():
    import json, html as H, sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    from articles import ARTICLES as RA, REGION_ARTICLES, EXTRA
    from tools import TOOLS
    from tools_extra import TOOLS_EXTRA
    TOOLS = {**TOOLS, **{k: (t, d, f()) for k, (t, d, f) in TOOLS_EXTRA.items()}}
    RN = {"ost": "Østlandet", "sor": "Sørlandet", "vest": "Vestlandet", "midt": "Trøndelag", "nord": "Nord-Norge"}
    CHECK = {"fukt-solvkre-skjeggkre": "Sølvkre eller skjeggkre?", "stokkmaur-eller-skogsmaur": "Stokkmaur eller skogsmaur?", "vepsebol": "Veps, humle eller bie?",
             "humler-og-bier-i-veggen": "Humle, bie eller veps?", "husbukk": "Husbukk eller borebille?", "stripet-borebille": "Borebille eller husbukk?",
             "klesmoll-og-pelsbille": "Møll eller pelsbille?", "rotter-i-byen": "Rotte eller mus?", "mus-pa-garden": "Husmus eller skogmus?",
             "smagnagerar": "Hvilken gnager er det?", "fluer-om-hosten": "Hvilket insekt er det?", "flatt-langs-kysten": "Flått eller noe annet?",
             "brunskogsnegl": "Brunskogsnegl eller annen snegl?", "hoggorm": "Hoggorm eller buorm?", "mus-i-veggen": "Mus eller rotte?", "musebaesj": "Mus, rotte eller flaggermus?", "rengjoring-etter-mus": "Hvilken gnager har du?",
             "mus-om-hosten": "Mus eller rotte?", "veggedyr-pa-reise": "Veggedyr eller noe annet?"}
    import lexicon
    BYID = lexicon.load(ROOT.parent)
    import re as _re, datetime as _dt
    MND = ["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "desember"]
    def _slug(t):
        t = _re.sub(r"<[^>]+>", "", t).lower()
        for x, y in (("æ", "ae"), ("ø", "o"), ("å", "a")): t = t.replace(x, y)
        return _re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60]
    EPS = episodes()
    for a in RA:
        cmpb = lexicon.article_compare(a["slug"], BYID)
        q = CHECK.get(a["slug"])
        chk = f'<p style="margin-top:22px"><a class="btn y arrow" href="../index.html#hvadet">{q} Last opp et bilde </a></p>' if q else ""
        box = f'<div class="box"><b>Usikker på hva du har funnet?</b>Last opp et bilde, så får du et forslag til art med kjennetegnene vurderingen bygger på, kontrollert mot Folkehelseinstituttets skadedyrhåndbok. <a href="../index.html#hvadet">Finn ut hvilket dyr det er →</a></div>' if q else ""
        regs = ", ".join(RN[r] for r in a["regions"])
        bys = {b["slug"]: b for b in RA}
        pick = [bys[s] for s in RELATED.get(a["slug"], []) if s in bys and s != a["slug"]]
        same = [b for b in RA if b is not a and b["cat"] == a["cat"] and b not in pick]
        others = (pick + same + [b for b in RA if b is not a and b not in pick and b not in same and set(b["regions"]) & set(a["regions"])])[:3]
        # Overskrifter får id-er, og lange artikler får en innholdsliste.
        heads = []
        def _h2(m):
            txt = m.group(1); i = _slug(txt); heads.append((i, _re.sub(r"<[^>]+>", "", txt))); return f'<h2 id="{i}">{txt}</h2>'
        body = _re.sub(r"<h2>(.*?)</h2>", _h2, a["body"])
        if cmpb: body = body.replace("</p>", "</p>" + cmpb, 1)
        body = tables_a11y(body)
        # Innholdslisten står øverst, og på brede skjermer følger den med i margen mens du leser (CSS: .toc .tocin sticky).
        toc = ('<nav class="toc" aria-label="Innhold"><div class="tocin"><b>I denne artikkelen</b><ol>' + "".join(f'<li><a href="#{i}">{H.escape(t)}</a></li>' for i, t in heads) +
               ('<li><a href="#vanlige-sporsmal">Vanlige spørsmål</a></li>' if a.get("faq") else "") + '</ol></div></nav>' + TOC_JS) if len(heads) >= 4 else ""
        faq = ('<h2 id="vanlige-sporsmal">Vanlige spørsmål</h2><div class="faqs">' +
               "".join(f'<details><summary>{H.escape(qq)}</summary><p>{aa}</p></details>' for qq, aa in a["faq"]) + '</div>') if a.get("faq") else ""
        kort = ('<aside class="kort" aria-label="Kort fortalt"><b>Kort fortalt</b><ul>' + "".join(f"<li>{H.escape(k)}</li>" for k in a["kort"]) + '</ul></aside>') if a.get("kort") else ""
        ep = next((e for e in reversed(EPS) if a["slug"] in e["articles"] and e["audio"]), None)
        a["episode"] = ep
        pod = (f'''<aside class="podbox" aria-label="Podkast"><div class="pbh"><span class="pbi" aria-hidden="true"><svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1v-6h3zM3 19a2 2 0 0 0 2 2h1v-6H3z"/></svg></span><div><span class="kicker">Hør episoden · Kryp &amp; kunnskap #{ep["n"]}</span><b>{H.escape(ep["title"])}</b></div></div>
<p class="small mute">{H.escape(ep["desc"])}</p><audio controls preload="none" src="../assets/podcast/{ep["slug"]}.mp3"></audio>
<a class="small" href="../podkast/{ep["page"]}.html">Les hele samtalen →</a> · <a class="small" href="../podkast.html">Flere episoder</a></aside>''') if ep else ""
        upd = a.get("updated", "2026-11-24"); d = _dt.date.fromisoformat(upd)
        alt = H.escape(a.get("alt", ""))
        body = f'''<section class="band" style="padding-bottom:0"><div class="wrap ahero">
<div><span class="kicker">{a["cat"]} · {a["min"]} min · {regs}</span><h1 style="font-size:clamp(34px,4.6vw,56px)">{H.escape(a["title"])}</h1><p class="mute" style="font-size:19px;max-width:46ch">{H.escape(a["lead"])}</p><div class="meta"><span>Av <a href="../forfatter/{AUTHORS[a.get("author", "kenneth-ervik")]["slug"]}.html" style="color:inherit;text-decoration:underline;text-underline-offset:2px">{AUTHORS[a.get("author", "kenneth-ervik")]["name"]}</a>, {AUTHORS[a.get("author", "kenneth-ervik")]["titles"][0].lower()}</span><span>Oppdatert <time datetime="{upd}">{d.day}. {MND[d.month - 1]} {d.year}</time></span>{reviewed(a)}</div>{chk}</div>
<div class="ph" data-label="{H.escape(a["cat"])}"><img src="../assets/img/{a["img"]}.webp" alt="{alt}" fetchpriority="high" onerror="this.parentNode.dataset.ph=1;this.remove()"></div>
</div></section>
<div class="readbar" aria-hidden="true"></div><article class="band"><div class="art">{hub_link(a["slug"])}{kort}{pod}{toc}{body}
{box}
{kjenn(a["slug"])}
{recs("art:" + a["slug"], "art-" + a["slug"]) or (prod(*a["prod"], "art-" + a["slug"]) if a["prod"] else "")}
{faq}
<h2 id="kilder">Kilder</h2><ul class="small src">{"".join(f'<li><a href="{u}" rel="noopener">{H.escape(t)}</a></li>' for t, u in a["sources"])}</ul>
{author_box(book=book_card(a["slug"], "bok-" + a["slug"]), who=a.get("author", "kenneth-ervik"))}
<p class="small mute">Artikkelen bygger på kildene over. Den erstatter ikke råd fra lege eller veterinær, eller en befaring der du bor.</p>
{('<h2>Les også</h2><div class="also">' + "".join(f'<a href="{b["slug"]}.html"><div class="ph" data-label="{H.escape(b["cat"])}"><img src="../assets/img/{b["img"]}.webp" alt="" loading="lazy" onerror="this.parentNode.dataset.ph=1;this.remove()"></div><span class="small mute">{H.escape(b["cat"])}</span><b>{H.escape(b["title"])}</b></a>' for b in others) + '</div>') if others else ""}
</div></article>'''
        st = a.get("seo_title") or a["title"]
        title_tag = st + " – Kryp.as" if len(st) <= 50 else st
        (ROOT / "artikler" / (a["slug"] + ".html")).write_text(head(H.escape(title_tag), H.escape(a.get("desc") or a["lead"]), "../") + body + foot("../"), encoding="utf-8")
    allart = [{k: a[k] for k in ("slug", "title", "cat", "img", "regions", "months")} for a in RA]
    (ROOT / "data" / "articles.json").write_text(json.dumps(allart, ensure_ascii=False, indent=1), encoding="utf-8")
    old = ROOT / "data" / "regions.json"
    if old.exists(): old.unlink()
    for slug, (title, desc, body) in TOOLS.items():
        f = ROOT / "verktoy" / (slug + ".html"); f.parent.mkdir(exist_ok=True)
        r = recs("tool:" + slug, slug, "Utstyret du trenger")
        r = f'<section class="band" style="padding-top:0"><div class="wrap">{r}</div></section>' if r else ""
        f.write_text(head(title + " – Kryp.as" if len(title) <= 50 else title, desc, "../") + body + r + foot("../"), encoding="utf-8")


NOT_FOUND = """<section class="band"><div class="wrap art">
<span class="kicker">Fant ikke siden</span><h1>Her var det tomt</h1>
<p class="lead">Siden du lette etter, finnes ikke lenger, eller adressen er skrevet litt feil. Kanskje har den flyttet. Prøv søket, eller start et av stedene under.</p>
<p><button class="btn y" type="button" data-search>Søk i Kryp.as</button></p>
<h2>Mange starter her</h2>
<ul>{POPULAR}</ul>
<h2>Andre steder å starte</h2>
<ul><li><a href="/leksikon/">Kjenn igjen dyret</a> – leksikon med bilder og kjennetegn</li>
<li><a href="/#hvadet">Hva er det?</a> – last opp et bilde og få forslag til art</li>
<li><a href="/tema/">Temaer</a> – mus og rotter, småkryp inne, hytta, hage og tomt</li>
<li><a href="/sporsmal-og-svar.html">Spørsmål og svar</a></li>
<li><a href="/">Til forsiden</a></li></ul>
<p class="small mute">Fant du en lenke som ikke virker? Skriv til <a href="mailto:post@skadedyrbutikken.no?subject=D%C3%B8d%20lenke%20p%C3%A5%20Kryp.as">post@skadedyrbutikken.no</a>, så retter vi den.</p>
</div></section>
"""
POPULAR_404 = ["bli-kvitt-mus", "tegn-pa-mus", "fukt-solvkre-skjeggkre", "rotter-i-huset", "veggedyr-hjemme", "musefeller"]

if __name__ == "__main__":
    regional_pages()
    import extra, lexicon; lexicon.BOOK = book_card; extra.build(head, foot, prod, recs); extra.newsletter_pages(head, foot); extra.credits_page(head, foot); extra.articles_index(head, foot)
    import hubs, json as _json
    from articles import ARTICLES as _ALL
    _kb = _json.loads((ROOT.parent / "kb/species.json").read_text())["species"]
    hubs.build(head, foot, ROOT, {x["slug"]: x for x in _ALL}, {extra.SLUG[s["id"]]: s["name"] for s in _kb})
    for path, (title, desc, body) in ARTICLES.items():
        f = ROOT / path; f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(head(title, desc, "../") + body + foot("../"), encoding="utf-8")
    author_pages(head, foot, _ALL)
    import myths; myths.build(head, foot)
    _T = {a["slug"]: a["title"] for a in _ALL}
    (ROOT / "404.html").write_text(head("Fant ikke siden – Kryp.as", "Siden finnes ikke. Søk i Kryp.as eller start med de mest leste artiklene om skadedyr.", "/")
        + NOT_FOUND.replace("{POPULAR}", "".join(f'<li><a href="/artikler/{s}.html">{H.escape(_T[s])}</a></li>' for s in POPULAR_404 if s in _T)) + foot("/"), encoding="utf-8")
    (ROOT / "om-kryp.html").write_text(head("Om Kryp.as – hvem vi er og hvordan vi skriver", "Kryp.as er en norsk fagside om skadedyr, skrevet av Kenneth Ervik og Trond Evensen, autoriserte skadedyrbekjempere. Slik velger vi kilder og produkter.", "") + ABOUT.replace("{AUTHORBOX}", authors_section()) + foot(""), encoding="utf-8")
    (ROOT / "personvern.html").write_text(head("Personvernerklæring – Kryp.as", "Hva Kryp.as samler inn, og hva som skjer med bildet, posisjonen og e-postadressen din når du bruker verktøyene. Ingen annonser og ingen informasjonskapsler.", "") + PRIVACY + foot(""), encoding="utf-8")
    (ROOT / "tilgjengelighet.html").write_text(head("Tilgjengelighetserklæring – Kryp.as", "Slik arbeider Kryp.as med universell utforming (WCAG 2.1 AA), hvordan sidene er testet, og hvordan du gir beskjed om noe ikke fungerer.", "") + A11Y + foot(""), encoding="utf-8")
    (ROOT / "data" / "episodes.json").write_text(json.dumps([{"n": e["n"], "title": e["title"], "articles": e["articles"]} for e in reversed(episodes()) if e["audio"]], ensure_ascii=False, indent=1), encoding="utf-8")
    episode_pages()
    (ROOT / "podkast.html").write_text(head("Podkast om skadedyr: Kryp & kunnskap – Kryp.as", "Podkast om skadedyr i hus, hage og hytte. Marte og Jonas tar ett skadedyr per episode, med råd fra fagartiklene på Kryp.as.", "") + PODCAST_T.replace("{PLAYER}", player()).replace("{EPISODES}", episode_list()) + foot(""), encoding="utf-8")
    print("ok")
