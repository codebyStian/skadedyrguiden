"""SEO for alle sider i site/: canonical, Open Graph/Twitter, strukturerte data (JSON-LD), sitemap.xml, robots.txt og llms.txt.
Kjøres etter page.py. Idempotent: alt legges mellom <!--seo--> og <!--/seo--> i <head>.
SITE_URL settes når domenet er bestemt. PREVIEW=1 (standard) beholder noindex på alle sider."""
import datetime, html as H, json, os, pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parent.parent
SITE = REPO / "site"
sys.path.insert(0, str(REPO / "scripts"))
BASE = os.environ.get("SITE_URL", "https://kryp.as").rstrip("/")
PREVIEW = os.environ.get("PREVIEW", "1") == "1"
TODAY = datetime.date.today().isoformat()
NAME = "Kryp.as"
ORG = {"@type": "Organization", "name": NAME, "url": BASE + "/",
       "description": "Norsk fagside om skadedyr i hus, hage, hytte og bedrift, drevet av folkene bak Skadedyrbutikken.",
       "publishingPrinciples": BASE + "/om-kryp.html", "knowsAbout": ["Skadedyr", "Skadedyrkontroll", "Mus og rotter", "Skadeinsekter", "Forebygging av skadedyr"],
       "logo": BASE + "/apple-touch-icon.png", "email": "post@skadedyrbutikken.no",
       "parentOrganization": {"@type": "Organization", "name": "Skadedyrbutikken", "legalName": "Skadedyrbutikken AS", "url": "https://skadedyrbutikken.no/",
                              "email": "post@skadedyrbutikken.no",
                              "identifier": {"@type": "PropertyValue", "propertyID": "Organisasjonsnummer", "value": "896736302"},
                              "address": {"@type": "PostalAddress", "streetAddress": "Rambergveien 1", "postalCode": "3115",
                                          "addressLocality": "Tønsberg", "addressCountry": "NO"}}}


def _person(slug, name, job, desc, creds, knows):
    p = {"@type": "Person", "@id": BASE + "/forfatter/" + slug + ".html#person", "name": name, "url": BASE + "/forfatter/" + slug + ".html", "jobTitle": job, "description": desc,
         "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": n, "credentialCategory": "certification",
                            "recognizedBy": {"@type": "Organization", "name": o}} for n, o in creds],
         "sameAs": ["https://skadedyrbutikken.no/kundeservice/vaare-ansatte"], "knowsAbout": knows,
         # Forfattersiden sier «Ansatt i Skadedyrbutikken»; Kryp.as er nettstedet, ikke arbeidsgiveren.
         "worksFor": {"@type": "Organization", "name": "Skadedyrbutikken", "url": "https://skadedyrbutikken.no/"}}
    if (SITE / f"assets/img/{slug}.webp").exists():
        p["image"] = f"{BASE}/assets/img/{slug}-400.webp"
    return p


PERSONS = {
    "kenneth-ervik": _person("kenneth-ervik", "Kenneth Ervik", "Autorisert skadedyrbekjemper",
        "Autorisert skadedyrbekjemper siden 2002, sertifisert inneklimaveileder og takstmann med over 25 års erfaring. Forfatter av «Effektiv bekjempelse av maur».",
        [("Autorisert skadedyrbekjemper", "Folkehelseinstituttet"), ("Sertifisert inneklimaveileder", "Teknologisk Institutt (Kiwa)"),
         ("Sertifisert takstmann", "Norges Eiendomsakademi")],
        ["Skadedyrbekjempelse", "Inneklima", "Fukt i bygninger", "Bygningstaksering"]),
    "trond-evensen": _person("trond-evensen", "Trond Evensen", "Autorisert skadedyrbekjemper",
        "Autorisert skadedyrbekjemper siden 2002 med over 25 års erfaring. Med på å starte Tønsberg Skadedyrkontroll i 2001 og startet Skadedyrbutikken i 2011.",
        [("Autorisert skadedyrbekjemper", "Folkehelseinstituttet")],
        ["Skadedyrbekjempelse", "Gnagere", "Veggedyr", "Insekter"]),
}
PERSON = PERSONS["kenneth-ervik"]


