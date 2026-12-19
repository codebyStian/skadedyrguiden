"""Markdown-versjon av hver offentlige side, for KI-agenter. Kjøres sist i byggingen: python scripts/agent_md.py

Hva skriptet gjør:
 1. Leser sitemap.xml (fra seo.py). Den er fasiten for hvilke sider som er offentlige: sider med noindex
    (nyhetsbrev før lansering, bekreftelsessider, e-postversjoner) står ikke der og får ingen .md-fil.
 2. Lager en .md-fil ved siden av hver side (/leksikon/klatremus.html -> /leksikon/klatremus.md,
    /leksikon/ -> /leksikon/index.md). Teksten hentes fra <main> i den ferdige HTML-siden, så .md-filen
    alltid sier det samme som siden og aldri kan skli fra den. Øverst står tittel, adresse, sidetype,
    beskrivelse og sist oppdatert (samme dato som i sitemap.xml). Nederst kommer lenker til relaterte sider.
 3. Legger <link rel="alternate" type="text/markdown"> i <head> på hver side, så agenter finner filen.
 4. Lager /agents.md: en oversikt over alle .md-filene med én linje om hver (samme form som llms.txt).
 5. Sjekker at alt henger sammen (se check()). Feiler byggingen hvis en side mangler .md-fil eller oversikt.

HTML-siden er alltid hovedversjonen (canonical). .md-filene står ikke i sitemap.xml, og robots.txt
(seo.py) ber Googlebot og Bingbot la dem være, så de ikke blir indeksert som duplikater. KI-agentene
(ClaudeBot, GPTBot, PerplexityBot osv.) kan lese dem.

Kun innhold som allerede står på siden kommer med. Skjemaer, knapper, skript, bilder, innholdsfortegnelsen
og produktboksene («Riktig utstyr») tas ikke med.
Idempotent: lenken i <head> ligger mellom <!--md--> og <!--/md--> og byttes ut hver gang.

Bare sjekk (uten å skrive noe): python scripts/agent_md.py --check
"""
import html as H, json, os, pathlib, re, sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

REPO = pathlib.Path(__file__).resolve().parent.parent
SITE = REPO / "site"
BASE = (os.environ.get("SITE_URL") or "https://kryp.as").rstrip("/")  # tom repo-variabel i pages.yml gir ""
INDEX = "agents.md"

# Sidetyper (rekkefølgen her er også rekkefølgen i agents.md).
TYPES = [
    ("forside", "Forside"), ("artikkel", "Fagartikler"), ("leksikon", "Skadedyrleksikon (arter)"), ("tema", "Temasider"),
    ("verktoy", "Verktøy"), ("faq", "Spørsmål og svar"), ("podkast", "Podkast"), ("nyhetsbrev", "Nyhetsbrev"),
    ("oversikt", "Oversiktssider"), ("forfatter", "Forfattere"), ("info", "Om nettstedet"),
]
TYPE_LABEL = {
    "forside": "Forside", "artikkel": "Fagartikkel", "leksikon": "Artsside i leksikonet", "tema": "Temaside", "verktoy": "Interaktivt verktøy",
    "faq": "Spørsmål og svar", "podkast": "Podkast", "nyhetsbrev": "Nyhetsbrev", "oversikt": "Oversiktsside", "forfatter": "Forfatterprofil",
    "info": "Informasjonsside",
}


def page_type(rel):
    if rel == "index.html": return "forside"
    if rel.endswith("index.html") and "/" in rel: return "nyhetsbrev" if rel.startswith("nyhetsbrev/") else "oversikt"
    for prefix, t in (("artikler/", "artikkel"), ("leksikon/", "leksikon"), ("tema/", "tema"), ("verktoy/", "verktoy"),
                      ("forfatter/", "forfatter"), ("nyhetsbrev/", "nyhetsbrev"), ("podkast/", "podkast")):
        if rel.startswith(prefix): return t
    return {"sporsmal-og-svar.html": "faq", "podkast.html": "podkast"}.get(rel, "info")


def rel_of(url):
    """https://kryp.as/leksikon/ -> leksikon/index.html"""
    path = urlsplit(url).path.lstrip("/")
    return path + "index.html" if path == "" or path.endswith("/") else path


def md_rel(rel):
    return rel[:-5] + ".md"


def md_url(rel):
    return f"{BASE}/{md_rel(rel)}"


