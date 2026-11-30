"""Produktbildene i produkttipsene: hentes fra skadedyrbutikken.no, skaleres ned og lagres som WebP på kryp.as.

Kjøres i bygget (pages.yml) før page.py. Bildene lagres i site/assets/img/p/ (hurtigbufret mellom byggene i Actions),
og hvert tips i site/data/recs.json får feltene img, w og h. page.py og app.js bruker da det lokale bildet med faste mål.
Fordeler: ingen kall mot en annen tjener når siden vises (personvern og hastighet), WebP i riktig størrelse,
og bredde/høyde i HTML-en, så ingenting hopper mens siden lastes.
Feiler et bilde, brukes originaladressen som før. Uten nettverk eller Pillow gjør skriptet ingenting.
"""
import hashlib, io, json, pathlib, sys, urllib.parse, urllib.request

SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
RECS = SITE / "data/recs.json"
OUT = SITE / "assets/img/p"
MAX = 400  # kortene er ca. 210–280 px brede; 400 px dekker skjermer med høy pikseltetthet
FYLL = 0.82  # produktets lengste side fyller 82 % av ruten, så alle produkter får omtrent lik visuell størrelse
VERSJON = "norm2"  # endres når bildebehandlingen endres, så cachede bilder behandles på nytt


def normaliser(im):
    """Klipper bort hvit kant rundt produktet og plasserer det sentrert på en kvadratisk hvit rute.

    Bildene fra butikken har ulik form og ulik tom kant (bred eske, høy eske, skrått rør),
    så en ren skalering gir ulik størrelse i kortene. Her måles produktets faktiske omriss først.
    """
    from PIL import Image, ImageChops
    rgb = im.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255)))
    box = diff.convert("L").point(lambda v: 255 if v > 24 else 0).getbbox()  # toleranse mot lett gråtone
    if box:
        rgb = rgb.crop(box)
    skala = (MAX * FYLL) / max(rgb.size)
    rgb = rgb.resize((max(1, round(rgb.width * skala)), max(1, round(rgb.height * skala))), Image.LANCZOS)
    rute = Image.new("RGB", (MAX, MAX), (255, 255, 255))
    rute.paste(rgb, ((MAX - rgb.width) // 2, (MAX - rgb.height) // 2))
    return rute


def main():
    try:
        from PIL import Image
    except ImportError:
        print("shop_images: Pillow mangler, hopper over"); return
    if not RECS.exists():
        return
    recs = json.loads(RECS.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    ok = fail = 0
    used = set()
    for items in recs.values():
        for r in items:
            url = r.get("image")
            if not url or not url.startswith("https://skadedyrbutikken.no/"):
                continue
            name = hashlib.sha1((VERSJON + "|" + url).encode()).hexdigest()[:16] + ".webp"
            f = OUT / name
            used.add(name)
            if not f.exists():
                try:
                    safe = urllib.parse.quote(url, safe=":/?=&%")  # filnavn med mellomrom og æøå
                    req = urllib.request.Request(safe, headers={"User-Agent": "kryp.as-build (+https://kryp.as/)"})
                    data = urllib.request.urlopen(req, timeout=20).read()
                    im = Image.open(io.BytesIO(data)); im.load()
                    if im.mode in ("P", "LA") or (im.mode == "RGBA"):
                        bg = Image.new("RGB", im.size, (255, 255, 255)); im = im.convert("RGBA"); bg.paste(im, mask=im.split()[-1]); im = bg
                    else:
                        im = im.convert("RGB")
                    normaliser(im).save(f, "WEBP", quality=80, method=6)
                except Exception as e:
                    fail += 1; print("shop_images: feilet", url, e, file=sys.stderr); continue
            try:
                with Image.open(f) as im:
                    r["img"], r["w"], r["h"] = f"assets/img/p/{name}", im.width, im.height
                ok += 1
            except Exception:
                fail += 1
    for f in OUT.glob("*.webp"):  # rydd bort bilder som ikke brukes lenger
        if f.name not in used: f.unlink()
    RECS.write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"shop_images: {ok} lokale bilder, {fail} feilet")


if __name__ == "__main__":
    main()