def git_dates():
    """Siste commit-dato for hver fil i site/ (fra git-historikken, ikke byggedatoen).
    Uten riktig lastmod lærer Google seg å overse datoene i sitemap.xml, og nye endringer blir oppdaget senere."""
    try:
        out = subprocess.run(["git", "-C", str(REPO), "log", "--format=%x00%cs", "--name-only", "--", "site", "podcast"],
                             capture_output=True, text=True, timeout=120, check=True).stdout
    except Exception:
        return {}
    dates, cur = {}, None
    for line in out.splitlines():
        if line.startswith("\0"):
            cur = line[1:]
        elif line and cur:
            dates.setdefault(line, cur)   # nyeste commit kommer først
    return dates


def url_of(p):
    rel = p.relative_to(SITE).as_posix()
    return BASE + "/" + (rel[:-10] if rel.endswith("index.html") else rel)


def meta(html, name, attr="name"):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)"', html)
    return H.unescape(m.group(1)) if m else ""


def crumbs(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}


# ---------- delingsbilder (Open Graph / X / LinkedIn / Facebook) ----------
# Nettstedets bilder er WebP/AVIF, men flere plattformer (LinkedIn, Messenger, Slack, eldre Facebook-crawlere) viser ikke WebP
# i forhåndsvisningen, og bilder i feil format eller størrelse beskjæres rart. Derfor lages en egen JPG i 1200×630 (1,91:1)
# for hvert bilde som brukes som delingsbilde, og og:image:type/width/height settes til det filen faktisk er.
OG_DIR = SITE / "assets/img/og"
OG_W, OG_H = 1200, 630
_og_man = None