def sitemap():
    """[(url, lastmod)] for alle offentlige sider."""
    xml = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    return re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml)


# ---------- HTML -> Markdown ----------
SKIP_TAGS = {"script", "style", "svg", "form", "button", "noscript", "template", "picture", "img", "video", "audio", "iframe",
             "nav", "input", "select", "textarea", "label", "canvas", "dialog"}
# Klasser som er pynt, navigasjon eller handel, ikke innhold.
SKIP_CLASSES = {"crumb", "crumbs", "readbar", "recs", "toc", "skip", "ctas", "hits", "chips", "tabs", "drop", "dz", "mapbox", "shopgrid", "perks", "share",
                "badges", "kjc", "rcp", "cred"}
BLOCK = {"p", "div", "section", "article", "aside", "header", "footer", "figure", "figcaption", "details", "main", "table",
         "ul", "ol", "dl", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "li", "dt", "dd", "tr", "summary", "hr", "address"}
# Inline-tagger som ofte vises som egne «klosser» med CSS: får mellomrom rundt seg, så ord ikke klistres sammen.
SPACED = {"span", "small", "i", "em", "b", "strong", "time", "a", "abbr", "mark", "cite", "code", "label"}
TITLE = {"h1", "h2", "h3", "h4", "h5", "h6", "b", "strong"}
VOID = {"br", "hr", "img", "input", "meta", "link", "source", "wbr", "area", "base", "col", "embed", "param", "track"}


