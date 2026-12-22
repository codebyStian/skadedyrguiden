"""Ytelse for alle sider i site/. Kjøres etter page.py og seo.py: python scripts/perf.py

Endrer ikke utseendet, bare hvordan sidene lastes:
 1. Fontene kommer fra kryp.as selv (assets/fonts/, se fonts.py) i stedet for Google Fonts.
    Det sparer to ekstra tilkoblinger og en CSS-fil som blokkerte visningen.
 2. site.css legges direkte i <head>, så siden kan tegnes uten å vente på en egen CSS-fil.
 3. Bildene får mindre varianter (srcset/sizes), så en mobil ikke laster ned 1500 px brede bilder.
    Variantene lages med Pillow i assets/img/r/ og lages på nytt når originalbildet endres.
 4. Speculation rules: Chrome og Edge forhåndslaster neste side når du holder over en lenke,
    så klikket føles øyeblikkelig.
Idempotent: blokken mellom <!--perf--> og <!--/perf--> byttes ut hver gang.
"""
import hashlib, html as H, json, pathlib, re
from html.parser import HTMLParser

REPO = pathlib.Path(__file__).resolve().parent.parent
SITE = REPO / "site"
IMG = SITE / "assets/img"
VAR = IMG / "r"
MANIFEST = VAR / "manifest.json"
WIDTHS = (240, 480, 640, 800, 1200)  # 640 dekker vanlige mobiler (ca. 350 px bredt bilde × 1,75–2 i pikseltetthet)
Q = 74
AQ = 50  # AVIF: samme synlige kvalitet som WebP 74, ca. 40 % mindre filer
# Bilder som brukes som helsides hero på forsiden: får et eget utsnitt for smale mobiler (se index.html og app.js).
HERO = re.compile(r"^(hero|by-.+|region-.+)$")
HERO_ASPECT, HERO_Q = 0.68, 58

FONTS = [  # (familie, stil, vekt, fil, unicode-område, preload)
    ("Schibsted Grotesk", "normal", "400 800", "schibsted-grotesk", "LATIN", False),
    ("Schibsted Grotesk", "normal", "400 800", "schibsted-grotesk-ext", "EXT", False),
    ("Instrument Serif", "normal", "400", "instrument-serif", "LATIN", False),
    ("Instrument Serif", "normal", "400", "instrument-serif-ext", "EXT", False),
    ("Instrument Serif", "italic", "400", "instrument-serif-italic", "LATIN", False),
    ("Instrument Serif", "italic", "400", "instrument-serif-italic-ext", "EXT", False),
]
RANGES = {
    "LATIN": "U+0020-007E,U+00A0-00FF,U+2010-2011,U+2013-2014,U+2018-201A,U+201C-201E,U+2022,U+2026,U+2039-203A,U+20AC,U+2122,U+2212,U+2009,U+202F,U+2192",
    "EXT": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF",
}
GOOGLE_FONTS = re.compile(r'<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"(?: crossorigin)?>'
                          r'|<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">\n?')
SITE_CSS = re.compile(r'<link rel="stylesheet" href="(?:\.\./)*assets/site\.css">')
BLOCK = re.compile(r"<!--perf-->.*?<!--/perf-->\n?", re.S)
SPECULATION = ('<script type="speculationrules">{"prerender":[{"where":{"and":[{"href_matches":"/*"},'
               '{"not":{"href_matches":"/*.mp3"}},{"not":{"href_matches":"/*.json"}},{"not":{"selector_matches":"[download],[rel~=nofollow]"}}]},'
               '"eagerness":"moderate"}]}</script>')

