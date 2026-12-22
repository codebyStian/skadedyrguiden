"""Leksikonside per art: mørk hero, nøkkeltall fra FHI, kjennetegn, forveksling, sesongkurve, relaterte artikler og sidekolonne."""
import html as H
from icons import icon

E = H.escape
MN = ["jan", "feb", "mar", "apr", "mai", "jun", "jul", "aug", "sep", "okt", "nov", "des"]
MNL = ["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "desember"]
GROUP = {"gnager": "Gnager", "insekt": "Insekt", "midd": "Midd", "krypdyr": "Krypdyr", "pattedyr": "Pattedyr", "smadyr": "Smådyr", "edderkopp": "Edderkoppdyr"}
FHI = {"skjeggkre": "Skjeggkre", "veggedyr": "Veggedyr", "veps": "Stikkeveps", "stokkmaur": "Stokkmaur", "jordmaur": "Svart jordmaur", "kakerlakk": "Tysk kakerlakk"}

CSS = """<style>
.sx{background:#0f2a24;color:#fff;padding:64px max(5vw,18px) 90px}.lxw{box-sizing:content-box;padding-inline:max(5vw,18px)}.sx .wrap{display:grid;grid-template-columns:1.05fr 1fr;gap:48px;align-items:center}
.sx h1{font-size:clamp(48px,6.4vw,92px);margin:.15em 0 .05em;color:#fff}.sx .lat{font-style:italic;color:#b9c6c1;font-size:20px;margin:0 0 22px}
.sx .crumb{font-size:14px;color:#b9c6c1;margin:0}.sx .crumb a{color:#fff}.badges{display:flex;flex-wrap:wrap;align-items:center;gap:6px 0;margin:0 0 26px;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:rgba(255,255,255,.72)}
.badge{display:inline-flex;align-items:center;gap:7px}.badge.icob{margin-right:12px;border-radius:8px}.badge.icob+.badge::before{display:none}.badge+.badge::before{content:"·";margin:0 10px;color:rgba(255,255,255,.4)}.badge.y{color:#fff;font-weight:700}.badge.ok{color:rgba(255,255,255,.72)}
.sx .ph{aspect-ratio:4/3;border-radius:22px;overflow:hidden}.sx .ph img{width:100%;height:100%;object-fit:cover}.sx .ctas{display:flex;flex-wrap:wrap;gap:10px}
.sx .btn.ghost{background:transparent;color:#fff;border:1.5px solid rgba(255,255,255,.4)}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);border-radius:18px;overflow:hidden;margin:-46px 0 0;position:relative;box-shadow:0 18px 40px -24px rgba(0,0,0,.35)}
.tiles.n3{grid-template-columns:repeat(3,1fr)}.tiles.n2{grid-template-columns:repeat(2,1fr)}.tile{background:#fff;padding:22px 24px}.tile small{display:block;color:var(--mute);font-size:13px;margin-bottom:8px}.tile b{font-family:"Instrument Serif",serif;font-weight:400;font-size:40px;line-height:1}.tile span{display:block;font-size:13px;color:var(--mute);margin-top:8px}
.lxb{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:56px;padding:64px 0 80px}.lxb h2{font-size:clamp(28px,3vw,40px);margin:0 0 18px}.lxb section+section{margin-top:60px}
.feat{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;list-style:none;padding:0;margin:0}.feat li{display:flex;gap:14px;align-items:center;border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:0}
.feat li i{flex:none;width:30px;height:30px;border-radius:50%;background:#f2c230;display:grid;place-items:center;font-style:normal;font-size:13px;font-weight:700;color:#13201c}
.bars{display:grid;grid-template-columns:repeat(12,1fr);gap:6px;align-items:end;height:180px;border-bottom:1px solid var(--line);margin-bottom:34px}.bars div{background:#dfe7e3;border-radius:6px 6px 0 0;position:relative}.bars div.top{background:#f2c230}
.bars div span{position:absolute;bottom:-26px;left:0;right:0;text-align:center;font-size:12px;color:#3f4a46}
.vs{display:grid;grid-template-columns:1fr auto 1fr;border:1px solid var(--line);border-radius:18px;overflow:hidden;margin-bottom:12px}.vs>div{padding:20px 22px}.vs .mid{display:grid;place-items:center;background:var(--soft);font-family:"Instrument Serif",serif;font-size:22px;padding:0 16px}
.cred{font-size:12px;color:var(--mute);margin-top:6px}.cred a{color:inherit}.cred.dk{color:#9fb0aa}.th-f{margin:0 0 14px}.th-f .th{margin-bottom:0!important}
.fxg{display:grid;gap:14px}.fx{border-radius:18px;padding:22px 24px;background:var(--soft)}.fx small{display:block;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin-bottom:10px}
.fx ul,.fx ol{margin:0;padding:0;list-style:none}.fx li{margin:0 0 8px;line-height:1.45}
.fx.id{display:grid;grid-template-columns:240px 1fr;gap:28px;background:#fff;border:1px solid var(--line)}.fx.id .big b{font-family:"Instrument Serif",serif;font-weight:400;font-size:54px;line-height:1;display:block;margin-bottom:12px}.fx.id .big li{font-size:14px;color:var(--mute)}
.fx ul.ok li{padding-left:28px;position:relative}.fx ul.ok li::before{content:"✓";position:absolute;left:0;top:0;width:20px;height:20px;border-radius:50%;background:#f2c230;font-size:12px;font-weight:700;display:grid;place-items:center}
.fx.sign{background:#0f2a24;color:#fff}.fx.sign small{color:#9fb0aa}.fx.sign ol{counter-reset:s;display:grid;grid-template-columns:1fr 1fr;gap:10px 22px}.fx.sign li{counter-increment:s;padding-left:38px;position:relative}
.fx.sign li::before{content:counter(s);position:absolute;left:0;top:-2px;width:26px;height:26px;border-radius:50%;background:#f2c230;color:#13201c;font-weight:700;font-size:13px;display:grid;place-items:center}
.fx.where li{display:inline-block;background:#fff;border:1px solid var(--line);border-radius:999px;padding:8px 14px;margin:0 6px 8px 0;font-size:14.5px}.fx.where li::before{content:"📍 "}
.fx.life ol{border-left:2px solid #f2c230;margin-left:6px}.fx.life li{padding-left:22px;position:relative}.fx.life li::before{content:"";position:absolute;left:-7px;top:6px;width:12px;height:12px;border-radius:50%;background:#f2c230}
.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.fx.harm{background:#fbe9e4}.fx.prev{background:#fdf3d0}.fx.act{background:#e4efe8}.trio li{font-size:15px;padding-left:16px;position:relative}.trio li::before{content:"–";position:absolute;left:0}
.icg{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.ic{border:1px solid var(--line);border-radius:16px;padding:20px 22px}.ic h3{margin:0 0 8px;font-size:17px}.ic ul{margin:0;padding-left:18px}.ic li{margin:4px 0;font-size:15.5px}
.vs b{font-size:19px;display:block}.vs .th{aspect-ratio:4/3;border-radius:12px;overflow:hidden;margin-bottom:14px}.vs .th img{width:100%;height:100%;object-fit:cover}.vs .th[data-ph]{min-height:0}.vs em{color:var(--mute);font-size:14px}.vs p{margin:10px 0 0;font-size:15px}
.aside{position:sticky;top:96px;display:grid;gap:14px;align-self:start}.card{border-radius:18px;padding:24px}.card.dk{background:#0f2a24;color:#fff}.card.dk p{color:#b9c6c1}.card.sf{background:var(--soft)}
.card h3{margin:0 0 6px;font-size:20px}.card p{margin:0 0 16px;font-size:15px}.card .btn{width:100%;justify-content:center;box-sizing:border-box}
.rel{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr));gap:14px}.rel a{text-decoration:none;border-radius:16px;overflow:hidden;border:1px solid var(--line);display:block}.rel a:hover{background:var(--soft)}.rel .ph{aspect-ratio:16/10;border-radius:0}.rel .ph img{width:100%;height:100%;object-fit:cover}.rel b{display:block;padding:14px 16px 16px;font-size:16px;line-height:1.35}
.more{display:flex;flex-wrap:wrap;gap:8px}.more a{border:1px solid var(--line);border-radius:999px;padding:9px 16px;text-decoration:none;font-size:15px}.more a:hover{background:var(--soft)}
@media(max-width:600px){.badge.ok{flex-basis:100%}.badge.ok::before{display:none!important}}
@media(max-width:900px){.sx .wrap,.lxb{grid-template-columns:1fr}.tiles,.tiles.n3{grid-template-columns:repeat(2,1fr)}.tiles.n3 .tile:last-child{grid-column:span 2}.feat,.icg,.trio,.fx.id,.fx.sign ol{grid-template-columns:1fr}.aside{position:static}.vs{grid-template-columns:1fr}.vs .mid{padding:6px}}
.lxb .sub{color:var(--mute);margin:-8px 0 20px;font-size:16px}
.feat.where li{align-items:flex-start;line-height:1.45}.feat.where li i svg{width:15px;height:15px}
.lc{border:1px solid var(--line);border-radius:18px;padding:26px 28px}.lc ol{list-style:none;margin:0;padding:0;border-left:2px solid #f2c230;margin-left:6px}.lc li{padding-left:24px;position:relative;margin:0 0 12px;line-height:1.45}.lc li:last-child{margin-bottom:0}
.lc li::before{content:"";position:absolute;left:-7px;top:6px;width:12px;height:12px;border-radius:50%;background:#f2c230}.lc .lbl{font-size:17px;margin:28px 0 16px}.lc .lbl:first-child{margin-top:0}.lc .bars{margin:0 0 34px}.lc .bars+p{margin:0}
.rk{border:1px solid var(--line);border-radius:18px;overflow:hidden}.rk>div{display:grid;grid-template-columns:210px minmax(0,1fr);gap:28px;padding:24px 28px}.rk>div+div{border-top:1px solid var(--line)}
.rk h3{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:28px;line-height:1.05;margin:0}.rk ul{margin:0;padding:0;list-style:none}.rk li{padding-left:30px;position:relative;margin:0 0 10px;line-height:1.45}.rk li:last-child{margin:0}
.rk li::before{content:"✓";position:absolute;left:0;top:1px;width:20px;height:20px;border-radius:50%;background:#f2c230;color:#13201c;font-size:12px;font-weight:700;display:grid;place-items:center}
.rk .harm li::before{content:"!";background:var(--soft);color:var(--ink)}
.rk .act{background:#0f2a24;color:#fff}.rk .act h3{color:#fff}.rk .act .btn{margin-top:18px}
.rel.one{grid-template-columns:1fr}.rel.one a{display:grid;grid-template-columns:minmax(0,280px) 1fr;align-items:center}.rel.one .ph{height:100%;aspect-ratio:16/10}.rel.one b{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:28px;line-height:1.1;padding:22px 26px}
@media(max-width:900px){.feat.where{grid-template-columns:1fr}.rk>div{grid-template-columns:1fr;gap:12px;padding:22px}.rel.one a{grid-template-columns:1fr}.rel.one b{font-size:24px;padding:16px 18px}}
</style>"""


PHOTOS, INFO = {}, {}
FIELDS = [("storrelse", "Størrelse"), ("utseende", "Utseende"), ("hvor", "Hvor du finner den"), ("tegn", "Spor og tegn"), ("livssyklus", "Livssyklus og sesong"),
          ("skade", "Skade og helse"), ("forebygg", "Forebygging"), ("tiltak", "Slik blir du kvitt den")]


def who(p):
    a = p.get("author") or ""
    return "iNaturalist-bruker" if not a or a.lower().startswith("no rights") else a


def credit(sid, latin=""):
    p = PHOTOS.get(sid)
    if not p: return ""
    lic = f'<a href="{E(p["license_url"])}" rel="license noopener">{E(p["license"])}</a>' if p.get("license_url") else E(p["license"])
    # Oppslag om en hel gruppe (f.eks. humler eller tusenbein) viser én art: si hvilken.
    art = f'{E(p["taxon"])}. ' if p.get("taxon") and latin and p["taxon"] != latin else ""
    return f'<figcaption class="cred">{f"<em>{art}</em>" if art else ""}Foto: {E(who(p))}{" (beskåret)" if p.get("cropped") else ""} · {lic} · <a href="{E(p["page"])}" rel="noopener">{E(p.get("source") or "Wikimedia Commons")}</a></figcaption>'


def thumb(sid, fallback, name):
    if sid in PHOTOS:
        return f'<figure class="th-f"><div class="ph th"><img src="../assets/img/foto-{sid}.webp" alt="{E(name)} ({E(PHOTOS[sid]["taxon"])})" loading="lazy"></div>{credit(sid)}</figure>'
    # Navngitte arter vises aldri med illustrasjonsbilde – mangler ekte foto, vises navnekort.
    return f'<figure class="th-f"><div class="ph th" data-ph="1" data-label="{E(name)}"></div></figure>'
    fb = ""
    return f'<div class="ph th" data-label="{E(name)}"><img src="../assets/img/art-{sid}.webp" alt="{E(name)}" loading="lazy" onerror="{fb}"></div>'


def cap(t):
    return t[:1].upper() + t[1:]


RECS = None
BOOK = None  # settes av page.py: book_card(nøkkel, kampanje, base, cls)


SLIDER_CSS = """<style>.slider{position:relative}.slider .track{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:16px;scrollbar-width:none}.slider .track::-webkit-scrollbar{display:none}.slider .slide{flex:0 0 100%;min-width:0;scroll-snap-align:start}.slider .arr{position:absolute;top:45%;transform:translateY(-50%);z-index:2;font:inherit;width:46px;height:46px;border-radius:999px;background:rgba(255,255,255,.94);border:1px solid #d7ddd9;box-shadow:0 2px 10px rgba(0,0,0,.18);cursor:pointer;font-size:20px;line-height:1;color:#0a3d2e}.slider .prev{left:10px}.slider .next{right:10px}.slider .arr:focus-visible{outline:2px solid #0a3d2e;outline-offset:2px}.slider .sctl{display:flex;justify-content:center;margin-top:10px}.slider .hint{font-size:14px;color:#5a6561}</style>"""



def husmus_block(byid, base="../"):
    """Husmus alene i samme målestokk som brunrotte, så de kan sammenlignes i sliderens."""
    alt = "Husmus tegnet i naturlig størrelse mot en linjal fra 0 til 40 cm. Kroppen er ca. 8 cm og halen ca. 7,5 cm."
    return ('<div class="cmpx">' + f'<figure class="scale"><img src="{base}assets/img/husmus-storrelse.webp" alt="{E(alt)}" loading="lazy" decoding="async">'
            f'<div class="scale-m" style="grid-template-columns:1fr"><div><b>{E(byid["mus"]["name"])}</b><span>Kropp ca. 8 cm · Hale ca. 7,5 cm (FHI: kropp 6–10 cm, hale oftest like lang som kroppen)</span></div></div>'
            f'<figcaption class="small mute">Tegnet i samme målestokk som brunrotte, med linjalen over. <a href="husmus.html">Se husmus-siden</a></figcaption></figure></div>')


STORRELSE_CSS = """<style>.stage{margin:0 0 1.5rem}.stage-ctl{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;margin-bottom:12px;font-size:14px;color:#5a6561}.stage-ctl label{display:flex;align-items:center;gap:10px}.stage-ctl input{width:220px}.stage-ctl output{min-width:3.5em}.stage-view{position:relative;overflow-x:auto;border:1px solid #e3e8e5;border-radius:14px;background:#fff;padding:16px 16px 6px}.stage-canvas{width:calc(420 * var(--k) * var(--z) * 1mm);max-width:none}.stage-row{margin-bottom:18px}.stage-row b{display:block;font-size:14px;font-weight:600;margin-bottom:8px}.stage-row img{display:block;width:calc(var(--w) * var(--k) * var(--z) * 1mm);height:auto}.stage-ruler{position:relative;height:34px;margin-top:4px;border-top:1px solid #111}.stage-tick{position:absolute;top:0;width:1px;height:5px;background:#111}.stage-tick.l{height:12px}.stage-lbl{position:absolute;top:14px;transform:translateX(-50%);font-size:12px;color:#5a6561;white-space:nowrap}.zreset{margin-left:auto;font:inherit;font-size:13px;line-height:1;padding:7px 14px;border:1px solid #cfd8d3;border-radius:999px;background:#fff;color:#1f2d28;cursor:pointer}.zreset:hover{background:#f3f6f4}.zreset:focus-visible{outline:2px solid #2f6f55;outline-offset:2px}</style>"""


STAGE_NAMES = {"brunrotte": "Brunrotte", "husmus": "Husmus", "skogmus": "Skogmus", "jordmaur": "Svart jordmaur", "veps": "Stikkeveps", "kjempetreveps": "Kjempetreveps",
               "stokkmaur": "Stokkmaur", "skogsmaur": "Rød skogsmaur", "skjeggkre": "Skjeggkre", "solvkre": "Sølvkre", "veggedyr": "Veggedyr", "svaletege": "Svaletege"}


STAGE_PAIRS = {"rotte": ["brunrotte", "husmus"], "mus": ["husmus", "skogmus"], "skogmus": ["skogmus", "husmus"],
               "kjempetreveps": ["kjempetreveps", "veps"], "veps": ["veps", "kjempetreveps"],
               "skjeggkre": ["skjeggkre", "solvkre"], "solvkre": ["solvkre", "skjeggkre"],
               "veggedyr": ["veggedyr", "svaletege"], "svaletege": ["svaletege", "veggedyr"],
               # Maurene: alle tre i samme målestokk, så du ser at stokkmauren er størst og svart jordmaur minst.
               "stokkmaur": ["stokkmaur", "skogsmaur", "jordmaur"], "skogsmaur": ["skogsmaur", "stokkmaur", "jordmaur"],
               "jordmaur": ["jordmaur", "stokkmaur", "skogsmaur"]}


def has_stage(ids):
    """Sant når alle dyrene i paret har et skalert bilde i kb/storrelse.json."""
    import json, pathlib
    if not ids: return False
    data = json.loads((pathlib.Path(__file__).resolve().parent.parent / "kb/storrelse.json").read_text(encoding="utf-8"))
    return all(i in data for i in ids)


def stage_block(ids, byid, base="../"):
    """Felles målestokk for dyrene: 1 rad per dyr, samme linjal (0–420 mm) på alle rader. Zoom og posisjon, ingen horisontal scroll."""
    import json, pathlib
    data = json.loads((pathlib.Path(__file__).resolve().parent.parent / "kb/storrelse.json").read_text(encoding="utf-8"))
    rows = []
    wmax = max([data[i]["w_mm"] for i in ids if i in data] or [40])
    L = int(-(-(wmax + 10) // 10) * 10)          # linjalens lengde i mm, rundet opp til hele cm
    step = 50 if L > 60 else 10
    TICKS_ALL = "".join(f'<span class="stage-tick{" l" if m % 50 == 0 else ""}" style="left:calc({m} * var(--k) * var(--z) * 1mm)"></span>' for m in range(0, L + 1, 10))
    LABELS_ALL = "".join(f'<span class="stage-lbl" style="left:calc({m} * var(--k) * var(--z) * 1mm)">{m // 10} cm</span>' for m in range(0, L + 1, step))
    for i in ids:
        d = data.get(i)
        if not d: continue
        ticks = "".join(f'<span class="stage-tick{" l" if m % 50 == 0 else ""}" style="left:calc({m} * var(--k) * var(--z) * 1mm)"></span>' for m in range(0, 421, 10))
        labels = "".join(f'<span class="stage-lbl" style="left:calc({m} * var(--k) * var(--z) * 1mm)">{m // 10} cm</span>' for m in range(0, 421, 50))
        rows.append(f'<div class="stage-row" style="--w:{round(d["w_mm"],1)}"><b>{E(STAGE_NAMES.get(i, i))} · kropp ca. {d["body_mm"]:g} mm</b>'
                    f'<img src="{base}{d["file"]}" alt="{E(STAGE_NAMES.get(i, i))} i målestokk" loading="lazy" decoding="async">'
                    '</div>')
    return (STORRELSE_CSS + '<div class="stage" style="--k:1;--z:1">'
            '<div class="stage-ctl"><label>Zoom <input type="range" min="0.1" max="4" step="0.05" value="1" class="zm" aria-label="Zoom"></label><output class="zv">100 %</output><button type="button" class="zreset">Vis riktig størrelse (100 %)</button></div>'
            f'<div class="stage-view"><div class="stage-canvas" style="width:calc({L} * var(--k) * var(--z) * 1mm)">{"".join(rows)}'
            f'<div class="stage-ruler">{TICKS_ALL}{LABELS_ALL}</div></div></div>'
            '<figcaption class="small mute cap">Alle dyrene er tegnet i samme målestokk.</figcaption>'
            '<script>(function(){var st=document.currentScript.parentElement;var r=st.querySelector(".zm"),o=st.querySelector(".zv"),c=st.querySelector(".cap"),v=st.querySelector(".stage-view"),cv=st.querySelector(".stage-canvas"),b=st.querySelector(".zreset");'
            'var cur=1,touched=false;'
            'var fz=0;function up(){st.querySelectorAll("img[srcset]").forEach(function(i){i.removeAttribute("srcset");i.removeAttribute("sizes")});}'
            'function set(z){z=Math.max(0.1,Math.min(4,Math.round(z*20)/20));cur=z;if(fz&&z>fz*1.15)up();st.style.setProperty("--z",z);r.value=z;o.textContent=Math.round(z*100)+" %";'
            'c.textContent=z===1?"Alle dyrene er tegnet i samme målestokk. Linjalen viser riktige cm på skjermen ved 100 % zoom.":(z>1?"Forstørret":"Forminsket")+": zoom er "+Math.round(z*100)+" %, så cm-tallene på linjalen stemmer ikke lenger. Trykk på knappen for riktig størrelse."};'
            'function fit(){var base=cv.offsetWidth/cur;fz=0;set(Math.min(4,(v.clientWidth-34)/base));fz=cur;}'
            'r.oninput=function(){touched=true;set(parseFloat(r.value));};'
            'b.onclick=function(){touched=true;set(1);};'
            'window.addEventListener("resize",function(){if(!touched)fit();});'
            'fit();})();</script>'
            '</div>')


def slider(slides):
    """Sveip mellom dyrene som kan forveksles. Ett slide per dyr; piler og sveip på mobil."""
    if len(slides) < 2:
        return "".join(slides)
    items = "".join(f'<div class="slide">{x}</div>' for x in slides)
    return (SLIDER_CSS + '<div class="slider" role="region" aria-label="Dyr som kan forveksles med">'
            f'<div class="track" tabindex="0">{items}</div>'
            '<button type="button" class="arr prev" aria-label="Forrige">←</button>'
            '<button type="button" class="arr next" aria-label="Neste">→</button>'
            f'<div class="sctl"><span class="hint">Sveip eller bruk pilene · {len(slides)} dyr</span></div>'
            '<script>(function(){var r=document.currentScript.parentNode,t=r.querySelector(".track");'
            'r.querySelector(".prev").onclick=function(){t.scrollBy({left:-t.clientWidth,behavior:"smooth"})};'
            'r.querySelector(".next").onclick=function(){t.scrollBy({left:t.clientWidth,behavior:"smooth"})};})();</script></div>')


def page(s, *, kb, byid, slugs, img, imgs=None, rel, titles, artimg, stats, shop):
    mon = stats["monthly"].get(FHI.get(s["id"], ""))
    yr = stats["yearly"].get(FHI.get(s["id"], ""))
    tiles = []
    if mon:
        t = max(range(12), key=lambda i: mon[i])
        tiles.append(("Mest aktiv", cap(MNL[t]), f"{mon[t]:.0f} % av årets oppdrag"))
    if yr:
        last = max(yr); prev = str(int(last) - 5)
        tiles.append((f"Oppdrag i {last}", f"{yr[last]:,}".replace(",", " "), "hos skadedyrfirma (FHI)"))
        if yr.get(prev):
            ch = round((yr[last] - yr[prev]) / yr[prev] * 100)
            tiles.append(("Endring på fem år", f"{'+' if ch > 0 else '−' if ch < 0 else ''}{abs(ch)} %", f"fra {yr[prev]} i {prev}"))
    tiles += [("Kjennetegn", str(len(s["features"])), "å se etter"), *([("Forveksles med", str(len(s["confusable"])), "art" if len(s["confusable"]) == 1 else "arter")] if s["confusable"] else []),
              ("Gruppe", GROUP.get(s["group"], cap(s["group"])), "i leksikonet")]
    tiles_h = f'<div class="tiles n{min(4, len(tiles))}">' + "".join(f"<div class='tile'><small>{a}</small><b>{b}</b><span>{c}</span></div>" for a, b, c in tiles[:4]) + "</div>"
    feats = "".join(f"<li><i>{i + 1}</i><span>{E(cap(f))}</span></li>" for i, f in enumerate(s["features"]))
    bars = ""
    if mon:
        mx = max(mon); top = max(range(12), key=lambda i: mon[i])
        bars = ("<h3 class='lbl'>Når den er mest aktiv</h3><div class='bars' role='img' aria-label='Andel oppdrag per måned'>" +
                "".join(f"<div class='{'top' if i == top else ''}' style='height:{max(4, v / mx * 100):.0f}%' title='{MN[i]}: {v} %'><span>{MN[i]}</span></div>" for i, v in enumerate(mon)) +
                f"</div><p class='small mute'>Andel av skadedyrfirmaenes oppdrag per måned, snitt {stats.get('years', 'siste to år')}. Kilde: FHI Statistikk, skadedyrstatistikken.</p>")
    cmp = (trio_block(byid) if s["id"] == "mus" and any(c["id"] in ("mus", "rotte") for c in s["confusable"]) else "") + "".join(compare_block(s["id"], c["id"], byid, slugs) for c in s["confusable"] if c["id"] in byid)
    vs_cards = [f'<div class="vs"><div>{thumb(s["id"], img, s["name"])}<b>{E(s["name"])}</b><em>{E(s["latin"])}</em></div><div class="mid">eller</div>'
                 f'<div><a href="{slugs[c["id"]]}.html" style="display:block">{thumb(c["id"], (imgs or {}).get(c["id"]), byid[c["id"]]["name"])}</a><b><a href="{slugs[c["id"]]}.html">{E(byid[c["id"]]["name"])}</a></b><em>{E(byid[c["id"]]["latin"])}</em><p>{E(cap(c["how"]))}.</p></div></div>'
                 for c in s["confusable"] if c["id"] in byid]
    vs = stage_block(STAGE_PAIRS[s["id"]], byid) if has_stage(STAGE_PAIRS.get(s["id"], [])) else (cmp or "".join(vs_cards))
    # Forvekslingsarter som ikke har egen side i leksikonet: kort tekst fra kildesiden.
    other = [c for c in s["confusable"] if c["id"] not in byid and c.get("how")]
    if other:
        vs += '<ul class="feat">' + "".join(f"<li><i>?</i><span>{E(cap(c['how']))}.</span></li>" for c in other) + "</ul>"
    relh = "".join(f'<a href="../artikler/{r}.html"><div class="ph" data-label="Artikkel">' +
                   (f'<img src="../assets/img/{artimg[r]}.webp" alt="" loading="lazy" onerror="this.parentNode.dataset.ph=1;this.remove()">' if artimg.get(r) else "") +
                   f'</div><b>{E(titles[r])}</b></a>' for r in rel)
    more = "".join(f'<a href="{slugs[o["id"]]}.html">{E(o["name"])}</a>' for o in kb if o is not s)
    if s["id"] in PHOTOS:
        image = f'<img src="../assets/img/foto-{s["id"]}.webp" alt="{E(s["name"])}">'
    else:
        image = ""
    inf = INFO.get(s["id"], {})
    li = lambda k: "".join(f"<li>{E(cap(x))}</li>" for x in inf.get(k, []))
    import re as _re
    texts = inf.get("storrelse", []) + s["features"]
    rng = r"\d+(?:[,.]\d+)?\s*(?:[–-]|til)\s*\d+(?:[,.]\d+)?\s*(?:mm|cm)"
    pref = [x for x in texts if not _re.search(r"dronning|hann", x, _re.I)] + texts
    size = next((m.group(0) for x in pref for m in [_re.search(rng, x)] if m), "") or \
           next((m.group(0) for x in pref for m in [_re.search(r"\d+(?:[,.]\d+)?\s*(?:mm|cm)", x)] if m), "")
    size = _re.sub(r"\s*til\s*", "–", size)
    parts = []
    if inf.get("storrelse") or inf.get("utseende"):
        parts.append(f'''<div class="fx id"><div class="big"><small>Størrelse</small><b>{E(size) or "–"}</b><ul>{li("storrelse")}</ul></div><div><small>Utseende</small><ul class="ok">{li("utseende")}</ul></div></div>''')
    if inf.get("tegn"):
        parts.append(f'''<div class="fx sign"><small>Spor og tegn – dette ser du etter</small><ol>{li("tegn")}</ol></div>''')
    infoh = "".join(parts)
    src = f'<p class="small mute">{"Kilder" if len(s.get("sources") or [1]) > 1 else "Kilde"}: {" og ".join(f'<a href="{E(x["url"])}" rel="noopener">{E(x["title"])}</a>' for x in (s.get("sources") or [s["source"]]))}.</p>'
    infoh = f'<section><h2>Fakta om {E(s["name"].lower())}</h2><div class="fxg">{infoh}</div></section>' if infoh else ""
    pin = '<svg viewBox="0 0 24 24" fill="none" stroke="#13201c" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.4"/></svg>'
    where = f'<section><h2>Hvor du finner den</h2><ul class="feat where">{"".join(f"<li><i>{pin}</i><span>{E(cap(x))}</span></li>" for x in inf.get("hvor", []))}</ul></section>' if inf.get("hvor") else ""
    life = (f'<section><h2>Livssyklus og sesong</h2><div class="lc">' + (f'<ol>{li("livssyklus")}</ol>' if inf.get("livssyklus") else "") + bars + '</div></section>') if (inf.get("livssyklus") or bars) else ""
    rows = [(k, t, c) for k, t, c in [("skade", "Skade og helse", "harm"), ("forebygg", "Forebygging", "prev"), ("tiltak", "Slik blir du kvitt den", "act")] if inf.get(k)]
    risk = ""
    if rows:
        btn = f'<a class="btn y arrow" href="{shop}">Se utstyret </a>' if s["pest"] else ""
        risk = ('<section><h2>Skade, forebygging og tiltak</h2><div class="rk">' + "".join(f'<div class="{c}"><h3>{t}</h3><div><ul>{li(k)}</ul>{btn if c == "act" else ""}</div></div>' for k, t, c in rows) + f'</div>{src}</section>')
    elif infoh:
        infoh = infoh.replace("</section>", src + "</section>")
    pest_card = (f'<div class="card sf"><h3>Utstyr mot {E(s["name"].lower())}</h3><p>Feller, åter og forebygging hos Skadedyrbutikken.</p><a class="btn arrow" href="{shop}">Se utvalget </a></div>'
                 if s["pest"] else f'<div class="card sf"><h3>{E(s.get("protected_label", "Fredet art"))}</h3><p>{E(s["protected"])}</p></div>' if s.get("protected")
                 else '<div class="card sf"><h3>Ikke et skadedyr</h3><p>Denne arten gjør normalt ingen skade og trenger ikke bekjempes.</p></div>')
    return f'''{CSS}{CMP_CSS}<section class="sx"><div class="wrap"><div>
<p class="crumb"><a href="index.html">Skadedyrleksikon</a> / {E(GROUP.get(s["group"], ""))}</p>
<h1>{E(s["name"])}</h1><p class="lat">{E(s["latin"])}</p>
<div class="badges"><span class="badge icob">{icon(s["id"], 18)}</span><span class="badge {"y" if s["pest"] else ""}">{"Skadedyr" if s["pest"] else s.get("protected_label", "Fredet") if s.get("protected") else "Ikke et skadedyr"}</span><span class="badge">{E(GROUP.get(s["group"], ""))}</span>{'<span class="badge ok">✓ Kontrollert mot FHI</span>' if s.get("checked") else ""}</div>
<div class="ctas">{f'<a class="btn y arrow" href="../artikler/{rel[0]}.html">Hva gjør jeg nå? </a><a class="btn ghost arrow" href="../index.html#hvadet">Usikker? Last opp et bilde </a>' if rel else '<a class="btn y arrow" href="../index.html#hvadet">Usikker? Last opp et bilde </a>'}</div>{f'<p class="small" style="margin:14px 0 0"><a href="{shop}" style="color:inherit;font-weight:600">Se utstyret i butikken →</a></p>' if s["pest"] else ""}</div>
<figure style="margin:0"><div class="ph" data-label="{E(s["name"])}">{image}</div>{credit(s["id"], s["latin"]).replace('class="cred"', 'class="cred dk"')}</figure></div></section>
<div class="wrap lxw">{tiles_h}<div class="lxb"><div>
<section><h2>Slik kjenner du den igjen</h2><ul class="feat">{feats}</ul></section>
{infoh}
{f'<section id="forveksling"><h2>Kan forveksles med</h2>{vs}</section>' if vs else ""}
{where}
{life}
{risk}
{RECS("sp:" + s["id"], "leksikon-" + s["id"], "Utstyr mot " + s["name"].lower()) if s["pest"] and RECS else ""}
{f'<section><h2>Hva gjør jeg?</h2><div class="rel{" one" if len(rel) == 1 else ""}">{relh}</div></section>' if relh else ""}
<section><h2>Flere i leksikonet</h2><div class="more">{more}</div></section>
</div><aside class="aside">
<div class="card dk"><h3>Er du usikker?</h3><p>Last opp et bilde. Du får et forslag til art og kjennetegnene vurderingen bygger på, kontrollert mot FHIs skadedyrhåndbok.</p><a class="btn y arrow" href="../index.html#hvadet">Finn ut hvilket dyr det er </a></div>
{pest_card}
{BOOK(s["id"], "bok-leksikon-" + s["id"], "../", "card book") if BOOK else ""}
<div class="card sf"><h3>Kilde</h3><p><a href="{s["source"]["url"]}" rel="noopener">{E(s["source"]["title"])}</a></p><p class="small mute" style="margin:0">Ved større angrep bør du kontakte et godkjent skadedyrfirma.</p></div>
</aside></div></div>'''


# ---------- Side-om-side-sammenligning ----------
COMPARE = {}
CMP_CSS = """<style>
.cmpx{margin:0 0 2.4em}
.cmpx .pics{display:grid;grid-template-columns:1fr 1fr;gap:16px;position:relative;margin:0}
.cmpx .pic{margin:0}.cmpx .pic .ph{aspect-ratio:4/3;border-radius:18px;overflow:hidden}.cmpx .pic img{width:100%;height:100%;object-fit:cover;display:block}
.cmpx .pic figcaption{padding:14px 2px 0}.cmpx .pic b{display:block;font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:clamp(26px,2.6vw,34px);line-height:1.05}.cmpx .pic b a{color:inherit;text-decoration-thickness:1px;text-underline-offset:4px}
.cmpx .pic em{display:block;color:var(--mute);font-size:14px;margin-top:4px}
.cmpx .or{position:absolute;z-index:2;left:50%;top:0;transform:translate(-50%,0);margin-top:calc((100% - 16px) / 2 * .75 / 2 - 26px);width:52px;height:52px;border-radius:50%;background:var(--bg);border:1px solid var(--line);display:grid;place-items:center;font-family:"Instrument Serif",Georgia,serif;font-style:italic;font-size:19px;box-shadow:0 6px 18px -10px rgba(0,0,0,.35)}
.cmpx .test{background:var(--soft);border-radius:18px;padding:20px 24px;margin:22px 0 6px;font-size:17px;line-height:1.5}
.cmpx .test small{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--mute);margin-bottom:8px}.cmpx .test small::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--y)}
.cmpx .test a{color:inherit;font-weight:600}
.cmptb{background:var(--soft);border-radius:18px;padding:8px 22px}
.cmpx table{width:100%;border-collapse:collapse;margin:0}.cmpx thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.cmpx tr{display:grid;grid-template-columns:1fr 1fr;column-gap:16px;border-bottom:1px solid var(--line);padding:16px 0}
.cmpx th{grid-column:1/-1;text-align:left;font-size:13px;font-weight:600;color:var(--mute);padding:0 0 6px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.cmpx td{padding:0 2px;font-size:16px;line-height:1.45;vertical-align:top}
.cmpx tr.key th{color:var(--ink)}.cmpx tr.key th span{font-size:11.5px;font-weight:700;background:color-mix(in srgb,var(--y) 28%,var(--bg));color:var(--ink);border-radius:999px;padding:3px 10px}
.cmpx .cr{font-size:12px;color:var(--mute);margin-top:12px}.cmpx .cr a{color:inherit}
.cmptb{background:none;border-radius:0;padding:0}
.cmpx tbody tr{display:grid;grid-template-columns:1fr 1fr;gap:10px 12px;border:1px solid var(--line);border-radius:18px;background:var(--bg);padding:16px 16px 14px;margin:0 0 10px;position:relative}
.cmpx tbody tr.key{border-color:color-mix(in srgb,var(--y) 55%,var(--line));box-shadow:inset 4px 0 0 var(--y)}
.cmpx tbody th{grid-column:1/-1;display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-size:14px;font-weight:600;color:var(--ink);padding:0}
.cmpx tbody td{border-radius:12px;padding:12px 14px;font-size:16px;line-height:1.4}
.cmpx tbody td:nth-of-type(1){background:color-mix(in srgb,#b5652e 13%,var(--bg))}
.cmpx tbody td:nth-of-type(2){background:color-mix(in srgb,var(--mute) 13%,var(--bg))}
.cmpx .bar{display:block;height:8px;border-radius:99px;margin-top:10px;width:var(--w);background:currentColor;opacity:.45}
.cmpx tbody td:nth-of-type(1) .bar{color:#b5652e}
.cmpx tbody td:nth-of-type(2) .bar{color:var(--mute)}
.cmpx thead{display:none}
@media(max-width:640px){.cmpx .pics,.cmpx tr{gap:10px;column-gap:12px}.cmpx .or{width:40px;height:40px;font-size:16px;margin-top:calc((100% - 10px) / 2 * .75 / 2 - 20px)}.cmpx .pic .ph{border-radius:14px}.cmpx td{font-size:15px}.cmpx .test{padding:18px 18px;font-size:16px}}
.scale{margin:0 0 1.5rem}.scale img{display:block;width:100%;height:auto;border-radius:12px}
.tagged{position:relative}.tags{position:absolute;left:0;right:0;top:0;height:100%;pointer-events:none}.tag{position:absolute;top:2%;transform:translateX(-50%);text-align:center;width:max(30%,140px);font-size:14px;line-height:1.3}.tag b{display:block;font-weight:600}.scale-m3{grid-template-columns:repeat(3,1fr)}
.scale-m{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-top:.75rem}
.scale-m div{display:flex;flex-direction:column;gap:.2rem}.scale-m b{font-weight:600}.scale-m span{color:#5a6561;font-size:.95rem}
@media(max-width:560px){.scale-m{grid-template-columns:1fr}}
</style>"""


# Størrelsesfigurer i samme målestokk: (venstre id, høyre id, bildefil, alt, mål venstre, mål høyre)
SCALES = {
    frozenset({"kjempetreveps", "veps"}): ("kjempetreveps", "veps", "kjempetreveps-veps-storrelse", "Kjempetreveps og veps tegnet i samme målestokk, med linjal fra 0 til 5 cm", "Hunn 2,4–4,4 cm", "Arbeidere 11–19 mm"),
}


FIGURE_PAIRS = {frozenset({"mus", "skogmus"})}


# Midtpunkt for hvert dyr i bildet, i prosent av bredden (venstre, høyre). Målt fra bildene.
POS = {
    "jordmaur-stokkmaur-storrelse": (20, 63),
    "kjempetreveps-veps-storrelse": (31, 83),
    "mus-skogmus-storrelse": (24, 72),
    "skjeggkre-solvkre-storrelse": (34, 60),
}


def scale_block(key, kb_by_id, base):
    l, r, img, alt, ml, mr = SCALES[key]
    xl, xr = POS[img]
    tag = lambda i, x: f'<span class="tag" style="left:{x}%"><b>{E(kb_by_id[i]["name"])}</b></span>'
    legend = f'<div><b>{E(kb_by_id[l]["name"])}</b><span>{E(ml)}</span></div><div><b>{E(kb_by_id[r]["name"])}</b><span>{E(mr)}</span></div>'
    return (f'<figure class="scale"><div class="tagged"><img src="{base}assets/img/{img}.webp" alt="{E(alt)}" loading="lazy" decoding="async">'
            f'<div class="tags" aria-hidden="true">{tag(l, xl)}{tag(r, xr)}</div></div>'
            f'<div class="scale-m">{legend}</div>'
            f'<figcaption class="small mute">Begge figurene er tegnet i samme målestokk.</figcaption></figure>')

def compare_block(a, b, kb_by_id, slugs, base="../", link=True):
    d = COMPARE.get(f"{a}|{b}") or COMPARE.get(f"{b}|{a}")
    if not d or frozenset({a, b}) == frozenset({"mus", "rotte"}): return ""
    flip = f"{a}|{b}" not in COMPARE
    A, B = kb_by_id[a], kb_by_id[b]

    def pic(s):
        img = f'<img src="{base}assets/img/foto-{s["id"]}.webp" alt="{E(s["name"])}" loading="lazy">' if s["id"] in PHOTOS else ""
        nm = f'<a href="{base}leksikon/{slugs[s["id"]]}.html">{E(s["name"])}</a>' if link else E(s["name"])
        return f'<figure class="pic"><div class="ph" data-label="{E(s["name"])}"{"" if img else " data-ph=1"}>{img}</div><figcaption><b>{nm}</b><em>{E(s["latin"])}</em></figcaption></figure>'
    def bar(r, left):
        bv = r.get("bar")
        if not bv: return ""
        vals = (bv["b"], bv["a"]) if flip else (bv["a"], bv["b"])
        v = vals[0] if left else vals[1]
        top = max(bv["a"], bv["b"])
        return f'<span class="bar" style="--w:{round(100 * v / top)}%" aria-hidden="true"></span>'
    rows = "".join(f'<tr class="{"key" if r.get("key") else ""}"><th scope="row">{E(r["trait"])}{"<span>Sikreste forskjell</span>" if r.get("key") else ""}</th><td>{E(cap(r["b"] if flip else r["a"]))}{bar(r, True)}</td><td>{E(cap(r["a"] if flip else r["b"]))}{bar(r, False)}</td></tr>' for r in d["rows"])
    creds = " · ".join(f'{E(kb_by_id[i]["name"])}: {E(who(PHOTOS[i]))}{" (beskåret)" if PHOTOS[i].get("cropped") else ""}, <a href="{E(PHOTOS[i].get("license_url") or PHOTOS[i]["page"])}" rel="license noopener">{E(PHOTOS[i]["license"])}</a>' for i in (a, b) if i in PHOTOS)
    test = f'<div class="test"><small>Raskeste test</small>{E(d["test"])}</div>' if d.get("test") else ""
    key = frozenset({A["id"], B["id"]})
    if key in SCALES: tbl = scale_block(key, kb_by_id, base)
    elif key in FIGURE_PAIRS: tbl = ""  # bildet viser forskjellen, tabellen er fjernet
    else: tbl = f'<div class="cmptb"><table><thead><tr><td></td><th scope="col">{E(A["name"])}</th><th scope="col">{E(B["name"])}</th></tr></thead><tbody>{rows}</tbody></table></div>'
    return f'''<div class="cmpx"><div class="pics">{pic(A)}<span class="or" aria-hidden="true">eller</span>{pic(B)}</div>{test}
{tbl}
{f'<div class="cr">Foto: {creds}</div>' if creds else ""}</div>'''


def trio_block(byid, base="../"):
    """Husmus, skogmus og brunrotte i én figur. Navn og mål står rett over hvert dyr, i samme rekkefølge som bildet."""
    # (id, mål, midtpunkt i bildet i prosent av bredden)
    items = [("mus", "Kropp 6–10 cm · Hale 7–10 cm", 15),
             ("skogmus", "Småskogmus: kropp 7–10 cm · Storskogmus: kropp 8–13 cm, hale 9–13 cm", 37),
             ("rotte", "Kropp 18–25 cm · Hale 15–21 cm", 72)]
    alt = "Husmus, skogmus og brunrotte tegnet i samme målestokk, med linjal fra 0 til 40 cm. Fra venstre: husmus, skogmus og brunrotte."
    tags = "".join(f'<span class="tag" style="left:{x}%"><b>{E(byid[i]["name"])}</b></span>' for i, m, x in items)
    legend = "".join(f'<div><b>{E(byid[i]["name"])}</b><span>{E(m)}</span></div>' for i, m, x in items)
    d = COMPARE.get("mus|rotte") or COMPARE.get("rotte|mus") or {}
    test = f'<div class="test"><small>Raskeste test</small>{E(d["test"])}</div>' if d.get("test") else ""
    return (f'<figure class="scale"><div class="tagged"><img src="{base}assets/img/husmus-skogmus-brunrotte-storrelse.webp" alt="{E(alt)}" loading="lazy" decoding="async">'
            f'<div class="tags" aria-hidden="true">{tags}</div></div>'
            f'<div class="scale-m scale-m3">{legend}</div>'
            f'<figcaption class="small mute">Alle tre figurene er tegnet i samme målestokk.</figcaption></figure>{test}')


def rotte_block(byid, base="../"):
    """Brunrotte alene i en egen figur, tegnet etter FHI-mål. Kropp og hale står under bildet."""
    alt = "Brunrotte tegnet i naturlig størrelse mot en linjal fra 0 til 40 cm. Kroppen er ca. 22 cm og halen ca. 17 cm."
    d = COMPARE.get("mus|rotte") or COMPARE.get("rotte|mus") or {}
    test = f'<div class="test"><small>Raskeste test</small>{E(d["test"])}</div>' if d.get("test") else ""
    return ('<div class="cmpx">' + f'<figure class="scale"><img src="{base}assets/img/brunrotte-storrelse.webp" alt="{E(alt)}" loading="lazy" decoding="async">'
            f'<div class="scale-m" style="grid-template-columns:1fr"><div><b>{E(byid["rotte"]["name"])}</b><span>Kropp ca. 22 cm · Hale ca. 17 cm (FHI: kropp 18–25 cm, hale 15–21 cm)</span></div></div>'
            f'<figcaption class="small mute">Tegnet i målestokk med linjalen over.</figcaption></figure>{test}' + '</div>')

def load(repo):
    import json, pathlib
    repo = pathlib.Path(repo)
    for target, f in ((PHOTOS, repo / "site/data/photos.json"), (INFO, repo / "kb/species_info.json"), (COMPARE, repo / "kb/compare.json")):
        if f.exists(): target.update(json.loads(f.read_text()))
    return {s["id"]: s for s in json.loads((repo / "kb/species.json").read_text())["species"]}


ARTICLE_PAIRS = {"stokkmaur-eller-skogsmaur": [("stokkmaur", "skogsmaur"), ("stokkmaur", "jordmaur")], "fukt-solvkre-skjeggkre": [("skjeggkre", "solvkre")],
                 "mus-pa-garden": [("mus", "skogmus")], "rotter-i-byen": [("rotte", "mus")], "smagnagerar": [("mus", "skogmus")],
                 "vepsebol": [("veps", "kjempetreveps")], "humler-og-bier-i-veggen": [], "veggedyr-pa-reise": [("veggedyr", "svaletege")]}
SLUGS = {"mus": "husmus", "skogmus": "skogmus", "rotte": "brunrotte", "veggedyr": "veggedyr", "svaletege": "svaletege", "skjeggkre": "skjeggkre",
         "solvkre": "solvkre", "veps": "stikkeveps", "kjempetreveps": "kjempetreveps", "stokkmaur": "stokkmaur", "skogsmaur": "rod-skogsmaur",
         "jordmaur": "svart-jordmaur", "melmoll": "melmoll", "kakerlakk": "tysk-kakerlakk", "flatt": "skogflatt"}


def article_compare(slug, byid):
    """Kort versjon i artikler: bare «raskeste test» + lenke. Hele tabellen står én gang, i leksikonet (unngår duplisert innhold)."""
    out = []
    for a, b in ARTICLE_PAIRS.get(slug, []):
        d = COMPARE.get(f"{a}|{b}") or COMPARE.get(f"{b}|{a}")
        if not d or not d.get("test"): continue
        A, B = byid[a], byid[b]
        out.append(f'<div class="cmpx"><div class="test"><small>Raskeste test</small>{E(d["test"])} '
                   f'<a href="../leksikon/{SLUGS[a]}.html">Se hele sammenligningen av {E(A["name"].lower())} og {E(B["name"].lower())} i leksikonet →</a></div></div>')
    return (CMP_CSS + '<h2>Se forskjellen</h2>' + "".join(out)) if out else ""