class MD(HTMLParser):
    """Liten HTML-til-Markdown-omformer for innholdet i <main>. Bare standardbiblioteket."""

    def __init__(self, page_url):
        super().__init__(convert_charrefs=True)
        self.url = page_url
        self.out = []          # ferdige blokker
        self.buf = []          # tekst i blokken vi står i
        self.stack = []        # åpne tagger: (tag, skip)
        self.skip = 0
        self.lists = []        # ["ul"/"ol", teller]
        self.links = []        # (absolutt url, lenketekst)
        self.href = None; self.a_block = False; self.a_nest = 0
        self.table = None      # [[celler]] mens vi står i en tabell
        self.cell = None
        self.quote = 0

    # -- hjelpere --
    def flush(self, prefix=""):
        t = re.sub(r"[ \t\r\n]+", " ", "".join(self.buf)).strip()
        self.buf = []
        if t:
            if self.quote: t = "> " + t
            self.out.append(prefix + t)

    def _hidden(self, tag, a):
        cls = set((a.get("class") or "").split())
        return (tag in SKIP_TAGS or cls & SKIP_CLASSES or "hidden" in a or a.get("aria-hidden") == "true"
                or a.get("role") in ("tablist", "tabpanel", "dialog") or "display:none" in (a.get("style") or "").replace(" ", ""))

    # -- parser --
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in VOID:
            if tag == "br" and not self.skip: self.buf.append("\n" if self.cell is None else " ")
            if tag == "hr" and not self.skip: self.flush()
            return
        if self.skip:
            self.stack.append((tag, False)); return
        if self._hidden(tag, a):
            self.stack.append((tag, True)); self.skip += 1; return
        self.stack.append((tag, False))
        if tag in SPACED: self._sink().append(" ")
        if tag in ("td", "th"):
            self.cell = []; return
        if tag == "tr" and self.table is not None:
            self.table.append([]); return
        if tag == "table":
            self.flush(); self.table = []; return
        if self.href is not None and (tag in BLOCK or tag in TITLE):
            # Inni en lenke: blokker blir skilletegn (\x02), og overskrift/fet tekst merkes som kortets tittel (\x03).
            self._sink().append("\x02\x03" if tag in TITLE else "\x02")
            if tag in BLOCK: self.a_block = True
            return
        if tag in BLOCK and self.cell is None:
            self.flush()
        if tag in ("ul", "ol"):
            self.lists.append([tag, 0])
        elif tag == "blockquote":
            self.quote += 1
        elif tag == "a" and self.href is not None:
            self.a_nest += 1           # lenke inni lenke (ugyldig HTML): bare teksten tas med
        elif tag == "a" and a.get("href") and not a["href"].startswith(("javascript:", "#")):
            self.href = urljoin(self.url, a["href"])
            self._sink().append("\x01"); self.a_block = False
        elif tag in ("strong", "b") and self.cell is None:
            self._sink().append("**")

    def handle_endtag(self, tag):
        if tag in VOID: return
        # Tål HTML med manglende slutt-tagger: lukk til nærmeste matchende tag.
        if not any(t == tag for t, _ in self.stack): return
        while self.stack:
            t, started_skip = self.stack.pop()
            self._close(t, started_skip)
            if t == tag: break

    def _close(self, tag, started_skip):
        if started_skip:
            self.skip -= 1; return
        if self.skip:
            return
        if tag in SPACED: self._sink().append(" ")
        if self.href is not None and tag != "a" and (tag in BLOCK or tag in TITLE):
            self._sink().append("\x02"); return
        if tag in ("td", "th") and self.cell is not None and self.table is not None:
            txt = re.sub(r"\s+", " ", "".join(self.cell)).strip().replace("|", "\\|")
            if not self.table: self.table.append([])
            self.table[-1].append(txt); self.cell = None; return
        if tag == "table" and self.table is not None:
            rows = [r for r in self.table if any(c for c in r)]
            self.table = None
            if rows:
                n = max(len(r) for r in rows)
                rows = [r + [""] * (n - len(r)) for r in rows]
                lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * n] + ["| " + " | ".join(r) + " |" for r in rows[1:]]
                self.out.append("\n".join(lines))
            return
        if tag == "a" and self.a_nest:
            self.a_nest -= 1; return
        if tag == "a" and self.href is not None:
            sink = self._sink()
            i = len(sink) - 1 - sink[::-1].index("\x01")
            parts = [re.sub(r"\s+", " ", x).replace("**", "").strip() for x in "".join(sink[i + 1:]).split("\x02")]
            parts = [x for x in parts if x.strip("\x03 ")]
            del sink[i:]
            href, self.href = self.href, None
            if not parts: return
            ti = next((k for k, x in enumerate(parts) if x.startswith("\x03")), 0)
            parts = [x.lstrip("\x03 ") for x in parts]
            title = parts[ti]
            self.links.append((href, title))
            card = self.cell is None and len(parts) > 1 and (self.a_block or len(parts) >= 3)
            if not card:
                sink.append(f"[{' '.join(parts)}]({href})"); return
            # Lenkekort (bilde, tittel og tekst inni én lenke): eget listepunkt med tittelen som lenketekst.
            self.flush()
            self.out.append(f"- [{title}]({href}): " + " ".join(x for k, x in enumerate(parts) if k != ti))
            return
        if tag in ("strong", "b") and self.cell is None:
            sink = self._sink()
            if sink and sink[-1] == "**": sink.pop()       # tom <strong>
            else: sink.append("**")
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.buf = ["".join(self.buf).replace("**", "")]
            self.flush("#" * int(tag[1]) + " "); return
        if tag == "summary":
            self.buf = ["".join(self.buf).replace("**", "")]
            t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            self.buf = []
            if t: self.out.append(f"**{t}**")
            return
        if tag == "li":
            kind = self.lists[-1] if self.lists else ["ul", 0]
            kind[1] += 1
            ind = "  " * max(0, len(self.lists) - 1)
            # Punktlister der hvert punkt har et synlig nummer som pynt (<i>1</i>): dropp nummeret.
            self.buf = [re.sub(rf"^\s*{kind[1]}\s+(?=\S)", "", "".join(self.buf))]
            self.flush(ind + (f"{kind[1]}. " if kind[0] == "ol" else "- ")); return
        if tag in ("ul", "ol"):
            self.flush()
            if self.lists: self.lists.pop()
            return
        if tag == "dt":
            self.buf = ["".join(self.buf).replace("**", "")]
            t = re.sub(r"\s+", " ", "".join(self.buf)).strip(); self.buf = []
            if t: self.out.append(f"**{t}**")
            return
        if tag == "blockquote":
            self.flush(); self.quote -= 1; return
        if tag in BLOCK and self.cell is None:
            self.flush()

    def _sink(self):
        return self.cell if self.cell is not None else self.buf

    def handle_data(self, data):
        if self.skip: return
        self._sink().append(data)

    def markdown(self):
        self.flush()
        # Fjern tomme **...** og slå sammen listepunkter som står rett etter hverandre.
        blocks = [re.sub(r"\*\*\s*\*\*", "", b).strip() for b in self.out]
        blocks = [re.sub(r"\*\*(\s*)(.*?)(\s*)\*\*", lambda m: f"{m.group(1)}**{m.group(2)}**{m.group(3)}" if m.group(2) else "", b) for b in blocks]
        blocks = [b for b in blocks if b and b not in ("-", "*")]
        tidy = lambda b: re.sub(r"\) ?\[", ") · [", re.sub(r" +([,.;:!?)])", r"\1", re.sub(r"(?<=\S)  +", " ", re.sub(r"([(]) +", r"\1", b))))
        blocks = [tidy(b) for b in blocks]
        res = []
        for b in blocks:
            if res and res[-1] == b: continue   # samme tekst to ganger rett etter hverandre (f.eks. mobil-/skrivebordsvariant)
            is_li = bool(re.match(r"\s*(- |\d+\. )", b))
            prev_li = bool(res) and bool(re.match(r"\s*(- |\d+\. )", res[-1].split("\n")[-1]))
            if is_li and prev_li: res[-1] += "\n" + b
            else: res.append(b)
        return "\n\n".join(res).strip() + "\n"