# sizes per sammenheng: nærmeste forelder med en av disse klassene avgjør. Tallene følger rutenettene i CSS-en:
# klasse: (boksens bredde/høyde, [(maks skjermbredde, plassens bredde), ...], plassens bredde på store skjermer i px).
# Bildene fyller boksen med object-fit: cover, så et bredt bilde i en høy boks trenger flere piksler enn boksens bredde.
SIZES = {
    "sx": (4 / 3, [(900, "92vw")], 600),                      # leksikon: artsbilde øverst
    "ahero": (4 / 3, [(860, "92vw")], 620),                   # artikkel, verktøy, podkast: bilde øverst
    "also": (4 / 3, [(640, "46vw")], 230),                    # «Les også»
    "lxi": (4 / 3, [(600, "155px"), (1000, "46vw")], 300),    # leksikonoversikten (kompakt liste på mobil)
    "agrid": (4 / 3, [(660, "92vw"), (1000, "46vw")], 300),   # artikkeloversikten
    "alist": (4 / 3, [(600, "140px"), (1000, "46vw")], 300),  # alle artikler (kompakt liste på mobil)
    "rel": (16 / 10, [(600, "92vw")], 280),                   # leksikon: artikler
    "pic": (4 / 3, [(900, "46vw")], 360),                     # forvekslingsarter side om side
    "sp": (3 / 4, [(600, "45vw"), (980, "45vw")], 300),       # forsiden: leksikonkort
    "lead-art": (16 / 11, [(860, "92vw")], 720),              # forsiden: hovedartikkel
    "feat": (4 / 5, [(860, "92vw")], 560),                    # forsiden: hyttetips (4:3 på mobil)
    "feat-rev": (4 / 3, [(860, "92vw")], 620),                # forsiden: bedrift (.feat.rev har 4:3-boks også på store skjermer)
    "pod": (4 / 3, [(860, "92vw")], 600),                     # forsiden: podkast
    "kjenn": (1, [], 56),                                     # artikkel: «Kjenn igjen dyret» (små kvadrater)
    "authorbox": (1, [(520, "64px")], 96),                    # artikkel: forfatterbildet nederst
}
DEFAULT_SIZES = "(max-width: 860px) 92vw, 50vw"
HERO_CONTEXTS = ("sx", "ahero")  # bildet her er det største elementet på skjermen (LCP)


def sizes_for(ctx, e):
    if ctx not in SIZES: return DEFAULT_SIZES
    box, small, big = SIZES[ctx]
    k = max(1.0, (e["w"] / e["h"]) / box)                     # hvor mye bredere enn boksen bildet blir når det fyller høyden
    km = max(1.0, (e["w"] / e["h"]) / (4 / 3)) if ctx == "feat" else k
    scale = lambda s, f: f"{round(float(s[:-2]) * f)}vw" if s.endswith("vw") else f"{round(float(s[:-2]) * f)}px"
    return ", ".join([f"(max-width: {bp}px) {scale(s, km)}" for bp, s in small] + [f"{round(big * k)}px"])


def minify_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


def purge_css(css, corpus):
    """Fjerner regler i site.css som ikke kan treffe noe på siden: hver del av selektoren har en klasse eller id
    som ikke står noe sted i sidens HTML eller skript. Alt annet beholdes (forsiktig, så dynamiske klasser overlever)."""
    words = set(re.findall(r"[A-Za-z0-9_-]+", corpus))
    def dead(sel):  # [attributt] og :not(...) teller ikke – de kan treffe selv om navnet ikke finnes
        bare = lambda part: re.sub(r":not\([^)]*\)|\[[^\]]*\]", "", part)
        return all(any(n not in words for n in re.findall(r"[.#]([A-Za-z0-9_-]+)", bare(part))) for part in sel.split(","))
    def walk(s):
        out, i = [], 0
        while i < len(s):
            j = s.find("{", i)
            if j < 0: out.append(s[i:]); break
            head, depth, k = s[i:j], 1, j + 1
            while depth and k < len(s):
                depth += {"{": 1, "}": -1}.get(s[k], 0); k += 1
            inner = s[j + 1:k - 1]
            if head.startswith(("@media", "@supports")):
                kept = walk(inner)
                if kept: out.append(f"{head}{{{kept}}}")
            elif head.startswith("@") or not dead(head):
                out.append(s[i:k])
            i = k
        return "".join(out)
    return walk(css)


# Skriftlasting («asynkrone skrifter»):
# - Første besøk: @font-face for webskriftene ligger i <style media="print"> og slås på rett etter første
#   opptegning. Siden tegnes straks med reserveskriftene, og webskriftene lastes ned i bakgrunnen. De bruker
#   font-display:optional, så en skrift som ikke er klar med en gang byttes aldri inn midt i visningen. Med swap
#   hoppet overskriften på maskiner uten Georgia/Arial (PageSpeed desktop: CLS 0,44).
#   Preload + optional holdt igjen første opptegning til skriftene var lastet (WebPageTest, 4G: 1,3 s), og
#   uten preload regnet PageSpeed skriftene som blokkerende (simulert FCP 0,8 → 1,4 s).
# - Senere sider: samme vei. (Tidligere satte vi et flagg «wf» i localStorage og brukte swap fra hurtigbufferen;
#   det er fjernet av personvernhensyn, se font_switch.)
# Reserveskriftene er målt til samme størrelse og linjehøyde som webskriftene (Georgia/Arial og tilsvarende),
# og hero-bredder står i em, ikke ch, så første side ser nesten lik ut med reserveskriftene.
# Reserveskriftene er målt mot Instrument Serif/Schibsted Grotesk (Georgia ≈ Gelasio, Arial ≈ Liberation Sans),
# så linjebrudd og høyder blir nesten like også når reserveskriften vises.
FALLBACKS = [
    ("Instrument Serif Fallback", "normal", 'local("Georgia"),local("Gelasio Regular"),local("Gelasio"),local("Times New Roman"),local("Noto Serif")', "77.1%", "128.3%", "40.2%"),
    ("Instrument Serif Fallback", "italic", 'local("Georgia Italic"),local("Georgia-Italic"),local("Gelasio Italic"),local("Times New Roman Italic"),local("Noto Serif Italic")', "79.2%", "124.9%", "39.1%"),
    ("Schibsted Grotesk Fallback", "normal", 'local("Arial"),local("Liberation Sans"),local("Helvetica"),local("Roboto")', "104%", "93.9%", "24.8%"),
]


