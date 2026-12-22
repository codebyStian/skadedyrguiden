"""Midlertidig: henter fritt lisensierte fotokandidater for arter uten foto, til manuell gjennomgang."""
import pathlib, re, json, io, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
src = (pathlib.Path(__file__).parent / "species_photos.py").read_text().split("\nimport os\nFORCE")[0]
g = {"__file__": __file__}; exec(src, g)
g["TAXON"].update(rodmus="Myodes rutilus")
have = json.loads(g["OUT"].read_text())
out = pathlib.Path("kandidater"); out.mkdir(exist_ok=True)
def run(it):
    sid, tax = it; c = []
    for f, n in ((g["commons_cands"], 8), (g["inat_cands"], 12)):
        try: c += f(tax, n)
        except Exception as e: print(sid, f.__name__, e)
    keep = []
    for x in c:
        try:
            raw = urllib.request.urlopen(urllib.request.Request(x["thumb"], headers=g["UA"]), timeout=60).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB"); im.thumbnail((1400, 1400)); im.save(out / f"{sid}-{len(keep)}.webp", "WEBP", quality=88)
            x["taxon"] = tax; keep.append(x)
        except Exception as e: print(sid, x["file"], e)
    print(sid, len(keep)); return sid, keep
with ThreadPoolExecutor(3) as ex: r = dict(ex.map(run, [(s, t) for s, t in g["TAXON"].items() if s not in have]))
(out / "kandidater.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