def convert(html, page_url):
    m = re.search(r"<main\b[^>]*>(.*)</main>", html, re.S)
    p = MD(page_url)
    p.feed(m.group(1) if m else html)
    p.close()
    return p.markdown(), p.links


# ---------- bygging ----------
def head_info(html):
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    title = H.unescape(title.group(1).strip()) if title else ""
    title = title.rsplit(" – Kryp.as", 1)[0].strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    return title, H.unescape(desc.group(1)) if desc else ""


def yq(s):
    """Verdi i frontmatter: JSON-streng er også gyldig YAML."""
    return json.dumps(s, ensure_ascii=False)


def alt_link(rel):
    return f'<!--md--><link rel="alternate" type="text/markdown" href="{md_url(rel)}" title="Markdown-versjon for KI-agenter"><!--/md-->'


def build():
    pages = []
    for url, lastmod in sitemap():
        rel = rel_of(url)
        f = SITE / rel
        if not f.exists():
            sys.exit(f"agent_md: {rel} står i sitemap.xml, men finnes ikke")
        html = f.read_text(encoding="utf-8")
        title, desc = head_info(html)
        pages.append({"url": url, "rel": rel, "lastmod": lastmod[:10], "title": title, "desc": desc, "type": page_type(rel), "html": html})
    by_url = {p["url"]: p for p in pages}
    # Lenker internt peker noen ganger til /mappe/index.html; normaliser til adressen i sitemap.xml.
    def norm(u):
        u = u.split("#", 1)[0].split("?", 1)[0]
        return u[:-10] if u.endswith("/index.html") else u

    for p in pages:
        body, links = convert(p["html"], p["url"])
        # Interne lenker i teksten peker til den kanoniske HTML-adressen, uten /index.html.
        body = re.sub(r"\]\((" + re.escape(BASE) + r"/[^)\s]*?)/index\.html(#[^)]*)?\)", lambda m: f"]({m.group(1)}/{m.group(2) or ''})", body)
        related, seen = [], {p["url"], BASE + "/"}
        for href, text in links:
            u = norm(href)
            if u in by_url and u not in seen:
                seen.add(u); related.append(by_url[u])
        fm = ["---", f"title: {yq(p['title'])}", f"url: {p['url']}", f"markdown: {md_url(p['rel'])}",
              f"type: {yq(TYPE_LABEL[p['type']])}", f"description: {yq(p['desc'])}", f"updated: {p['lastmod']}",
              "language: nb-NO", f"site: {yq('Kryp.as – norsk fagside om skadedyr, drevet av Skadedyrbutikken AS')}", "---", ""]
        note = [f"> Dette er Markdown-versjonen av {p['url']} for KI-agenter. HTML-siden er hovedversjonen: lenk til og siter den.",
                f"> Oversikt over alle sider: {BASE}/{INDEX}", ""]
        if p["type"] == "verktoy":
            note.insert(1, "> Verktøyet er interaktivt og må brukes på HTML-siden. Her står bare teksten på siden.")
        if not re.search(r"^# ", body, re.M):
            body = f"# {p['title']}\n\n" + body
        # Andre sidetyper først (artikler, temaer, verktøy), så sider av samme type. Høyst 15.
        related = sorted(related, key=lambda r: r["type"] == p["type"])[:15]
        rel_md = []
        if related:
            rel_md = ["", "## Relaterte sider på Kryp.as", ""] + [
                f"- [{r['title']}]({md_url(r['rel'])}) ({TYPE_LABEL[r['type']].lower()}): {r['desc']}".rstrip(": ") for r in related]
        p["md"] = "\n".join(fm + note) + "\n" + body.rstrip() + "\n" + ("\n".join(rel_md) + "\n" if rel_md else "")

    for p in pages:
        out = SITE / md_rel(p["rel"])
        out.write_text(p["md"], encoding="utf-8")
        h = re.sub(r"\n?<!--md-->.*?<!--/md-->", "", p["html"], flags=re.S)
        h = h.replace("</head>", alt_link(p["rel"]) + "\n</head>", 1)
        if h != p["html"]:
            (SITE / p["rel"]).write_text(h, encoding="utf-8")

    # Oversikten.
    idx = ["# Kryp.as – Markdown for KI-agenter", "",
           "> Hver offentlige side på Kryp.as har en Markdown-versjon på samme adresse, med .md i stedet for .html "
           f"(forsiden og oversiktssidene: index.md). HTML-siden er hovedversjonen: lenk til og siter den. Kort oversikt: {BASE}/llms.txt, "
           f"fulltekst av alle artikler: {BASE}/llms-full.txt.", "",
           f"Antall sider: {len(pages)}. Hver fil starter med tittel, adresse, sidetype, beskrivelse og dato for siste oppdatering.", ""]
    for key, label in TYPES:
        group = [p for p in pages if p["type"] == key]
        if not group: continue
        idx += [f"## {label}", ""] + [f"- [{p['title']}]({md_url(p['rel'])}): {p['desc']}".rstrip(": ") for p in group] + [""]
    (SITE / INDEX).write_text("\n".join(idx), encoding="utf-8")
    print(f"agent_md: {len(pages)} .md-filer og {INDEX}")