def font_css(base):
    web = "".join(f'@font-face{{font-family:"{fam}";font-style:{st};font-weight:{w};font-display:optional;'
                  f'src:url({base}assets/fonts/{f}.woff2) format("woff2");unicode-range:{RANGES[r]}}}' for fam, st, w, f, r, _ in FONTS)
    fb = "".join(f'@font-face{{font-family:"{fam}";font-style:{st};src:{src};size-adjust:{sa};ascent-override:{a};'
                 f'descent-override:{d};line-gap-override:0%}}' for fam, st, src, sa, a, d in FALLBACKS)
    return web, fb


# Slår på webskriftene etter første opptegning.
# Ingen flagg i localStorage lenger: ekomloven § 3-15 krever samtykke for lagring i brukerens nettleser som ikke er
# strengt nødvendig, og et ytelsesflagg er ikke det. Senere sider bruker derfor samme vei som første besøk; skriftene
# ligger da i hurtigbufferen og rekker som regel å bli brukt med font-display:optional.
# Des. 2026: skriftene slås på etter load + to bilderuter (sikkert etter første opptegning), og rett før legger
# skriptet inn <link rel="preload"> for de latinske skriftene siden faktisk bruker. PageSpeed regner forhåndslastede
# skrifter som ikke-kritiske, så «Network dependency tree» (HTML → skrift-kjeden) forsvinner. Lokalt målt (Lighthouse
# 13.8, 3 kjøringer): mobil uendret/litt bedre, desktop simulert LCP +0,04 s. Preload-lenker inn allerede ved
# DOMContentLoaded ga +0,17 s simulert LCP på mobil. Statisk preload i <head> holdt igjen første opptegning (se over),
# også med fetchpriority=low (+0,1 s FCP).
FONT_PRELOAD = [  # (fil, CSS-velger som betyr at skriften brukes på siden; følger site.css)
    ("schibsted-grotesk", "body"),
    ("instrument-serif", "h1,h2,.book b,.locclock,.aav"),
    ("instrument-serif-italic", "h1 em,h2 em"),
]


def font_switch(base):
    fonts = ",".join(f'["{f}","{sel}"]' for f, sel in FONT_PRELOAD)
    return ('<script>(function(){var d=document,s=d.getElementById("wf"),on=function(){'
            f'[{fonts}].forEach(function(f){{if(!d.querySelector(f[1]))return;var l=d.createElement("link");'
            f'l.rel="preload";l.as="font";l.type="font/woff2";l.crossOrigin="anonymous";l.href="{base}assets/fonts/"+f[0]+".woff2";d.head.appendChild(l)}});'
            's.media="all"};'
            'try{localStorage.removeItem("wf")}catch(e){}'
            'var go=function(){requestAnimationFrame(function(){requestAnimationFrame(function(){setTimeout(on,0)})})};'
            'd.readyState=="complete"?go():addEventListener("load",go)})()</script>')


def with_fallbacks(s):
    """Legger den målte reserveskriften rett etter webskriften i alle font-stakker (idempotent)."""
    for fam in ("Instrument Serif", "Schibsted Grotesk"):
        s = re.sub(rf'"{fam}",(?!"{fam} Fallback")', f'"{fam}","{fam} Fallback",', s)
    return s