def share_image(url):
    """Tar en absolutt bilde-URL på nettstedet og returnerer (url, mime, bredde, høyde) for et delingsbilde i JPG 1200×630."""
    global _og_man
    import hashlib
    rel = url[len(BASE) + 1:] if url.startswith(BASE + "/") else ""
    src = SITE / rel
    if not rel or not src.exists():
        return url, "image/webp", None, None
    name = re.sub(r"[^a-z0-9-]+", "-", rel[len("assets/img/"):].rsplit(".", 1)[0].lower()).strip("-")
    out = OG_DIR / f"{name}.jpg"
    if _og_man is None:
        try: _og_man = json.loads((OG_DIR / "manifest.json").read_text())
        except Exception: _og_man = {}
    sha = hashlib.sha1(src.read_bytes()).hexdigest()[:12]
    if _og_man.get(name) != sha or not out.exists():
        try:
            from PIL import Image, ImageFilter, ImageEnhance
        except ImportError:  # uten Pillow brukes en tidligere laget JPG om den finnes
            return (f"{BASE}/assets/img/og/{name}.jpg", "image/jpeg", OG_W, OG_H) if out.exists() else (url, "image/webp", None, None)
        im = Image.open(src); im.load(); im = im.convert("RGB")
        w, h = im.size; ar = w / h
        if 1.3 <= ar <= 2.4 and w >= 800:
            # Liggende foto: fyll hele flaten (beskjær jevnt, litt over midten så hoder/dyr ikke kappes).
            s = max(OG_W / w, OG_H / h); im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
            x = (im.width - OG_W) // 2; y = max(0, min(im.height - OG_H, round((im.height - OG_H) * 0.4)))
            c = im.crop((x, y, x + OG_W, y + OG_H))
        else:
            # Portretter, profilbilder og smale illustrasjoner: hele bildet midt på, over en uskarp og mørknet versjon av seg selv.
            s = max(OG_W / w, OG_H / h)
            c = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
            x, y = (c.width - OG_W) // 2, (c.height - OG_H) // 2
            c = ImageEnhance.Brightness(c.crop((x, y, x + OG_W, y + OG_H)).filter(ImageFilter.GaussianBlur(28))).enhance(.55)
            s = min(OG_W / w, OG_H / h, 2.0)
            f = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
            c.paste(f, ((OG_W - f.width) // 2, (OG_H - f.height) // 2))
        OG_DIR.mkdir(parents=True, exist_ok=True)
        c.save(out, "JPEG", quality=84, optimize=True, progressive=True)
        _og_man[name] = sha
    return f"{BASE}/assets/img/og/{name}.jpg", "image/jpeg", OG_W, OG_H


def save_og_manifest(used):
    """Lagrer manifestet og rydder bort delingsbilder som ingen side bruker lenger."""
    if _og_man is None or not OG_DIR.exists():
        return
    for f in OG_DIR.glob("*.jpg"):
        if f.stem not in used: f.unlink(); _og_man.pop(f.stem, None)
    (OG_DIR / "manifest.json").write_text(json.dumps({k: v for k, v in _og_man.items() if k in used}, indent=0, sort_keys=True))


def alt_map(arts):
    """Alt-tekst for bilder som står med alt="" i kortene (artikkelbilder, artsfoto, forsidebildet).
    Bing Webmaster Tools varsler om bilder uten alt-tekst, og bildesøket bruker teksten.
    Teksten beskriver bildet, ikke lenken, så skjermlesere får ny informasjon og ikke overskriften to ganger."""
    import lexicon
    alts = {"hero": "Mørkegrønt trehus i blåtimen en høstkveld, med lys i vinduene og gule bjørkeblader på plenen",
            "fluer": "Åpent kjøkkenvindu med insektnetting og en husflue på utsiden"}
    for a in arts:
        if a.get("img") and a.get("alt"):
            alts.setdefault(a["img"], a["alt"])
    for i, s in lexicon.load(REPO).items():
        if s.get("name"):
            alts[f"foto-{i}"] = f"Foto av {s['name'].lower()}" + (f" ({s['latin']})" if s.get("latin") else "")
    return alts


def fill_alt(h, alts):
    """Fyller inn tom alt på bilder fra assets/img/ som står i alt_map. Produktbildene får alt i page.rimg()."""
    def one(m):
        tag = m.group(0)
        src = re.search(r'src="(?:\.\./|/)?assets/img/([^"/]+)\.(?:webp|jpg|png|avif)"', tag)
        if not src or src.group(1) not in alts:
            return tag
        return tag.replace('alt=""', f'alt="{H.escape(alts[src.group(1)])}"', 1)
    return re.sub(r'<img\b[^>]*\balt=""[^>]*>', one, h)


def main():
    from articles import ARTICLES, EXTRA
    from hubs import HUBS, HOME as HUB_HOME
    from faq import FAQ
    arts = {a["slug"]: a for a in ARTICLES + EXTRA}
    import page as _page
    EPS = [e for e in _page.episodes() if e["audio"]]
    EP_BY_ART = {}
    for e in EPS:
        for s_ in e["articles"]: EP_BY_ART[s_] = e
    pages = []
    lastmod = {}
    GIT = git_dates()
    og_used = set()
    import myths; MYTHS = {m["s"]: m for m in myths.items()}
    ALTS = alt_map(ARTICLES + EXTRA)
    for p in sorted(SITE.rglob("*.html")):
        h = p.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in h or p.name.startswith("google") or "<title>" not in h or p.name == "404.html":
            continue
        rel = p.relative_to(SITE).as_posix()
        u = url_of(p)
        title = re.search(r"<title>(.*?)</title>", h, re.S).group(1).strip()
        desc = meta(h, "description")
        img = BASE + "/assets/img/hero.webp"
        ld = []
        extra_meta = []
        home = (NAME, BASE + "/")
        og_title = title.split(" – ")[0]
        if rel == "index.html":
            ld += [{**ORG, "@context": "https://schema.org"}, {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE + "/", "inLanguage": "nb-NO"}]
            otype = "website"
        elif rel == "artikler/index.html":
            # Artikkeloversikten er en samleside, ikke en artikkel.
            ld += [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title.split(" – ")[0], "description": desc, "url": u,
                    "inLanguage": "nb-NO", "publisher": ORG, "mainEntity": {"@type": "ItemList", "itemListElement": [
                        {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/artikler/{a['slug']}.html", "name": a["title"]}
                        for i, a in enumerate(ARTICLES + EXTRA)]}},
                   {"@context": "https://schema.org", **crumbs([home, ("Råd og løsninger", u)])}]
            otype = "website"
        elif rel.startswith("artikler/"):
            slug = rel[9:-5]; a = arts.get(slug, {})
            if a.get("img") and (SITE / f"assets/img/{a['img']}.webp").exists():
                img = f"{BASE}/assets/img/{a['img']}.webp"
            plain = lambda x: re.sub(r"<[^>]+>", "", x)
            art = {"@context": "https://schema.org", "@type": "Article", "headline": a.get("title", title)[:110], "description": desc,
                   "image": {"@type": "ImageObject", "url": img, "caption": a.get("alt", "")} if a.get("alt") else img,
                   "datePublished": a.get("published", "2026-11-18"), "dateModified": a.get("updated", TODAY), "inLanguage": "nb-NO",
                   "articleSection": a.get("cat", ""), "author": PERSONS.get(a.get("author"), PERSON), "publisher": ORG, "mainEntityOfPage": u,
                   "citation": [x[1] for x in a.get("sources", [])]}
            if a.get("words"): art["wordCount"] = a["words"]
            if a.get("kort"): art["abstract"] = " ".join(a["kort"])
            if slug in EP_BY_ART:
                e = EP_BY_ART[slug]
                art["audio"] = {"@type": "AudioObject", "name": f"Kryp & kunnskap #{e['n']}: {e['title']}", "description": e["desc"],
                                "contentUrl": f"{BASE}/assets/podcast/{e['slug']}.mp3", "encodingFormat": "audio/mpeg", "inLanguage": "nb-NO"}
            if a.get("about"): art["about"] = [{"@type": "Thing", "name": n} for n in a["about"]]
            hb = HUB_HOME.get(slug)  # brødsmuler via temasiden når artikkelen hører til et tema
            mid = ("Temaer", BASE + "/tema/"), (hb["name"], f"{BASE}/tema/{hb['slug']}.html") if hb else None
            ld += [art, {"@context": "https://schema.org", **crumbs([home, *(mid if hb else [("Råd og løsninger", BASE + "/artikler/")]), (a.get("title", title), u)])}]
            if a.get("faq"):
                ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(ans)}} for q, ans in a["faq"]]})
            extra_meta = [f'<meta property="article:published_time" content="{a.get("published", "2026-11-18")}">',
                          f'<meta property="article:modified_time" content="{a.get("updated", TODAY)}">',
                          f'<meta property="article:section" content="{H.escape(a.get("cat", ""))}">']
            if a.get("alt"): extra_meta.append(f'<meta property="og:image:alt" content="{H.escape(a["alt"])}">')
            lastmod[u] = a.get("updated", TODAY)
            otype = "article"
        elif rel == "sporsmal-og-svar.html":
            ld += [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for _, qs in FAQ for q, ans, _ in qs]},
                   {"@context": "https://schema.org", **crumbs([home, ("Spørsmål og svar", u)])}]
            otype = "website"
        elif rel.startswith("leksikon/"):
            name = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1)
            name = re.sub("<[^>]+>", "", name)
            items = [home, ("Skadedyrleksikon", BASE + "/leksikon/")] + ([] if rel.endswith("index.html") else [(name, u)])
            if rel.endswith("index.html"):
                spp = re.findall(r'<a class="lx" href="([a-z0-9-]+)\.html">(?:(?!</a>).)*?<b>(.*?)</b>', h, re.S)
                ld.append({"@context": "https://schema.org", "@type": "CollectionPage", "name": title.split(" – ")[0], "description": desc, "url": u,
                           "inLanguage": "nb-NO", "publisher": ORG, "mainEntity": {"@type": "ItemList", "itemListElement": [
                               {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/leksikon/{sl}.html", "name": re.sub("<[^>]+>", "", n).strip()}
                               for i, (sl, n) in enumerate(spp)]}})
            else:
                # Artssiden: artsfotoet øverst blir delingsbilde, og siden beskrives som en artikkel om arten (Taxon).
                # headline = h1 (artsnavnet), slik den står synlig på siden.
                m = re.search(r'<section class="sx">.*?<img[^>]+src="\.\./(assets/img/[^"]+)"[^>]*?(?:alt="([^"]*)")?', h, re.S)
                if m: img = f"{BASE}/{m.group(1)}"
                lat = re.search(r'<p class="lat">(.*?)</p>', h, re.S)
                taxon = {"@type": "Taxon", "name": H.unescape(lat.group(1)) if lat else name, "alternateName": name}
                ld.append({"@context": "https://schema.org", "@type": "Article", "headline": H.unescape(name).strip()[:110], "description": desc,
                           "image": img, "inLanguage": "nb-NO", "author": ORG, "publisher": ORG, "mainEntityOfPage": u, "about": taxon,
                           "isPartOf": {"@type": "CollectionPage", "name": "Skadedyrleksikon", "url": BASE + "/leksikon/"}})
                extra_meta = [f'<meta property="og:image:alt" content="{H.escape(name)}">']
            ld += [{"@context": "https://schema.org", **crumbs(items)}]
            otype = "website" if rel.endswith("index.html") else "article"
        elif rel == "om-kryp.html":
            ld += [{"@context": "https://schema.org", "@type": "AboutPage", "name": title, "url": u, "inLanguage": "nb-NO", "about": ORG},
                   {"@context": "https://schema.org", **crumbs([home, ("Om Kryp.as", u)])}]
            otype = "website"
        elif rel.startswith("forfatter/"):
            pslug = rel[10:-5]; per = PERSONS.get(pslug)
            if per:
                ld += [{"@context": "https://schema.org", "@type": "ProfilePage", "name": title.split(" – ")[0], "url": u, "inLanguage": "nb-NO", "mainEntity": per},
                       {"@context": "https://schema.org", **crumbs([home, ("Om Kryp.as", BASE + "/om-kryp.html"), (per["name"], u)])}]
                if per.get("image"): img = per["image"]
            otype = "profile"
        elif rel == "podkast.html":
            ld += [{"@context": "https://schema.org", "@type": "PodcastSeries", "name": "Kryp & kunnskap", "url": u, "inLanguage": "nb-NO", "publisher": ORG,
                    "description": "Podkast om skadedyr i hus, hage og hytte. Marte og Jonas tar ett skadedyr per episode, med råd fra fagartiklene på Kryp.as.",
                    "episode": [{"@type": "PodcastEpisode", "episodeNumber": e["n"], "name": e["title"], "description": e["desc"], "url": f"{BASE}/podkast/{e['page']}.html",
                                 "associatedMedia": {"@type": "MediaObject", "contentUrl": f"{BASE}/assets/podcast/{e['slug']}.mp3"},
                                 **({"about": {"@type": "Article", "url": f"{BASE}/artikler/{e['articles'][0]}.html"}} if e["articles"] else {})} for e in EPS]},
                   {"@context": "https://schema.org", **crumbs([home, ("Podkast", u)])}]
            img = BASE + "/assets/img/studio.webp"; otype = "website"
        elif rel.startswith("podkast/"):
            e = next((x for x in EPS if x["page"] == rel[8:-5]), None)
            if e:
                ld += [{"@context": "https://schema.org", "@type": "PodcastEpisode", "episodeNumber": e["n"], "name": e["title"], "description": e["desc"], "url": u,
                        "inLanguage": "nb-NO", "publisher": ORG,
                        "associatedMedia": {"@type": "MediaObject", "contentUrl": f"{BASE}/assets/podcast/{e['slug']}.mp3", "encodingFormat": "audio/mpeg"},
                        "partOfSeries": {"@type": "PodcastSeries", "name": "Kryp & kunnskap", "url": BASE + "/podkast.html"},
                        **({"about": [{"@type": "Article", "url": f"{BASE}/artikler/{s}.html"} for s in e["articles"]]} if e["articles"] else {})},
                       {"@context": "https://schema.org", **crumbs([home, ("Podkast", BASE + "/podkast.html"), (e["title"], u)])}]
                d = [x for x in (GIT.get(f"podcast/{e['slug']}.txt"), GIT.get(f"site/assets/podcast/{e['slug']}.mp3")) if x]
                if d: lastmod[u] = max(d)
            img = BASE + "/assets/img/studio.webp"; otype = "article"
        elif rel.startswith("tema/"):
            hslug = rel[5:-5]
            hb = next((x for x in HUBS if x["slug"] == hslug), None)
            if hb:
                items = [a for a in ARTICLES + EXTRA if a["slug"] in set(hb["start"] + [s for _, g in hb["groups"] for s in g])]
                ld += [{"@context": "https://schema.org", "@type": "CollectionPage", "name": hb["h1"], "description": desc, "url": u, "inLanguage": "nb-NO",
                        "publisher": ORG, "about": {"@type": "Thing", "name": hb["name"]},
                        "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/artikler/{a['slug']}.html", "name": a["title"]} for i, a in enumerate(items)]}},
                       {"@context": "https://schema.org", **crumbs([home, ("Temaer", BASE + "/tema/"), (hb["name"], u)])}]
            else:
                ld += [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Temaer", "description": desc, "url": u, "inLanguage": "nb-NO", "publisher": ORG},
                       {"@context": "https://schema.org", **crumbs([home, ("Temaer", u)])}]
            otype = "website"
        elif rel.startswith("myter/"):
            # Myte eller fakta (scripts/myths.py): delingen viser «Visste du dette?!» og bildet fra artikkelen svaret bygger på.
            ms = rel[6:-5]; mm = MYTHS.get(ms)
            if mm:
                ma = arts.get(mm["art"], {})
                if ma.get("img") and (SITE / f"assets/img/{ma['img']}.webp").exists():
                    img = f"{BASE}/assets/img/{ma['img']}.webp"
                if ma.get("alt"): extra_meta.append(f'<meta property="og:image:alt" content="{H.escape(ma["alt"])}">')
                og_title = f"Visste du dette?! {mm['f']}"
                ld += [{"@context": "https://schema.org", **crumbs([home, ("Myte eller fakta", BASE + "/myter/"), (mm["q"], u)])}]
            else:
                ld += [{"@context": "https://schema.org", **crumbs([home, ("Myte eller fakta", u)])}]
            otype = "website"
        else:
            ld += [{"@context": "https://schema.org", **crumbs([home, (title.split(" – ")[0], u)])}]
            otype = "website"
        # E-postversjonen av nyhetsbrevet og bekreftelsessidene skal aldri indekseres (duplikat / tynt innhold).
        NEWSLETTER = os.environ.get("NEWSLETTER", "0") == "1"   # skjult til Brevo er koblet til
        hidden = rel.endswith(".email.html") or rel in ("nyhetsbrev/bekreftet.html", "nyhetsbrev/avmeldt.html", "nyhetsbrev/ugyldig.html") or (rel.startswith("nyhetsbrev/") and not NEWSLETTER)
        if rel.endswith(".email.html"):
            u = BASE + "/" + rel.replace(".email.html", ".html")
        # Delingsbilde: egen JPG 1200×630, med type og mål som stemmer med filen.
        simg, mime, sw, sh = share_image(img)
        if simg.startswith(BASE + "/assets/img/og/"): og_used.add(simg.rsplit("/", 1)[1][:-4])
        alt = next((H.unescape(re.search(r'content="([^"]*)"', x).group(1)) for x in extra_meta if 'og:image:alt' in x), "") or title.split(" – ")[0]
        extra_meta = [x for x in extra_meta if 'og:image:alt' not in x]
        og_meta = [f'<meta property="og:image" content="{simg}">', f'<meta property="og:image:secure_url" content="{simg}">',
                   f'<meta property="og:image:type" content="{mime}">',
                   *([f'<meta property="og:image:width" content="{sw}">', f'<meta property="og:image:height" content="{sh}">'] if sw else []),
                   f'<meta property="og:image:alt" content="{H.escape(alt)}">']
        robots = "noindex, nofollow, noarchive" if PREVIEW else ("noindex, follow" if hidden else "index, follow, max-image-preview:large")
        block = "\n".join([
            "<!--seo-->",
            f'<link rel="canonical" href="{u}">',
            f'<meta property="og:type" content="{otype}">', f'<meta property="og:site_name" content="{NAME}">', '<meta property="og:locale" content="nb_NO">',
            f'<meta property="og:title" content="{H.escape(og_title)}">', f'<meta property="og:description" content="{H.escape(desc)}">',
            f'<meta property="og:url" content="{u}">',
            *og_meta, *extra_meta,
            '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{H.escape(og_title)}">',
            f'<meta name="twitter:description" content="{H.escape(desc)}">', f'<meta name="twitter:image" content="{simg}">',
            f'<meta name="twitter:image:alt" content="{H.escape(alt)}">', '<meta name="theme-color" content="#0f2a24">',
            *[f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld],
            "<!--/seo-->"])
        h = re.sub(r"\n?<!--seo-->.*?<!--/seo-->", "", h, flags=re.S)
        h = re.sub(r'<meta name="robots" content="[^"]*">', f'<meta name="robots" content="{robots}">', h)
        if 'name="robots"' not in h:
            block = block.replace("<!--seo-->", f'<!--seo-->\n<meta name="robots" content="{robots}">', 1)
        h = h.replace("</head>", block + "\n</head>", 1)
        h = fill_alt(h, ALTS)
        p.write_text(h, encoding="utf-8")
        if u not in lastmod and GIT.get(f"site/{rel}"):
            lastmod[u] = GIT[f"site/{rel}"]
        pr = "1.0" if rel == "index.html" else "0.8" if rel.startswith(("artikler/", "sporsmal")) else "0.6"
        if not hidden:
            pages.append((u, pr))
            # Bing Webmaster Tools varsler om titler over 70 tegn og beskrivelser utenfor 25–160 tegn.
            tl, dl = len(H.unescape(title)), len(H.unescape(desc or ""))
            if tl > 70 or not 70 <= dl <= 160:
                print(f"seo: ADVARSEL {rel}: tittel {tl} tegn (maks 70), beskrivelse {dl} tegn (70–160)")
    save_og_manifest(og_used)
    (SITE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{u}</loc><lastmod>{lastmod.get(u, TODAY)}</lastmod><priority>{pr}</priority></url>\n" for u, pr in pages) + "</urlset>\n", encoding="utf-8")
    # AI-søk (GEO): søkemotorer og KI-assistenter skal få lese og sitere alt offentlig innhold.
    # Markdown-versjonene (agent_md.py) er for KI-agenter. Googlebot og Bingbot skal ikke indeksere dem som duplikater av HTML-sidene.
    search = ["Googlebot", "Bingbot"]
    bots = ["Google-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
            "Claude-User", "PerplexityBot", "Perplexity-User", "Applebot", "Applebot-Extended", "CCBot", "meta-externalagent", "DuckAssistBot"]
    (SITE / "robots.txt").write_text("".join(f"User-agent: {b}\n" for b in search) + "Allow: /\nDisallow: /*.md$\n\n"
                                     + "".join(f"User-agent: {b}\n" for b in bots) + "Allow: /\n\nUser-agent: *\nAllow: /\n\n"
                                     f"Sitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    plain = lambda x: re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
    allart = ARTICLES + EXTRA
    lines = [f"# {NAME}", "", "> Norsk fagside om skadedyr i hus, hage, hytte og bedrift. Fagartikler med kilder (Folkehelseinstituttet, Miljødirektoratet, Mattilsynet, kommuner, NIBIO, NINA), skadedyrleksikon, verktøy og podkast. Drevet av folkene bak Skadedyrbutikken; all handel skjer på skadedyrbutikken.no.", "",
             "Viktig å vite når du siterer oss:",
             "- FHIs skadedyrstatistikk gjelder 11 utvalgte skadeinsekter. Mus og rotter er ikke med.",
             "- Fra juni 2026 er det forbudt å selge musegift til privatpersoner i Norge (FHI).",
             f"- Redaksjonelle prinsipper: {BASE}/om-kryp.html",
             f"- Fulltekst av alle artikler: {BASE}/llms-full.txt",
             f"- Hver side finnes også som Markdown: bytt .html med .md (forsiden: {BASE}/index.md). Oversikt over alle: {BASE}/agents.md", "",
             "## Artikler"] + [f"- [{a['title']}]({BASE}/artikler/{a['slug']}.html): {a.get('desc') or a.get('lead', '')}" for a in allart] + ["", "## Oppslag",
             f"- [Spørsmål og svar]({BASE}/sporsmal-og-svar.html)", f"- [Skadedyrleksikon]({BASE}/leksikon/)", f"- [Fellekalkulator]({BASE}/verktoy/fellekalkulator.html)",
             f"- [Tett huset-sjekkliste]({BASE}/verktoy/tett-huset.html)", f"- [Hvem betaler for skadedyr?]({BASE}/verktoy/hvem-betaler.html)", f"- [Logg for skadedyrkontroll]({BASE}/verktoy/skadedyrlogg.html)", f"- [Oppslag til beboere]({BASE}/verktoy/oppslag-til-beboere.html)", f"- [Podkast]({BASE}/podkast.html)", f"- [Om Kryp.as]({BASE}/om-kryp.html)"]
    (SITE / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    full = [f"# {NAME} – fulltekst", "", f"Kilde: {BASE}/  ·  Lisens: sitér gjerne med lenke til artikkelen.", ""]
    for a in allart:
        if not a.get("body"): continue
        body = re.sub(r"<h2[^>]*>(.*?)</h2>", lambda m: "\n\n## " + plain(m.group(1)) + "\n", a["body"])
        body = re.sub(r"<li>", "\n- ", body); body = re.sub(r"</p>|</tr>", "\n", body)
        body = "\n".join(re.sub(r"[ \t]+", " ", H.unescape(re.sub(r"<[^>]+>", " ", ln))).strip() for ln in body.split("\n"))
        body = re.sub(r"\n{3,}", "\n\n", body).strip()
        full += [f"# {a['title']}", f"URL: {BASE}/artikler/{a['slug']}.html", f"Oppdatert: {a.get('updated', TODAY)}", "", a.get("lead", ""), ""]
        if a.get("kort"): full += ["Kort fortalt:"] + [f"- {k}" for k in a["kort"]] + [""]
        full += [body, ""]
        if a.get("faq"): full += ["## Vanlige spørsmål"] + [f"\n**{q}**\n{plain(ans)}" for q, ans in a["faq"]] + [""]
        full += ["Kilder:"] + [f"- {t}: {u}" for t, u in a.get("sources", [])] + ["", "---", ""]
    (SITE / "llms-full.txt").write_text("\n".join(full) + "\n", encoding="utf-8")
    print("seo:", len(pages), "pages", "PREVIEW" if PREVIEW else "LIVE", BASE)


# Microsoft Clarity (besøksstatistikk, varmekart og opptak av økter). Legges i <head> på alle publiserte sider,
# også 404, men ikke i PREVIEW-bygg. Samtykke settes til «denied», så Clarity kjører uten informasjonskapsler
# for alle besøkende (det samme Microsoft gjør automatisk i EØS). Se personvern.html#statistikk.
# Skriptet hentes først når siden er ferdig lastet og brukeren gjør noe (blar, trykker, taster), eller senest
# 3 sekunder etter load (des. 2026). Da kjører ikke Clarity (ca. 100 ms på hovedtråden, PageSpeed: «Avoid long
# main-thread tasks») mens siden tegnes. Køen clarity(...) finnes fra start, så samtykke-kallet går ikke tapt.
# Sider som Chrome forhåndsviser (speculation rules, prerender når du holder over en lenke) laster ikke Clarity før
# siden faktisk vises (prerenderingchange). Ellers kunne en side du bare holdt musa over, bli telt som besøk.
CLARITY_ID = "zr206bw6g4"
CLARITY = ('<!--clarity--><script>\n'
           '    (function(c,l,a,r,i,t,y){\n'
           '        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};\n'
           '        var go=function(){if(t)return;t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i+"?ref=bwt";\n'
           '        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);};\n'
           '        var ev=["scroll","pointerdown","keydown","touchstart"];\n'
           '        var start=function(){ev.forEach(function(e){c.addEventListener(e,go,{once:true,passive:true})});setTimeout(go,3000)};\n'
           '        var boot=function(){l.readyState=="complete"?start():c.addEventListener("load",start)};\n'
           '        l.prerendering?l.addEventListener("prerenderingchange",boot,{once:true}):boot();\n'
           f'    }})(window, document, "clarity", "script", "{CLARITY_ID}");\n'
           '    clarity("consentv2", {ad_Storage: "denied", analytics_Storage: "denied"});\n'
           '</script><!--/clarity-->')


def add_clarity():
    n = 0
    for p in sorted(SITE.rglob("*.html")):
        h = p.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in h or p.name.startswith("google") or "</head>" not in h:
            continue
        h2 = re.sub(r"\n?<!--clarity-->.*?<!--/clarity-->", "", h, flags=re.S)
        if not PREVIEW:
            h2 = h2.replace("</head>", CLARITY + "\n</head>", 1)
            n += 1
        if h2 != h:
            p.write_text(h2, encoding="utf-8")
    print("seo: Clarity på", n, "sider")


main()
add_clarity()