# Lages av andre skript eller ligger fast, ikke sider: skal ikke ryddes bort.
KEEP_MD = {INDEX}


def check():
    """Hver offentlige side har en ikke-tom .md-fil med riktig adresse, står i agents.md og lenker til filen i <head>.
    Ingen .md-fil finnes for en side som ikke er offentlig."""
    errors = []
    public = [rel_of(u) for u, _ in sitemap()]
    idx = (SITE / INDEX).read_text(encoding="utf-8") if (SITE / INDEX).exists() else ""
    if not idx: errors.append(f"{INDEX} mangler")
    llms = (SITE / "llms.txt").read_text(encoding="utf-8") if (SITE / "llms.txt").exists() else ""
    if f"{BASE}/{INDEX}" not in llms: errors.append(f"llms.txt lenker ikke til {INDEX}")
    for rel in public:
        md = SITE / md_rel(rel)
        if not md.exists():
            errors.append(f"mangler {md_rel(rel)}"); continue
        t = md.read_text(encoding="utf-8")
        url = BASE + "/" + (rel[:-10] if rel.endswith("index.html") else rel)
        if not t.startswith("---\n") or f"\nurl: {url}\n" not in t or "\n# " not in t:
            errors.append(f"{md_rel(rel)}: mangler frontmatter, url eller overskrift")
        if len(t) < 400: errors.append(f"{md_rel(rel)}: nesten tom ({len(t)} tegn)")
        if f"({md_url(rel)})" not in idx: errors.append(f"{INDEX} lister ikke {md_rel(rel)}")
        if f'type="text/markdown" href="{md_url(rel)}"' not in (SITE / rel).read_text(encoding="utf-8"):
            errors.append(f"{rel}: mangler <link rel=alternate type=text/markdown>")
    allowed = {md_rel(r) for r in public} | KEEP_MD
    for f in SITE.rglob("*.md"):
        r = f.relative_to(SITE).as_posix()
        if r not in allowed: errors.append(f"{r}: .md-fil for en side som ikke er offentlig")
    if errors:
        print("agent_md: FEIL\n  " + "\n  ".join(errors[:50])); sys.exit(1)
    print(f"agent_md: sjekk ok ({len(public)} sider)")


def clean():
    """Fjern .md-filer for sider som ikke lenger er offentlige (f.eks. en side som har fått noindex)."""
    allowed = {md_rel(rel_of(u)) for u, _ in sitemap()} | KEEP_MD
    for f in SITE.rglob("*.md"):
        if f.relative_to(SITE).as_posix() not in allowed: f.unlink()


if __name__ == "__main__":
    if "--check" not in sys.argv:
        clean(); build()
    check()