# Trusted Types (des. 2026): CSP i <meta> med require-trusted-types-for 'script'. Nettleseren nekter da å sette
# skript-URL-er og HTML fra tekst uten å gå via en «policy». Standardpolicyen under slipper bare gjennom skript fra
# kryp.as selv og fra *.clarity.ms (statistikken, se seo.py); andre skript-URL-er avvises. Clarity laster bare skript
# fra clarity.ms (sjekket i kildekoden, microsoft/clarity, core/dynamic.ts). HTML slippes gjennom uendret: all
# innerHTML i skriptene våre bygges av egne data med esc(), så policyen gjør ingen forskjell der. Fjerner PageSpeed-
# merknaden «Mitigate DOM-based XSS with Trusted Types». Må ligge før alle andre skript i <head>.
TRUSTED_TYPES = ('<meta http-equiv="Content-Security-Policy" content="require-trusted-types-for \'script\'">'
                 '<script>if(window.trustedTypes&&trustedTypes.createPolicy)trustedTypes.createPolicy("default",{'
                 'createHTML:function(s){return s},'
                 'createScriptURL:function(u){var x=new URL(u,location.href);'
                 'if(x.origin===location.origin||/(^|\\.)clarity\\.ms$/.test(x.hostname))return u;'
                 'throw new TypeError("Trusted Types: skript fra "+x.hostname+" er ikke tillatt")}})</script>')


def head_block(base, css):
    pre = "".join(f'<link rel="preload" href="{base}assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>' for *_, f, _, p in FONTS if p)
    icons = f'<link rel="icon" href="{base}favicon.svg" type="image/svg+xml"><link rel="icon" href="{base}favicon.ico" sizes="any"><link rel="apple-touch-icon" href="{base}apple-touch-icon.png">'
    web, fb = font_css(base)
    return (f"<!--perf-->\n{TRUSTED_TYPES}{pre}{icons}\n<style>{fb}{css}</style>\n<style id=\"wf\" media=\"print\">{web}</style>{font_switch(base)}"
            f"<noscript><style>{web}</style></noscript>\n{SPECULATION}\n<!--/perf-->\n")


# ---------- dyrenavn → leksikon ----------
# Dyrenavn som står alene i fet skrift eller som tabelloverskrift (sammenligningstabeller, forvekslingsbokser)
# lenkes til dyrets side i leksikonet. Ikke på dyrets egen side, og ikke inne i en lenke fra før.
# Gruppenavn som «Veps» og «Maur» lenkes ikke, siden de ikke peker på én bestemt side.
SPECIES = {"brunrotte": "brunrotte", "husmus": "husmus", "kjempetreveps": "kjempetreveps", "melmøll": "melmoll",
           "melsmalmott": "melmoll", "melsmalmott (melmøll)": "melmoll", "rød skogsmaur": "rod-skogsmaur",
           "skjeggkre": "skjeggkre", "skogflått": "skogflatt", "skogmus": "skogmus", "sølvkre": "solvkre",
           "stikkeveps": "stikkeveps", "stokkmaur": "stokkmaur", "svaletege": "svaletege",
           "svart jordmaur": "svart-jordmaur", "tysk kakerlakk": "tysk-kakerlakk", "veggedyr": "veggedyr"}
SPECIES_TAG = re.compile(r"<(b|strong|th)(\s[^>]*)?>([^<>]{3,40})</\1>")


def link_species(h, base, rel):
    own = rel[len("leksikon/"):-len(".html")] if rel.startswith("leksikon/") else None
    out, last = [], 0
    for m in SPECIES_TAG.finditer(h):
        slug = SPECIES.get(m.group(3).strip().lower())
        if not slug or slug == own: continue
        before = h[:m.start()]
        if before.rfind("<a ") > before.rfind("</a>") or before.rfind("<a>") > before.rfind("</a>"): continue  # allerede i en lenke
        tag, attrs, name = m.group(1), m.group(2) or "", m.group(3)
        out.append(h[last:m.start()] + f'<{tag}{attrs}><a href="{base}leksikon/{slug}.html">{name}</a></{tag}>'); last = m.end()
    return "".join(out) + h[last:]


# ---------- rene adresser ----------
# Kanonisk adresse er mappen (https://kryp.as/, /artikler/, /leksikon/), ikke …/index.html. Interne lenker skal peke dit
# samme som canonical, ellers ser Google to adresser til samme side. Kildene beholder index.html (fungerer lokalt fra fil),
# og lenkene skrives om her. Idempotent.
INDEX_HREF = re.compile(r'href="((?:\.\./)*)((?:[a-z0-9-]+/)*)index\.html(#[^"]*)?"')


def clean_links(h):
    return INDEX_HREF.sub(lambda m: f'href="{(m.group(1) + m.group(2)) or "./"}{m.group(3) or ""}"', h)


# ---------- bilder ----------
def load_manifest():
    try: return json.loads(MANIFEST.read_text())
    except Exception: return {}


