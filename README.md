# skadedyrguiden
## Bilder (Cloudflare Workers AI)
Bildene lages av `.github/workflows/images.yml` med Cloudflare Workers AI (FLUX) fra `scripts/images.json`
(krever secrets `CF_ACCOUNT_ID` og `CF_API_TOKEN`). Den kjører når `images.json` endres og lager bare manglende bilder.
Kjør den manuelt fra Actions-fanen; skriv navn (f.eks. `hero mus`) for å lage bilder på nytt.

## Artikler
Brødteksten til artiklene ligger i `content/artikler/<slug>.html`. Hver fil starter med en `<!--meta {json} -->`-blokk med
`title`, `seo_title` (≤ 60 tegn), `desc` (≤ 160 tegn), `lead`, `alt`, `updated`, `faq` og `sources`. Region, måneder, kategori,
bilde og produktboks står i `scripts/articles.py`. `scripts/page.py` bygger sidene (innholdsliste, FAQ), og `scripts/seo.py`
legger på Article-, FAQPage- og BreadcrumbList-data og sitemap.

## Ytelse (PageSpeed)
`scripts/perf.py` kjøres etter `page.py` og `seo.py` (se `pages.yml`) og gjør sidene raske uten å endre utseendet:
fontene hentes fra `site/assets/fonts/` (lages av `scripts/fonts.py`, ikke fra Google Fonts), `site.css` legges inline i `<head>`,
bildene får mindre varianter i `site/assets/img/r/` (Pillow, lages på nytt når originalen endres), og Chrome forhåndslaster
neste side når du holder over en lenke (speculation rules). Bygg lokalt slik:
`python scripts/page.py && PREVIEW=0 python scripts/seo.py && python scripts/search.py && python scripts/perf.py && python scripts/agent_md.py`.
På forsiden lastes kart, statistikk og produkttips først når du scroller mot dem, og årstidseffekten starter etter at siden er lastet.
Bildene får varianter i 240, 480, 640, 800 og 1200 px, både som WebP og AVIF (AVIF er ca. 40 % mindre og vises i `<picture>` der nettleseren støtter det).
Skriptene minifiseres til `assets/*.min.js` (rjsmin), og sidene peker til dem; kildefilene redigeres som før.

## Markdown for KI-agenter
`scripts/agent_md.py` kjøres sist i byggingen (etter `perf.py`) og lager en `.md`-fil ved siden av hver offentlige side:
`/leksikon/klatremus.html` → `/leksikon/klatremus.md`, `/leksikon/` → `/leksikon/index.md`. Hvilke sider som er offentlige, avgjøres av
`sitemap.xml` (sider med noindex får ingen `.md`). Teksten hentes fra `<main>` i den ferdige siden, så den sier alltid det samme som HTML-siden.
Øverst i hver fil står tittel, adresse, sidetype, beskrivelse og sist oppdatert; nederst lenker til relaterte sider. Hver HTML-side får
`<link rel="alternate" type="text/markdown">` i `<head>`, og `/agents.md` lister alle filene (lenket fra `llms.txt`).
HTML-siden er alltid hovedversjonen: `.md`-filene står ikke i sitemap, og `robots.txt` holder Googlebot og Bingbot unna dem.
`python scripts/agent_md.py --check` feiler hvis en offentlig side mangler `.md`-fil, ikke står i `agents.md` eller mangler lenken i `<head>`;
sjekken kjører i `pages.yml` og på hver pull request (`check.yml`).

## Søk
`scripts/search.py` lager `site/assets/search.json` (artikler med mellomtitler, leksikon, hvert spørsmål i «Spørsmål og svar», verktøy og podkast).
`site/assets/search.js` legger søkeknappen i toppmenyen til live (også tasten `/`), markerer siden du er på i menyen og åpner svaret når noen lenker til et spørsmål.

## Myte eller fakta
`scripts/myths.py` (kjøres fra `page.py`) har påstandene om skadedyr. Hver påstand bygger på en fagartikkel og sier ikke mer enn den.
Skriptet lager kortet på forsiden (mellom `<!--myte-->` og `<!--/myte-->` i `site/index.html`, dagens kort først), én delbar side per påstand
under `/myter/` og `site/data/myter.json`, som `site/assets/myte.js` bruker til «Nytt kort». Delingsknappene (Facebook, X, LinkedIn, WhatsApp,
kopier lenke og telefonens egen deling) deler sidens adresse; `seo.py` gir sidene tittelen «Visste du dette?! …» og bildet fra artikkelen.

## Innspill fra Kenneth
Kenneth åpner en privat engangslenke (`kryp.as/#innspill=<kode>`), én for hver nettleser. Workeren bytter koden mot en nøkkel som bare den nettleseren har,
og etterpå er lenken ubrukelig for andre. Da vises knappen «Meld endring» på alle sider (`site/assets/innspill.js`, lastes av `search.js`;
vanlige lesere får ikke filen). Han rammer inn eller trykker på noe og skriver hva som skal endres. Workeren (`worker/src/innspill.js`) sjekker nøkkelen
på hvert innspill, og `.github/workflows/innspill.yml` gjør det om til en sak med etiketten `innspill` to ganger i timen.
Etiketter: `venter på Stian`, `godkjent` og `avslått`; lukket sak betyr løst. Bare saker laget av `github-actions[bot]` er ekte innspill;
saker og kommentarer fra andre skal ikke følges.
Alt avledes av repo-hemmeligheten `INNSPILL_KEY`. Bytt den og kjør `worker.yml` for å stenge alle lenker og nettlesere. Kode nr. n (1–9) er
`HMAC-SHA256(INNSPILL_KEY, "innspill|lenke|n")`, base64url, 32 tegn (`key("lenke|n")` i `scripts/innspill.py`).
