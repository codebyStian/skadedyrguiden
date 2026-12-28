"""Temasider (site/tema/): samler artikler, leksikonsider og verktøy om ett tema.

Hvorfor: én sterk oversiktsside per tema hjelper Google å forstå hva Kryp.as kan mest om (temaklynger), gir de brede
søkene («mus i huset», «skadedyr på hytta») en side å lande på, og gir hver artikkel lenker fra en side som er tett
på temaet. Hver artikkel lenker tilbake til temaet sitt (page.py: hub_link), og brødsmulene går via temaet (seo.py).
Tekstene her er korte oversikter; selve rådene står i artiklene.
"""
import html as H

# Hvert tema: slug, navn, titler, ingress, «start her», grupper av artikler, leksikonsider og verktøy.
HUBS = [
    {"slug": "mus-og-rotter", "name": "Mus og rotter",
     "h1": "Mus og rotter i hus, hytte og hage",
     "seo_title": "Mus og rotter i huset: kjenn igjen, fang og forebygg",
     "desc": "Alt om mus og rotter i hus og hytte: tegn på besøk, lyder i veggen, bæsj, feller, rengjøring og hvordan du tetter huset. Samlet på ett sted.",
     "img": "mus",
     "intro": ["Mus og rotter er de skadedyrene nordmenn oftest får besøk av. Musene trekker inn når det blir kaldt om høsten, mens rottene holder til der det er mat, vann og ly hele året – i kjellere, under terrasser og langs avløp.",
               "Her finner du alt vi har skrevet om gnagere: hvordan du ser forskjell på mus og rotter, hva lydene i veggen betyr, hvordan du fanger dem, rengjør trygt etterpå og stenger dem ute til neste sesong."],
     "start": ["bli-kvitt-mus", "tegn-pa-mus", "rotter-i-huset"],
     "groups": [("Finn ut hva du har", ["tegn-pa-mus", "musebaesj", "mus-i-veggen", "lukt-av-dod-mus", "spissmus"]),
                ("Mus i huset", ["bli-kvitt-mus", "mus-om-hosten", "rengjoring-etter-mus", "smagnagerar", "mus-pa-garden"]),
                ("Fange og holde dem ute", ["musefeller", "musegift-forbudt", "tett-huset-mot-mus", "husrad-mot-mus", "ultralyd-mot-mus"]),
                ("Bil, bobil og båt", ["mus-i-bilen"]),
                ("Rotter", ["rotter-i-huset", "rotter-i-toalettet", "rotter-i-hagen", "rotter-hos-naboen", "rotter-i-byen", "fuglemating-uten-rotter"])],
     "species": ["husmus", "skogmus", "klatremus", "rodmus", "brunrotte"],
     "tools": [("diagnose", "Hva er det? Diagnose på fire spørsmål"), ("tett-huset", "Sjekkliste: tett huset mot mus"), ("fellekalkulator", "Hvor mange musefeller trenger du?"), ("handleliste", "Handleliste med pris")]},
    {"slug": "hytta", "name": "Skadedyr på hytta",
     "h1": "Skadedyr på hytta: steng riktig, åpne trygt",
     "seo_title": "Skadedyr på hytta: mus, rengjøring og vinterstenging",
     "desc": "Slik holder du mus og andre skadedyr ute av hytta mens den står tom, og slik åpner du den trygt igjen. Sjøhytte, fjellhytte og rengjøring etter mus.",
     "img": "region-sor",
     "intro": ["En hytte som står tom i uker, er perfekt for mus: stille, tørr og full av gjemmesteder. Det er derfor det er lurt å stenge hytta riktig om høsten og åpne den med litt omtanke om våren.",
               "Her har vi samlet rådene for hytteeiere – fra sjøhytta på Sørlandet til fjellhytta – om å tette, sette feller, rengjøre trygt etter mus og hva du kan møte ute på tomta."],
     "start": ["hytta-ved-sjoen", "fjellhytta", "rengjoring-etter-mus"],
     "groups": [("Steng og åpne hytta", ["hytta-ved-sjoen", "fjellhytta", "mus-i-boden", "mus-i-baten", "tett-huset-mot-mus", "mus-om-hosten"]),
                ("Etter musebesøk", ["rengjoring-etter-mus", "rodmus-og-musepest", "harepest", "rotte-eller-mus", "musebaesj", "musefeller", "smagnagerar"]),
                ("Denne måneden", ["manedens-skadedyr-desember", "manedens-skadedyr-januar"]),
                ("Ute på tomta", ["mar-pa-loftet", "hoggorm", "flatt-langs-kysten", "maker-pa-taket"])],
     "species": ["skogmus", "husmus", "skogflatt"],
     "tools": [("hyttesjekk", "Sjekkliste: steng hytta for vinteren"), ("tett-huset", "Sjekkliste: tett huset mot mus"), ("fellekalkulator", "Hvor mange musefeller trenger du?")]},
    {"slug": "smakryp-inne", "name": "Småkryp inne",
     "h1": "Småkryp inne: kjøkken, bad og soverom",
     "seo_title": "Småkryp i huset: maur, møll, skjeggkre og veggedyr",
     "desc": "Maur på kjøkkenet, møll i skapet, skjeggkre på badet eller veggedyr i sengen? Finn ut hva du har, om det er skadelig, og hva du gjør.",
     "img": "skjeggkre",
     "intro": ["De fleste småkryp du finner inne, er ufarlige gjester. Noen få er skadedyr som sprer seg og må tas på alvor – som veggedyr, tysk kakerlakk og melmøll i matskapet.",
               "Her er artiklene om insekter og andre småkryp inne i boligen, sortert etter hvor du finner dem. Start med å finne ut hvilket dyr det er; det avgjør hva som virker."],
     "start": ["sma-kryp-i-huset", "fukt-solvkre-skjeggkre", "bitt-om-natten"],
     "groups": [("Kjøkkenet", ["sma-kryp-i-huset", "maur-pa-kjokkenet", "sukkermaur", "maur-om-vinteren", "smabiller-i-kjokkenet", "melmoll-i-kjokkenskapet", "fruktfluer", "kakerlakk"]),
                ("Bad, kjeller og fukt", ["fukt-solvkre-skjeggkre", "skjeggkre-ate", "tusenbein-og-skrukketroll", "sma-fluer-i-potteplanter"]),
                ("Soverom og klær", ["bitt-om-natten", "skabb-eller-veggedyr", "lopper-pa-katt-og-hund", "bruktkjop-uten-skadedyr", "insekter-som-ligner-veggedyr", "fuglelopper-i-senga", "veggedyr-hjemme", "veggedyr-pa-reise", "klesmoll-og-pelsbille"]),
                ("Ufarlige gjester", ["edderkopper-i-huset", "fluer-om-hosten", "insekter-i-veden", "spissmus"]),
                ("Denne måneden", ["manedens-skadedyr-desember", "manedens-skadedyr-januar"])],
     "species": ["skjeggkre", "solvkre", "svart-jordmaur", "melmoll", "brodbille", "tysk-kakerlakk", "klesmoll", "pelsmoll", "brun-pelsbille", "husflue", "spyfluer", "loftsflue", "stor-husedderkopp", "tusenbein", "skrukketroll", "veggedyr", "svaletege"],
     "tools": [("diagnose", "Hva er det? Diagnose på fire spørsmål"), ("reisesjekk", "Sjekkliste: veggedyr på reise")]},
    {"slug": "treskadedyr", "name": "Treskadedyr og huset",
     "h1": "Treskadedyr og skader på huset",
     "seo_title": "Treskadedyr: husbukk, borebille og stokkmaur i huset",
     "desc": "Hull i treverket, sagmugg eller knirkelyder? Slik kjenner du igjen husbukk, stripet borebille og stokkmaur, og hva det betyr ved kjøp og salg av bolig.",
     "img": "husbukk",
     "intro": ["Insekter som lever i treverk, kan gjøre skade på bærende konstruksjoner over tid. Tidlige tegn er små hull, fint borestøv eller sagmugg – og noen ganger lyder fra takbjelkene.",
               "Her finner du artiklene om treskadedyr og om andre dyr som kan gjøre skade på selve huset, og hva du bør vite når du kjøper eller selger bolig."],
     "start": ["husbukk", "stripet-borebille", "stokkmaur-eller-skogsmaur"],
     "groups": [("Insekter i treverket", ["husbukk-eller-borebille", "husbukk", "stripet-borebille", "stokkmaur-eller-skogsmaur", "insekter-i-veden"]),
                ("Dyr i vegger og på loftet", ["humler-og-bier-i-veggen", "flaggermus-pa-loftet", "mar-pa-loftet", "mus-i-veggen"]),
                ("Kjøp og salg", ["skadedyr-ved-boligkjop"])],
     "species": ["husbukk", "stripet-borebille", "stokkmaur", "rod-skogsmaur"],
     "tools": []},
    {"slug": "hage-og-tomt", "name": "Hage og tomt",
     "h1": "Skadedyr i hagen og på tomta",
     "seo_title": "Skadedyr i hagen: veps, brunsnegl, grevling og hoggorm",
     "desc": "Vepsebol, brunsnegl, grevling, hoggorm, flått og måker: hva du kan gjøre selv, hva du har lov til, og når du bør la naturen være i fred.",
     "img": "veps",
     "intro": ["Ute er det dyrene som bor der, og vi som er gjester. Mange av dem er nyttige eller fredet, og ofte er det beste rådet å tilpasse seg i stedet for å bekjempe.",
               "Her er rådene om dyr i hagen og på tomta: når et vepsebol må fjernes, hvordan du tar brunsnegl, hva du har lov til med grevling og måker, og hvordan du unngår flått- og ormebitt."],
     "start": ["vepsebol", "brunskogsnegl", "flatt-langs-kysten"],
     "groups": [("Veps, humler og bier", ["vepsebol", "veps-om-hosten", "humler-og-bier-i-veggen"]),
                ("Hagen", ["vand-i-hagen", "rotter-i-hagen", "rotter-i-honsehuset", "fluer-og-rotter-i-stallen", "brunskogsnegl", "grevling-pa-tomta", "fuglemating-uten-rotter"]),
                ("Tur og uteliv", ["flattvaksine", "flatt-i-hagen", "flatt-langs-kysten", "hoggorm"]),
                ("Fugler og flaggermus", ["maker-pa-taket", "flaggermus-pa-loftet"])],
     "species": ["vand", "grevling", "humler", "hoggorm", "flaggermus", "stikkeveps", "kjempetreveps", "skogflatt", "rod-skogsmaur"],
     "tools": []},
    {"slug": "ansvar-og-regler", "name": "Ansvar og regler",
     "h1": "Skadedyr: ansvar, regler og når du trenger hjelp",
     "seo_title": "Skadedyr og ansvar: hvem betaler, regler og skadedyrfirma",
     "desc": "Hvem betaler for skadedyr i leilighet, borettslag og sameie? Hva bør du vite før du ringer et skadedyrfirma, ved boligkjøp og i matbedrifter?",
     "img": "hero",
     "intro": ["Skadedyr handler ofte like mye om ansvar som om dyr: hvem skal betale, hvem skal varsles, og hva sier reglene? Svaret avhenger av om du eier, leier eller bor i borettslag eller sameie.",
               "Her har vi samlet artiklene og verktøyene om ansvar, regler og samarbeid med fagfolk – for boligeiere, leietakere, styrer og bedrifter."],
     "start": ["hvem-betaler-for-skadedyr", "for-du-ringer-skadedyrfirma", "skadedyr-ved-boligkjop"],
     "groups": [("Bolig", ["hvem-betaler-for-skadedyr", "skadedyr-og-forsikring", "skadedyr-ved-boligkjop", "rotter-i-byen", "rotter-hos-naboen", "skadedyr-i-borettslag", "musegift-forbudt"]),
                ("Når du trenger hjelp", ["for-du-ringer-skadedyrfirma", "skadedyr-barn-og-kjaeledyr", "hund-katt-og-skadedyr"]),
                ("Bedrift, barnehage og skole", ["internkontroll-skadedyr", "skadedyr-i-barnehage-og-skole"])],
     "species": [],
     "tools": [("hvem-betaler", "Hvem betaler? Finn svaret for din bolig"), ("oppslag-til-beboere", "Mal: oppslag til beboere"),
               ("skadedyrlogg", "Logg for skadedyrkontroll i matbedrifter")]},
]