def lqip(im):
    """Bittelite, uskarpt forhåndsbilde (32 px bredt, under 1 KB) som vises før hovedbildet er lastet."""
    import base64, io
    im = im.convert("RGB"); w = 32; h = max(1, round(im.height * w / im.width))
    b = io.BytesIO(); im.resize((w, h)).save(b, "WEBP", quality=40)
    return base64.b64encode(b.getvalue()).decode()


def build_variants():
    """Lager manglende/utdaterte varianter. Uten Pillow brukes bare varianter som allerede er laget for samme originalbilde."""
    try:
        from PIL import Image, features
        avif = features.check("avif")
    except ImportError:
        Image, avif = None, False
    man, out = load_manifest(), {}
    VAR.mkdir(parents=True, exist_ok=True)
    for src in sorted(IMG.glob("*.webp")):
        name, data = src.stem, src.read_bytes()
        sha = hashlib.sha1(data).hexdigest()[:12]
        old = man.get(name)
        files = lambda e: [VAR / f"{name}-{w}.webp" for w in e["v"]] + ([VAR / f"{name}-m.webp"] if e.get("m") else [])
        want = lambda e: [w for w in WIDTHS if w < e["w"] * 0.9]  # nye bredder i WIDTHS gir nye varianter
        avifs = lambda e: [VAR / f"{name}-{w}.avif" for w in e["v"] + [e["w"]]] + ([VAR / f"{name}-m.avif"] if e.get("m") else [])
        if old and old["sha"] == sha and old["v"] == want(old) and (old.get("a") or not avif) and all(f.exists() for f in files(old) + (avifs(old) if old.get("a") else [])):
            if "q" not in old and Image is not None: old["q"] = lqip(Image.open(src))
            out[name] = old; continue
        if Image is None:
            continue
        im = Image.open(src); im.load()
        if im.mode not in ("RGB", "RGBA"): im = im.convert("RGB")
        W, Ht = im.size
        e = {"sha": sha, "w": W, "h": Ht, "v": []}
        rgb = im.convert("RGB")
        for w in WIDTHS:
            if w < W * 0.9:
                r = im.resize((w, round(Ht * w / W)), Image.LANCZOS)
                r.save(VAR / f"{name}-{w}.webp", "WEBP", quality=Q, method=6)
                if avif: r.convert("RGB").save(VAR / f"{name}-{w}.avif", "AVIF", quality=AQ, speed=4)
                e["v"].append(w)
        if avif: rgb.save(VAR / f"{name}-{W}.avif", "AVIF", quality=AQ, speed=4)  # full bredde
        if HERO.match(name):
            cw = min(W, round(Ht * HERO_ASPECT)); x = (W - cw) // 2
            c = im.crop((x, 0, x + cw, Ht))
            c.save(VAR / f"{name}-m.webp", "WEBP", quality=HERO_Q, method=6)
            if avif: c.convert("RGB").save(VAR / f"{name}-m.avif", "AVIF", quality=AQ - 18, speed=4)  # mobilhero ligger under mørk toning: lavere kvalitet synes ikke, og LCP blir raskere
            e["m"] = [cw, Ht]
        e["a"] = avif
        e["q"] = lqip(im)
        out[name] = e
    # Størrelsesbildene i leksikonet (assets/img/storrelse/, gjennomsiktige og opptil 1600 px): bare WebP-varianter med alfakanal.
    # De vises i full bredde bare når noen zoomer; da bytter skriptet i lexicon.stage_block til originalen.
    for src in sorted((IMG / "storrelse").glob("*.webp")) if (IMG / "storrelse").exists() else []:
        name, data = "storrelse-" + src.stem, src.read_bytes()
        sha = hashlib.sha1(data).hexdigest()[:12]
        old = man.get(name)
        if old and old["sha"] == sha and all((VAR / f"{name}-{w}.webp").exists() for w in old["v"]):
            out[name] = old; continue
        if Image is None: continue
        im = Image.open(src); im.load(); W, Ht = im.size
        e = {"sha": sha, "w": W, "h": Ht, "v": [], "a": False, "dir": "storrelse"}
        for w in (240, 480, 800):
            if w < W * 0.9:
                im.resize((w, round(Ht * w / W)), Image.LANCZOS).save(VAR / f"{name}-{w}.webp", "WEBP", quality=Q, method=6)
                e["v"].append(w)
        out[name] = e
    for f in [*VAR.glob("*.webp"), *VAR.glob("*.avif")]:  # rydd bort varianter av bilder som ikke finnes lenger
        n, _, w = f.stem.rpartition("-")
        full = f.suffix == ".avif" and n in out and w.isdigit() and int(w) == out[n]["w"]
        if n not in out or (w != "m" and not full and int(w) not in out[n]["v"]) or (w == "m" and not out[n].get("m")):
            f.unlink()
    MANIFEST.write_text(json.dumps(out, indent=0, sort_keys=True))
    return out


def srcset(name, e, base):
    orig = f"{base}assets/img/storrelse/{name[len('storrelse-'):]}.webp" if e.get("dir") == "storrelse" else f"{base}assets/img/{name}.webp"
    parts = [f"{base}assets/img/r/{name}-{w}.webp {w}w" for w in e["v"]] + [f"{orig} {e['w']}w"]
    return ", ".join(parts)


def srcset_avif(name, e, base):
    return ", ".join(f"{base}assets/img/r/{name}-{w}.avif {w}w" for w in e["v"] + [e["w"]])


# <picture> og <source> som perf.py selv har lagt til, merkes med data-p og fjernes før hver kjøring (idempotent).
PERF_PIC = re.compile(r'<picture data-p>(<source data-p [^>]*>)(<img [^>]*>)</picture>')
PERF_SRC = re.compile(r'<source data-p [^>]*>')
PERF_ATTR = re.compile(r' srcset="[^"]*assets/img/r/[^"]*"| style="background:url\(data:image/webp;base64,[^"]*"')  # sizes beholdes: håndskrevne verdier (f.eks. hero 100vw) skal stå


def unwrap(h):
    h = PERF_PIC.sub(lambda m: m.group(2), h)
    h = PERF_SRC.sub("", h)
    # srcset/sizes som perf.py har laget (peker til assets/img/r/) lages på nytt, så nye bredder kommer med
    return re.sub(r'<img [^>]*(?:srcset="[^"]*assets/img/r/|style="background:url\(data:)[^>]*>', lambda m: PERF_ATTR.sub("", m.group(0)), h)


class ImgScanner(HTMLParser):
    """Finner <img> med forelderklassene, så vi vet hvor bildet står i oppsettet."""
    VOID = {"img", "br", "input", "meta", "link", "source", "hr", "wbr", "area", "col", "embed", "param", "track"}

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.lines = [0]  # HTMLParser teller linjer bare på \n
        for ln in text.split("\n"): self.lines.append(self.lines[-1] + len(ln) + 1)
        self.stack, self.imgs, self.raw = [], [], text

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            line, col = self.getpos(); start = self.lines[line - 1] + col
            raw = self.get_starttag_text() or ""
            if not self.raw.startswith(raw, start) or not raw: return
            self.imgs.append((start, start + len(raw), a, [c for _, cls in self.stack for c in cls], any(t == "picture" for t, _ in self.stack)))
        elif tag not in self.VOID:
            self.stack.append((tag, (a.get("class") or "").split()))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag: del self.stack[i:]; break


def responsive_images(h, base, man):
    h = unwrap(h)
    sc = ImgScanner(h)
    try: sc.feed(h); sc.close()
    except Exception: return h
    for start, end, a, classes, in_picture in reversed(sc.imgs):
        src = a.get("src") or ""
        m = re.fullmatch(re.escape(base) + r"assets/img/(storrelse/)?([\w-]+)\.webp", src)
        if not m or "srcset" in a or "${" in src: continue
        name = ("storrelse-" if m.group(1) else "") + m.group(2); e = man.get(name)
        if not e: continue
        tag = h[start:end]
        ctx = next((c for c in reversed(classes) if c in SIZES), None)
        if ctx == "feat" and "rev" in classes: ctx = "feat-rev"
        fixed = re.search(r"(?:^|;)\s*width:\s*(\d+)px", a.get("style") or "")  # fast bredde i style: bruk den
        sizes = a.get("sizes") or (f"{fixed.group(1)}px" if fixed else sizes_for(ctx, e))
        if e.get("dir") == "storrelse" and "sizes" not in a:
            sizes = "auto, (max-width: 900px) 92vw, 800px"  # bredden avhenger av zoom: nettleseren bruker den faktiske bredden (lazy)
        add = []
        if e["v"]: add += [f'srcset="{srcset(name, e, base)}"'] + ([] if "sizes" in a else [f'sizes="{sizes}"'])
        if "width" not in a: add += [f'width="{e["w"]}"', f'height="{e["h"]}"']
        if a.get("loading") == "lazy" and "decoding" not in a: add.append('decoding="async"')
        hero_ctx = next((c for c in HERO_CONTEXTS if c in classes), None)
        if hero_ctx and "fetchpriority" not in a and a.get("loading") != "lazy":
            add.append('fetchpriority="high"')
        if (a.get("fetchpriority") == 'high' or 'fetchpriority="high"' in add) and e.get("q") and "style" not in a:
            # hovedbildet: uskarp forhåndsvisning som bakgrunn, så feltet ikke står tomt mens bildet lastes
            add.append(f'style="background:url(data:image/webp;base64,{e["q"]}) center/cover"')
        new = tag[:-1].rstrip("/").rstrip() + (" " + " ".join(add) if add else "") + ">"
        if e.get("a"):
            if "parentNode" in new:  # bildet ligger nå i <picture>: plassholderen skal fortsatt settes på boksen rundt
                new = new.replace("this.parentNode.", "this.closest('picture').parentNode.")
            src_avif = f'<source data-p type="image/avif" srcset="{srcset_avif(name, e, base)}" sizes="{sizes}">'
            new = (src_avif + new) if in_picture else f"<picture data-p>{src_avif}{new}</picture>"
        h = h[:start] + new + h[end:]
    return hero_avif(h, base, man)