# Artikkel -> tema (første tema der artikkelen står i «start» eller i en gruppe). Brukes for lenke tilbake og brødsmuler.
HOME = {}
for _h in HUBS:
    for _s in _h["start"] + [s for _, g in _h["groups"] for s in g]:
        HOME.setdefault(_s, _h)
# Noen artikler passer best i et annet tema enn det første de står i:
for _s, _t in {"hytta-ved-sjoen": "hytta", "fjellhytta": "hytta", "flaggermus-pa-loftet": "hage-og-tomt",
               "humler-og-bier-i-veggen": "hage-og-tomt", "skadedyr-ved-boligkjop": "ansvar-og-regler"}.items():
    HOME[_s] = next(h for h in HUBS if h["slug"] == _t)

SP_HOME = {}
for _h in HUBS:
    for _s in _h["species"]:
        SP_HOME.setdefault(_s, _h)


def build(head, foot, root, articles, species_names):
    from icons import icon
    import extra
    SPID = {v: k for k, v in extra.SLUG.items()}  # leksikonslug -> art-id, for ikonet
    """Skriver site/tema/<slug>.html og site/tema/index.html. articles: slug -> artikkel; species_names: leksikonslug -> navn."""
    out = root / "tema"; out.mkdir(exist_ok=True)

    def card(a, i=1):
        load = 'decoding="async"' if i == 0 else 'loading="lazy"'  # teksten er det største elementet (LCP), så bildet skal ikke få høy prioritet
        return (f'<a href="../artikler/{a["slug"]}.html"><div class="ph" data-label="{H.escape(a["cat"])}"><img src="../assets/img/{a.get("img") or "hero"}.webp" alt="" {load} '
                f'onerror="this.parentNode.dataset.ph=1;this.remove()"></div><span class="small mute">{H.escape(a["cat"])} · {a["min"]} min</span>'
                f'<b>{H.escape(a["title"])}</b><span class="mute" style="font-size:15px">{H.escape(a.get("lead", "")[:130])}…</span></a>')

    def row(a):
        return f'<li><a href="../artikler/{a["slug"]}.html">{H.escape(a["title"])}</a><span class="small mute"> · {a["min"]} min</span></li>'

    for h in HUBS:
        start = [articles[s] for s in h["start"] if s in articles]
        groups = [(t, [articles[s] for s in g if s in articles]) for t, g in h["groups"]]
        sp = [(s, species_names[s]) for s in h["species"] if s in species_names]
        others = [x for x in HUBS if x is not h]
        sp_li = "".join(f'<li><a href="../leksikon/{s}.html">{icon(SPID.get(s, s), 22)} {H.escape(n)}</a></li>' for s, n in sp)
        sp_html = f'<div class="hubgrp"><h2>Kjenn igjen dyret</h2><ul class="hublist">{sp_li}</ul></div>' if sp else ""
        tool_li = "".join(f'<li><a href="../verktoy/{s}.html">{H.escape(t)}</a></li>' for s, t in h["tools"])
        tool_html = f'<div class="hubgrp"><h2>Verktøy</h2><ul class="hublist">{tool_li}</ul></div>' if h["tools"] else ""
        body = f'''<section class="band" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Tema</span><h1 style="font-size:clamp(36px,5vw,64px)">{H.escape(h["h1"])}</h1>
{"".join(f'<p class="mute" style="font-size:19px;max-width:60ch">{H.escape(p)}</p>' for p in h["intro"])}
</div></section>
<section class="band"><div class="wrap">
<h2>Start her</h2>
<div class="agrid">{"".join(card(a, i) for i, a in enumerate(start))}</div>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap hubcols">
{"".join(f'<div class="hubgrp"><h2>{H.escape(t)}</h2><ul class="hublist">{"".join(row(a) for a in g)}</ul></div>' for t, g in groups if g)}
{sp_html}
{tool_html}
</div></section>
<section class="band" style="padding-top:0"><div class="wrap">
<h2>Andre temaer</h2><ul class="hubchips">{"".join(f'<li><a href="{x["slug"]}.html">{H.escape(x["name"])}</a></li>' for x in others)}</ul>
<p class="small mute" style="margin-top:18px">Se også <a href="../artikler/index.html">alle artikler</a> og <a href="../leksikon/index.html">leksikonet</a>.</p>
</div></section>
'''
        (out / f'{h["slug"]}.html').write_text(head(f'{h["seo_title"]} – Kryp.as', h["desc"], "../") + body + foot("../"), encoding="utf-8")

    idx = f'''<section class="band"><div class="wrap"><span class="kicker">Temaer</span><h1 style="font-size:clamp(36px,5vw,64px)">Finn rådene etter tema</h1>
<p class="mute" style="font-size:19px;max-width:56ch">Artiklene, leksikonet og verktøyene på Kryp.as samlet i {len(HUBS)} temaer.</p>
<div class="agrid">{"".join(f'<a href="{h["slug"]}.html"><div class="ph" data-label="{H.escape(h["name"])}"><img src="../assets/img/{h["img"]}.webp" alt="" loading="lazy" onerror="this.parentNode.dataset.ph=1;this.remove()"></div><b>{H.escape(h["name"])}</b><span class="mute" style="font-size:15px">{H.escape(h["desc"])}</span></a>' for h in HUBS)}</div>
</div></section>
'''
    (out / "index.html").write_text(head("Temaer: skadedyr i hus, hytte og hage – Kryp.as", "Alle rådene på Kryp.as samlet etter tema: mus og rotter, hytta, småkryp inne, treskadedyr, hage og tomt, og ansvar og regler.", "../") + idx + foot("../"), encoding="utf-8")
    return len(HUBS)


def hub_link(slug, base="../"):
    """Lenke fra en artikkel til temaet den hører til."""
    h = HOME.get(slug)
    if not h:
        return ""
    return f'<p class="hubback">Del av temaet <a href="{base}tema/{h["slug"]}.html">{H.escape(h["name"])}</a> · <a href="{base}tema/index.html">alle temaer</a></p>'


def species_hub_link(slug, base="../"):
    h = SP_HOME.get(slug)
    if not h:
        return ""
    return (f'<div class="card sf"><h3>Les mer om temaet</h3><p><a href="{base}tema/{h["slug"]}.html">{H.escape(h["name"])} →</a></p>'
            f'<p class="small mute" style="margin:0">Artikler, verktøy og andre arter samlet på ett sted.</p></div>')