def hero_avif(h, base, man):
    """Forsidens hero er en håndskrevet <picture> med mobilutsnitt: legg AVIF-kilder foran WebP-kildene."""
    def src(m):
        tag = m.group(0)
        mm = re.search(r'srcset="' + re.escape(base) + r'assets/img/r/([\w-]+)-m\.webp"', tag)
        if not mm or not man.get(mm.group(1), {}).get("a"): return tag
        media = re.search(r'media="([^"]*)"', tag)
        return (f'<source data-p type="image/avif"{f' media="{media.group(1)}"' if media else ""} '
                f'srcset="{base}assets/img/r/{mm.group(1)}-m.avif">' + tag)
    return re.sub(r'<source (?!data-p)[^>]*>', src, h)


LCP_PIC = re.compile(r'<picture\b[^>]*>((?:<source [^>]*>)+)<img [^>]*fetchpriority="high"[^>]*></picture>')


def lcp_preload(h):
    """Forhåndslaster hovedbildet (LCP) fra <head>, så nettleseren finner det før den har lest den innebygde CSS-en.
    Bare AVIF-kildene (type="image/avif"): nettlesere uten AVIF hopper over lenken og bruker <img> som før.
    media på lenkene følger <source> i samme rekkefølge, så nettleseren henter nøyaktig den filen <picture> velger."""
    m = LCP_PIC.search(h)
    if not m: return h
    links, before = [], []
    for tag in re.findall(r"<source [^>]*>", m.group(1)):
        a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        media = a.get("media")
        if a.get("type") == "image/avif" and a.get("srcset"):
            if media: q = media if not before else None
            elif len(before) == 1: q = f"not all and {before[0]}"
            elif not before: q = ""
            else: q = None
            if q is not None:
                one = "," not in a["srcset"] and " " not in a["srcset"].strip()
                links.append('<link rel="preload" as="image" type="image/avif" fetchpriority="high" '
                             + (f'href="{a["srcset"]}"' if one else f'imagesrcset="{a["srcset"]}" imagesizes="{a.get("sizes", "100vw")}"')
                             + (f' media="{q}"' if q else "") + ">")
        if media and media not in before: before.append(media)
    if not links: return h
    return h.replace("\n<!--/perf-->", "\n" + "".join(links) + "\n<!--/perf-->", 1)


def image_widths_js(man):
    """Liten oversikt over hvilke bredder som finnes, så forsidens skript kan bruke srcset på bilder det lager selv."""
    return json.dumps({n: e["v"] + [e["w"]] for n, e in sorted(man.items()) if e["v"]}, separators=(",", ":"))  # alle har også AVIF i samme bredder


def minify_js():
    """Lager assets/<navn>.min.js av hvert skript (rjsmin). Uten rjsmin brukes de vanlige filene."""
    try:
        import rjsmin
    except ImportError:
        return set()
    done = set()
    for f in sorted((SITE / "assets").glob("*.js")):
        if f.name.endswith(".min.js"): continue
        (f.with_name(f.stem + ".min.js")).write_text(rjsmin.jsmin(f.read_text(encoding="utf-8"), keep_bang_comments=False), encoding="utf-8")
        done.add(f.stem)
    return done


def js_version(name, mini):
    f = SITE / "assets" / f"{name}{'.min' if mini else ''}.js"
    import hashlib
    return hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else "0"

# ---------- lenker til butikken ----------
# Hver lenke til skadedyrbutikken.no får utm_content som sier hvor på siden den står (meny, bunn, produktkort med
# produktnavn, knapp eller tekst), så butikkens statistikk viser hvilke plasseringer som gir salg, og rel="sponsored".
SHOP_A = re.compile(r'<a\b[^>]*href="https://(?:www\.)?skadedyrbutikken\.no[^"]*"[^>]*>')


def shop_links(h):
    hdr = re.search(r"<header\b.*?</header>", h, re.S)
    ftr = re.search(r"<footer\b.*?</footer>", h, re.S)
    def one(m):
        tag = m.group(0)
        href = re.search(r'href="([^"]*)"', tag).group(1)
        cls = (re.search(r'class="([^"]*)"', tag) or [None, ""])[1].split()
        if hdr and hdr.start() <= m.start() < hdr.end(): where = "meny"
        elif ftr and ftr.start() <= m.start() < ftr.end(): where = "bunn"
        elif "rc" in cls: where = "produktkort-" + href.split("?")[0].rstrip("/").rsplit("/", 1)[-1][:60]
        elif "btn" in cls: where = "knapp"
        else: where = "tekst"
        if "utm_content=" not in href:
            sep = "&amp;" if "&amp;" in href else ("&" if "?" in href else "?")
            tag = tag.replace(f'href="{href}"', f'href="{href}{sep}utm_content={where}"', 1)
        # Alle lenker til butikken merkes som reklame (rel="sponsored"), også i meny, bunn og på knapper:
        # kryp.as og butikken eies av samme selskap, og Google skal ikke tolke lenkene som forsøk på å påvirke rangeringen.
        rel = re.search(r'rel="([^"]*)"', tag)
        vals = rel.group(1).split() if rel else []
        for v in ("sponsored", "noopener"):
            if v not in vals: vals.append(v)
        tag = tag.replace(rel.group(0), f'rel="{" ".join(vals)}"', 1) if rel else tag[:-1] + f' rel="{" ".join(vals)}">'
        return tag
    return SHOP_A.sub(one, h)



def main():
    css = minify_css((SITE / "assets/site.css").read_text(encoding="utf-8"))
    man = build_variants()
    hj = SITE / "assets/home.js"  # forsidens skript bygger egne kort: fortell det hvilke bredder som finnes
    if hj.exists():
        t = hj.read_text(encoding="utf-8")
        t2 = re.sub(r"^window\.IMGW=\{.*?\};", lambda m: "window.IMGW=" + image_widths_js(man) + ";", t, count=1, flags=re.M)
        if t2 != t: hj.write_text(t2, encoding="utf-8")
    minified = minify_js()
    n = 0
    for p in sorted(SITE.rglob("*.html")):
        rel = p.relative_to(SITE).as_posix()
        if p.name.startswith("google") or rel.endswith(".email.html"):
            continue
        h = p.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in h or "</head>" not in h:
            continue
        base = "/" if rel == "404.html" else "../" * rel.count("/")  # 404-siden vises på alle adresser, så den bruker absolutte stier
        h = shop_links(h)
        # Ved ny kjøring: legg CSS-lenken tilbake der blokken stod, så rekkefølgen i <head> (og dermed CSS-kaskaden) beholdes.
        h = BLOCK.sub(lambda _: f'<link rel="stylesheet" href="{base}assets/site.css">\n', h, count=1)
        h = GOOGLE_FONTS.sub("", h)
        # Sidene bruker de minifiserte skriptene (app.min.js osv.) når de finnes; kildene beholdes urørt.
        # ?v=<innholdshash>: nettleseren henter skriptet på nytt straks det er endret (GitHub Pages sier ellers «bruk i 10 min»).
        h = re.sub(r'(assets/(\w+))(\.min)?\.js(\?v=\w+)?"', lambda m: f'{m.group(1)}{".min" if m.group(2) in minified else ""}.js?v={js_version(m.group(2), m.group(2) in minified)}"', h)
        scripts = "".join((p.parent / s).read_text(encoding="utf-8") for s in re.findall(r'<script src="([^"?]+\.js)(?:\?[^"]*)?"', h)
                          if not s.startswith("http") and (p.parent / s).exists())
        block = head_block(base, purge_css(css, h + scripts))
        if SITE_CSS.search(h):
            h = SITE_CSS.sub(lambda _: block.rstrip("\n"), h, count=1)
        else:
            h = h.replace("</head>", block + "</head>", 1)
        h = responsive_images(h, base, man)
        h = lcp_preload(h)
        h = with_fallbacks(h)
        h = link_species(h, base, rel)
        h = clean_links(h)
        p.write_text(h, encoding="utf-8"); n += 1
    print(f"perf: {n} sider, {len(man)} bilder med varianter")


if __name__ == "__main__":
    main()
