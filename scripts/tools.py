"""Interaktive verktøysider: «Tett huset»-sjekkliste og fellekalkulator. Bygges av scripts/page.py."""

SHOP = "https://skadedyrbutikken.no/produkter/{}?utm_source=kryp.as&utm_medium=referral&utm_campaign={}"

STYLE = """<style>
.tool-hero{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(24px,4vw,56px);align-items:end}
.prog{background:var(--soft);border-radius:20px;padding:22px 24px}
.prog .big{font:400 64px/1 "Instrument Serif",Georgia,serif}
.pbar2{height:10px;border-radius:5px;background:var(--bg);overflow:hidden;margin:12px 0 6px}.pbar2 i{display:block;height:100%;background:var(--y);transition:width .4s}
.grp{margin-top:40px}.grp h2{font-size:clamp(28px,3vw,38px)}
.item{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px 18px;align-items:center;padding:16px 0;border-bottom:1px solid var(--line)}
.item b{display:block;font-size:17px}.item span{color:var(--mute);font-size:15px}
.seg{display:flex;gap:6px;flex-wrap:wrap}
.seg button{min-height:42px;padding:0 16px;border-radius:999px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);font:600 14.5px "Schibsted Grotesk",sans-serif;cursor:pointer}
.seg button[aria-pressed=true].ok{background:#2c4a3f;border-color:#2c4a3f;color:#fff}
.seg button[aria-pressed=true].fix{background:var(--y);border-color:var(--y);color:#111715}
.side2{position:sticky;top:96px;background:var(--pine);color:var(--onDark);border-radius:22px;padding:26px}
.side2 h3{font:400 34px/1 "Instrument Serif",Georgia,serif;margin-bottom:10px}
.side2 ul{padding-left:1.1em;margin:0 0 16px}.side2 li{margin:6px 0}
.side2 .mute{color:var(--muteDark)}
.cols2{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(24px,4vw,56px);align-items:start}
.form{display:grid;gap:22px}
.field label,.field legend{display:block;font-weight:600;margin-bottom:8px}
.field fieldset{border:0;padding:0;margin:0}
.chips2{display:flex;gap:8px;flex-wrap:wrap}
.chips2 label{position:relative;display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;border:1.5px solid var(--line);cursor:pointer;font-weight:500}
.chips2 input{position:absolute;opacity:0;pointer-events:none}
.chips2 label:has(input:checked){background:var(--ink);color:var(--bg);border-color:var(--ink)}
.chips2 label:has(input:focus-visible){outline:3px solid var(--y);outline-offset:3px}
.result2 .num{font:400 96px/1 "Instrument Serif",Georgia,serif;color:var(--y)}
.result2 table{width:100%;border-collapse:collapse;margin:14px 0;font-size:15px}.result2 td{padding:7px 0;border-bottom:1px solid #2a4840}.result2 td:last-child{text-align:right;font-variant-numeric:tabular-nums}
.warn{background:#7a2a1d;border-radius:14px;padding:14px 16px;margin:12px 0}
@media(max-width:860px){.tool-hero,.cols2{grid-template-columns:1fr}.side2{position:static}}
@media(max-width:600px){.item{grid-template-columns:1fr}}
@media print{.top,.note,footer,.seg,.side2 .btn{display:none!important}.side2{position:static;color:#000;background:#fff;border:1px solid #000}}
</style>"""

CHECK = [
 ("Ute rundt huset", [
   ("grunnmur", "Overgangen mellom grunnmur og vegg", "Ofte utsatt. Se etter sprekker og åpninger hele veien rundt.", "tettemasse"),
   ("kledning", "Under nederste del av kledningen", "Mus kommer ofte inn her.", "musebørste"),
   ("ventiler", "Lufteventiler og luftehull", "Åpne ventiler må ha netting.", "netting"),
   ("ror", "Rør, kabler og slanger som går inn i veggen", "Åpninger større enn 6 mm slipper inn mus.", "tettemasse"),
   ("gress", "Høyt gress, kratt og ved inntil veggen", "Gir skjul. Hold gresset nede og legg veden et stykke unna.", ""),
   ("fuglemat", "Fuglemat og nedfallsfrukt", "Ikke mat fugler på bakken.", "")]),
 ("Dører og porter", [
   ("dorer", "Ytterdører slutter tett mot terskelen", "En spalte under døra er nok for en mus.", "børsteliste"),
   ("karm", "Sprekker mellom karm og vegg", "Sjekk både dører og vinduer.", "tettemasse"),
   ("garasje", "Garasjeport og boddør", "Porter har ofte store åpninger nederst.", "børsteliste")]),
 ("Inne", [
   ("vask", "Under kjøkkenvasken der rørene kommer inn", "En klassisk vei inn.", "tettemasse"),
   ("komfyr", "Bak komfyr, kjøleskap og oppvaskmaskin", "Se etter hull og ekskrementer.", ""),
   ("kjeller", "Kjeller og krypkjeller", "Sjekk hjørner, sluk og rørgjennomføringer.", "tettemasse"),
   ("loft", "Loft og takfot", "Lytt etter krafsing om kvelden.", "netting")]),
 ("Mat og avfall", [
   ("torrvarer", "Tørrvarer i tette bokser", "Mel, gryn, frø og dyrefôr.", "bokser"),
   ("avfall", "Avfall i lukket beholder", "Både inne og ute.", ""),
   ("dyrefor", "Ikke mat til kjæledyr ute", "Trekker til seg både mus og rotter.", "")]),
]

NEEDS = {"tettemasse": ("Tettemasse eller tetteremser for gnagere", "gnagere"), "musebørste": ("Musebørster til kledning", "gnagere"),
         "netting": ("Metallnetting til ventiler", "gnagere"), "børsteliste": ("Børstelister til dører og porter", "gnagere"),
         "bokser": ("Tette oppbevaringsbokser", "hus-og-hage")}


def _check_body():
    import json
    items = "".join(f'''<div class="grp"><h2>{g}</h2>''' + "".join(f'''<div class="item" data-id="{i}" data-need="{n}"><div><b>{t}</b><span>{d}</span></div>
<div class="seg" role="group" aria-label="{t}"><button type="button" class="ok" aria-pressed="false">Tett / OK</button><button type="button" class="fix" aria-pressed="false">Må fikses</button></div></div>''' for i, t, d, n in its) + "</div>" for g, its in CHECK)
    total = sum(len(i) for _, i in CHECK)
    return STYLE + f'''<section class="band" style="padding-bottom:0"><div class="wrap tool-hero">
<div><span class="kicker">Verktøy · Sjekkliste</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Tett huset før <em>vinteren</em></h1>
<p class="mute" style="font-size:19px;max-width:48ch">Gå runden med lommelykt. Merk hvert punkt som tett eller «må fikses», så lager vi handlelisten for deg. Alle åpninger større enn 6 mm bør stenges.</p></div>
<div class="prog"><span class="small mute">Sjekket</span><div class="big"><span id="done">0</span> / {total}</div><div class="pbar2"><i id="pbar" style="width:0"></i></div><span class="small mute" id="pmsg">Lagres i nettleseren din.</span></div>
</div></section>
<section class="band"><div class="wrap cols2"><div>{items}</div>
<aside class="side2" aria-live="polite"><h3>Handleliste</h3><div id="list"><p class="mute">Merk punkter som «må fikses», så dukker det du trenger opp her.</p></div>
<div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn" type="button" id="copy">Kopier listen</button><button class="btn" type="button" id="reset">Nullstill</button></div>
<p class="small mute" style="margin-top:14px">Har du allerede mus? <a href="fellekalkulator.html" style="color:var(--y)">Regn ut hvor mange feller du trenger</a>.</p></aside>
</div></section>
<script>{{
const NEEDS={json.dumps(NEEDS, ensure_ascii=False)},SHOP=(c)=>"https://skadedyrbutikken.no/produkter/"+c+"?utm_source=kryp.as&utm_medium=referral&utm_campaign=tett-huset";
let st={{}};try{{st=JSON.parse(localStorage.getItem("sg-tett"))||{{}}}}catch(e){{}}
const items=[...document.querySelectorAll(".item")];
function save(){{try{{localStorage.setItem("sg-tett",JSON.stringify(st))}}catch(e){{}}}}
function render(){{
 items.forEach(it=>{{const v=st[it.dataset.id];it.querySelector(".ok").setAttribute("aria-pressed",v==="ok");it.querySelector(".fix").setAttribute("aria-pressed",v==="fix")}});
 const n=Object.keys(st).length;document.getElementById("done").textContent=n;document.getElementById("pbar").style.width=(100*n/items.length)+"%";
 document.getElementById("pmsg").textContent=n===items.length?"Ferdig! Huset er gått gjennom.":"Lagres i nettleseren din.";
 const fix=items.filter(it=>st[it.dataset.id]==="fix"),needs=[...new Set(fix.map(it=>it.dataset.need).filter(Boolean))];
 const todo=fix.filter(it=>!it.dataset.need).map(it=>it.querySelector("b").textContent);
 document.getElementById("list").innerHTML=!fix.length?'<p class="mute">Merk punkter som «må fikses», så dukker det du trenger opp her.</p>':
  (needs.length?"<ul>"+needs.map(k=>`<li><a href="${{SHOP(NEEDS[k][1])}}" style="color:#fff">${{NEEDS[k][0]}}</a></li>`).join("")+"</ul>":"")+
  (todo.length?'<p class="small mute" style="margin:0 0 6px">Uten innkjøp:</p><ul>'+todo.map(t=>`<li>${{t}}</li>`).join("")+"</ul>":"")+
  (needs.length?`<a class="btn y arrow" href="${{SHOP("gnagere")}}" style="margin-bottom:12px">Handle hos Skadedyrbutikken </a>`:"");
}}
items.forEach(it=>it.querySelector(".seg").addEventListener("click",e=>{{const b=e.target.closest("button");if(!b)return;const v=b.classList.contains("ok")?"ok":"fix";if(st[it.dataset.id]===v)delete st[it.dataset.id];else st[it.dataset.id]=v;save();render()}}));
document.getElementById("reset").onclick=()=>{{st={{}};save();render()}};
document.getElementById("copy").onclick=async()=>{{const t=[...document.querySelectorAll("#list li")].map(l=>"- "+l.textContent).join("\\n")||"Ingenting å kjøpe ennå.";try{{await navigator.clipboard.writeText(t);document.getElementById("copy").textContent="Kopiert"}}catch(e){{document.getElementById("copy").textContent="Kunne ikke kopiere"}}}};
render();
}}</script>'''


def _calc_body():
    rooms = ["Kjøkken", "Under vasken", "Loft", "Kjeller / krypkjeller", "Bod / garasje", "Stue", "Soverom", "Vaskerom"]
    return STYLE + f'''<section class="band" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Verktøy · Kalkulator</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Hvor mange <em>feller</em> trenger du?</h1>
<p class="mute" style="font-size:19px;max-width:56ch">Mus beveger seg ofte bare noen meter fra bolet. Derfor må fellene stå tett, der du faktisk ser spor. Svar på fire spørsmål, så får du et forslag og en plan for plasseringen.</p>
</div></section>
<section class="band"><div class="wrap cols2">
<form class="form" id="f" onsubmit="return false">
 <div class="field"><fieldset><legend>Hva sliter du med?</legend><div class="chips2">
  <label><input type="radio" name="pest" value="mus" checked>Mus</label><label><input type="radio" name="pest" value="rotte">Rotter</label></div></fieldset></div>
 <div class="field"><fieldset><legend>Hvor bor du?</legend><div class="chips2">
  <label><input type="radio" name="type" value="enebolig" checked>Enebolig</label><label><input type="radio" name="type" value="rekkehus">Rekkehus</label><label><input type="radio" name="type" value="leilighet">Leilighet</label><label><input type="radio" name="type" value="hytte">Hytte</label></div></fieldset></div>
 <div class="field"><fieldset><legend>Hvor mange etasjer, medregnet kjeller og loft?</legend><div class="chips2">
  {"".join(f'<label><input type="radio" name="floors" value="{n}"{" checked" if n == 2 else ""}>{n}</label>' for n in range(1, 5))}</div></fieldset></div>
 <div class="field"><fieldset><legend>Hvor har du sett spor (ekskrementer, gnag, lyder)?</legend><div class="chips2">
  {"".join(f'<label><input type="checkbox" name="room" value="{r}"{" checked" if r == "Kjøkken" else ""}>{r}</label>' for r in rooms)}</div></fieldset></div>
 <div class="field"><fieldset><legend>Hvor mye spor?</legend><div class="chips2">
  <label><input type="radio" name="amount" value="1">Litt</label><label><input type="radio" name="amount" value="2" checked>En del</label><label><input type="radio" name="amount" value="3">Mye</label></div></fieldset></div>
</form>
<aside class="side2 result2" aria-live="polite" id="out"></aside>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap" style="max-width:860px">
<h2>Slik setter du fellene</h2>
<ul>
<li>Sett fellene langs veggene der musene ferdes – på gulvet og gjerne oppe ved taket – med utløseren inn mot veggen.</li>
<li>Sett to feller ved siden av hverandre, omtrent 2–3 cm fra hverandre, eller to og to etter hverandre langs veggen.</li>
<li>Jo flere feller, jo bedre. Mus har ofte kort aksjonsradius, så fellene må stå tett.</li>
<li>Bruk åte som lukter godt. Det må konkurrere med all annen mat musene har tilgang på.</li>
<li>Sjekk fellene daglig, og sett feller i alle etasjer – også bod, kaldtloft og krypkjeller.</li>
</ul>
<h2>Vanlige spørsmål om musefeller</h2>
<h3>Hvorfor går ikke musa i fella?</h3>
<p>Som regel står fella feil eller er for få. Mus holder seg ofte innenfor noen få meter fra reiret og går langs veggene, så en felle midt på gulvet blir ofte gått forbi. Flytt fellene inn mot veggen der du ser spor, og sett flere. Rotter er i tillegg forsiktige med nye ting: sett ut fellene uspente med åte i noen dager først, så de venner seg til dem.</p>
<h3>Hva er det beste åtet?</h3>
<p>FHI nevner peanøttsmør, bacon, sjokolade, rosiner, nøtter, frukt og leverpostei. Reirmateriale som bomull eller papir kan også lokke. Vet du ikke hva musene spiser, prøv 3–4 typer og fortsett med den som blir tatt.</p>
<h3>Hvor ofte skal jeg sjekke fellene?</h3>
<p>Så ofte du kan, helst daglig. Får du fangst i flere uker, kommer det fortsatt inn mus et sted. Se <a href="../artikler/mus-i-veggen.html">slik finner du inngangen</a>.</p>
<h3>Er limfeller lov?</h3>
<p>Nei. Limfeller og drukningsfeller er ikke tillatt. Elektriske feller må gi umiddelbart og varig bevissthetstap.</p>
<p class="small mute">Kilder: <a href="https://fhi.no/sk/skadedyrhandboka/gnagere/husmus">FHI: Husmus</a>, <a href="https://fhi.no/sk/skadedyrhandboka/gnagere/brunrotte">FHI: Brunrotte</a>, <a href="https://fhi.no/sk/skadedyrhandboka/gnagere/klatremus">FHI: Klatremus</a>, <a href="https://fhi.no/sk/skadedyrhandboka/gnagere/rodmus">FHI: Rødmus</a>, <a href="https://www.huseierne.no/alt-om-bolig/inneklima-og-miljo/mus-som-skadedyr-forebygge-og-bekjempe/">Huseierne: Mus som skadedyr</a>. Antallet er vår tommelfingerregel ut fra disse rådene, ikke en fast norm.</p>
</div></section>
<script>{{
const f=document.getElementById("f"),out=document.getElementById("out");
const SHOP="https://skadedyrbutikken.no/produkter/gnagere?utm_source=kryp.as&utm_medium=referral&utm_campaign=fellekalkulator";
function calc(){{
 const d=new FormData(f),pest=d.get("pest"),type=d.get("type"),floors=+d.get("floors"),amount=+d.get("amount"),rooms=d.getAll("room");
 const pairsPer=amount,active=rooms.map(r=>[r,pairsPer*2]);
 const monitor=Math.max(0,floors-Math.min(floors,new Set(rooms.map(r=>/Loft/.test(r)?"loft":/Kjeller/.test(r)?"kjeller":"hoved")).size))*2;
 let total=active.reduce((a,[,n])=>a+n,0)+monitor;
 const multi=type==="hytte";
 let html=`<span class="small mute">Forslag</span><div class="num">${{total}}</div><p style="margin:0">${{pest==="rotte"?"rottefeller":multi?"feller – gjerne noen fleremusfeller":"musefeller (klappfeller)"}}</p>`;
 if(pest==="rotte")html+=`<div class="warn"><b>Rotter innendørs?</b><br>Rotter er ofte sky for nye gjenstander, og bekjempelsen er vanskeligere enn for mus. Vi anbefaler å kontakte en skadedyrbekjemper.</div>`;
 html+="<table>"+active.map(([r,n])=>`<tr><td>${{r}}</td><td>${{n}} feller</td></tr>`).join("")+(monitor?`<tr><td>Overvåking i øvrige etasjer</td><td>${{monitor}} feller</td></tr>`:"")+"</table>";
 if(!rooms.length)html+=`<p class="mute small">Ingen spor ennå? Sett et par feller i hver etasje for å følge med, og <a href="tett-huset.html" style="color:var(--y)">tett huset</a>.</p>`;
 if(multi)html+=`<p class="mute small">I en hytte som står tom lenge, passer fleremusfeller som ikke må tømmes etter hver fangst.</p>`;
 html+=`<a class="btn y arrow" href="${{SHOP}}">Se feller hos Skadedyrbutikken </a><p class="small mute" style="margin:12px 0 0">Tetter du ikke inngangene, kommer nye mus inn. <a href="tett-huset.html" style="color:var(--y)">Bruk sjekklisten</a>.</p>`;
 out.innerHTML=html;
}}
f.addEventListener("change",calc);calc();
}}</script>'''


def _who_body():
    return STYLE + """<section class="band" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Verktøy · Ansvar</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Hvem <em>betaler</em> for skadedyrene?</h1>
<p class="mute" style="font-size:19px;max-width:56ch">Svar på tre spørsmål, så får du hovedregelen for din situasjon og hva du bør gjøre først. Leiekontrakten, vedtektene og forsikringsvilkårene dine avgjør til slutt.</p>
</div></section>
<section class="band"><div class="wrap cols2">
<form class="form" id="f" onsubmit="return false">
 <div class="field"><fieldset><legend>Hvordan bor du?</legend><div class="chips2">
  <label><input type="radio" name="bo" value="leier" checked>Jeg leier</label><label><input type="radio" name="bo" value="borettslag">Borettslag</label><label><input type="radio" name="bo" value="sameie">Sameie</label><label><input type="radio" name="bo" value="eier">Eget hus eller hytte</label></div></fieldset></div>
 <div class="field"><fieldset><legend>Hvor holder dyrene til?</legend><div class="chips2">
  <label><input type="radio" name="hvor" value="inne" checked>Inne i boligen min</label><label><input type="radio" name="hvor" value="felles">Kjeller, loft, oppgang eller søppelrom</label><label><input type="radio" name="hvor" value="ute">Ute på tomta</label><label><input type="radio" name="hvor" value="flere">I flere boliger i bygget</label></div></fieldset></div>
 <div class="field"><fieldset><legend>Vet du hvordan de kom inn?</legend><div class="chips2">
  <label><input type="radio" name="inn" value="vet-ikke" checked>Vet ikke</label><label><input type="radio" name="inn" value="bygget">Gjennom hull, rør eller fra naboen</label><label><input type="radio" name="inn" value="selv">Jeg tok dem trolig med inn (bagasje, brukte møbler)</label></div></fieldset></div>
</form>
<aside class="side2" aria-live="polite" id="out"></aside>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap" style="max-width:860px">
<h2>Hvorfor svaret blir slik</h2>
<p>Hovedregelen er at den som har ansvaret for vedlikehold av stedet dyrene kommer inn eller holder til, må sørge for bekjempelsen. I leieforhold har utleier hovedansvaret for vedlikeholdet. I borettslag og sameie har du ansvar for din egen bolig, mens laget eller sameiet har ansvar for fellesdeler og bygningen utvendig. Har noen selv tatt dyrene med seg inn, kan de bli ansvarlige for kostnaden.</p>
<p>Les hele gjennomgangen, med kilder, i <a href="../artikler/hvem-betaler-for-skadedyr.html">Hvem betaler for skadedyr?</a></p>
<p class="small mute">Generell informasjon, ikke juridisk rådgivning.</p>
</div></section>
<script>{
const f=document.getElementById("f"),out=document.getElementById("out");
const T={
 leier:{who:"Utleier",why:"Etter husleieloven har utleier hovedansvaret for vedlikeholdet, og skadedyr er ikke blant tingene leier skal vedlikeholde.",do:["Varsle utleier skriftlig nå, med bilder og datoer.","Gi rimelig tid til å rette det. Skjer det ingenting, kan du kreve prisavslag eller rette det selv og kreve utgiftene dekket.","Ikke bestill skadedyrfirma selv før utleier har svart, ellers kan du bli sittende med regningen."]},
 borettslag:{who:"Du, for egen leilighet",why:"Andelseieren har ansvar for vedlikehold innvendig i egen bolig, og mange vedtekter sier at du skal holde boligen fri for insekter og skadedyr.",do:["Varsle styret med en gang. Mange vedtekter krever det.","Spør styret om borettslagets forsikring dekker bekjempelsen.","Kommer dyrene inn gjennom fasaden eller felles rør, er det laget som må tette."]},
 sameie:{who:"Du, for egen bruksenhet",why:"Seksjonseieren har ansvar for egen bruksenhet, og sameiet har ansvar for alt utvendig og felles.",do:["Varsle styret, særlig hvis dyrene kan komme fra fellesdeler eller spre seg til naboer.","Les vedtektene. De kan fordele ansvaret annerledes.","Sjekk både din egen og sameiets forsikring."]},
 eier:{who:"Du",why:"Når du eier huset eller hytta selv, er vedlikeholdet ditt ansvar. Men forsikringen kan dekke bekjempelsen.",do:["Ring forsikringsselskapet før du bestiller firma. Mange har avtale med et bestemt firma.","Spør om forsikringen dekker akkurat dette dyret, skader på bygningen og om det er egenandel.","Tett inngangene, ellers kommer nye dyr."]}};
function calc(){
 const d=new FormData(f),bo=d.get("bo"),hvor=d.get("hvor"),inn=d.get("inn");
 let r=JSON.parse(JSON.stringify(T[bo]));
 if((bo==="borettslag"||bo==="sameie")&&(hvor==="felles"||hvor==="ute")){r.who=bo==="borettslag"?"Borettslaget":"Sameiet";r.why="Fellesarealer, kjeller, loft og uteområder er "+(bo==="borettslag"?"borettslagets":"sameiets")+" ansvar.";r.do=["Varsle styret skriftlig med bilder.","Styret bestiller og betaler bekjempelsen, ofte gjennom lagets forsikring.","Hold egen bolig ryddet for mat og søppel, så dyrene ikke trekker inn hos deg."];}
 if((bo==="borettslag"||bo==="sameie"||bo==="leier")&&hvor==="flere"){r.who=bo==="leier"?"Utleier, sammen med styret":"Styret bør samordne";r.why="Veggedyr og kakerlakker sprer seg mellom boliger. FHI anbefaler å bekjempe veggedyr i hele bygget, ikke bare én bolig om gangen.";r.do=["Varsle "+(bo==="leier"?"utleier, og be utleier kontakte styret":"styret")+" med en gang.","Ikke spray selv. Det kan spre veggedyrene til flere rom.","Be om at bekjempelsen omfatter alle berørte boliger samtidig."];}
 if(bo==="leier"&&inn==="selv"){r.who="Trolig deg";r.why="Har du selv tatt med dyrene inn, for eksempel veggedyr i bagasje eller brukte møbler, kan utleier kreve at du dekker kostnaden. Utleier må i så fall kunne vise det.";r.do=["Varsle utleier likevel, med en gang. Venter du, kan skaden og regningen bli større.","Få bekjempelsen gjort av fagfolk, så det blir gjort riktig én gang.","Sjekk innboforsikringen din."];}
 if(bo==="eier"&&hvor==="flere"){r.why="Når du eier selv, er det ditt ansvar. Har du utleiedel, må du som utleier også ordne det for leietakeren.";}
 out.innerHTML=`<span class="small mute">Hovedregel</span><h3>${r.who}</h3><p>${r.why}</p><b>Gjør dette nå</b><ul>${r.do.map(x=>`<li>${x}</li>`).join("")}</ul><a class="btn y arrow" href="../artikler/hvem-betaler-for-skadedyr.html">Les hele gjennomgangen </a>`;
}
f.addEventListener("change",calc);calc();
}</script>"""


def _log_body():
    checks = ["Dører og vinduer lukket, dørbørster og insektnett hele", "Ingen nye hull eller sprekker rundt rør, kabler og ventiler",
              "Avfallsbeholdere ute har lokk, og det er ryddig rundt dem", "Tørrvarer i tette beholdere, ingen spinn eller søl",
              "Varer på lager hevet fra gulvet og rotert (eldst først)", "Under og bak utstyr: ingen ekskrementer, gnag eller insekter",
              "Feller og stasjoner kontrollert", "Varemottak kontrollert for gnag, insekter og spinn"]
    rows = "".join(f"<tr><td>{c}</td>" + "".join('<td class="ck"><span></span></td>' for _ in range(5)) + "</tr>" for c in checks)
    blank = "".join('<tr>' + ''.join('<td><input aria-label="felt"></td>' for _ in range(6)) + '</tr>' for _ in range(7))
    return STYLE + """<style>
.sheet{background:#fff;color:#111;border:1px solid var(--line);border-radius:16px;padding:clamp(18px,3vw,36px);margin-top:20px}
.sheet h2{font-size:26px;margin:22px 0 8px}.sheet h2:first-child{margin-top:0}
.hdr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 18px}
.hdr label{display:grid;gap:4px;font-size:13px;color:#555}.hdr input,.lt input{font:inherit;color:#111;border:0;border-bottom:1px solid #999;padding:4px 2px;background:transparent;width:100%}
.lt{width:100%;border-collapse:collapse;font-size:14px}.lt th,.lt td{border:1px solid #bbb;padding:6px 8px;text-align:left;vertical-align:middle}
.lt th{background:#f3f1ea}.lt td.ck{text-align:center;width:70px}.lt td.ck span{display:inline-block;width:16px;height:16px;border:1.5px solid #333;border-radius:3px}
.lt input{border:0}
.legend{font-size:12.5px;color:#555;margin-top:6px}
@media print{@page{size:A4;margin:12mm}body{background:#fff}.top,footer,.noprint,.note,.recs{display:none!important}.band{padding:0!important}.sheet{border:0;padding:0;margin:0}.wrap{max-width:none!important;padding:0!important}.sheet h2{margin:14px 0 6px;font-size:22px}.lt{font-size:12.5px}.lt th,.lt td{padding:5px 7px}.lt input{padding:2px}.hdr{gap:6px 18px}}
</style>
<section class="band noprint" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Verktøy · For bedrift</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Logg for <em>skadedyrkontroll</em></h1>
<p class="mute" style="font-size:19px;max-width:60ch">En enkel logg for internkontrollen i bakeri, restaurant, kantine og butikk. Fyll inn feltene her eller for hånd, og skriv ut eller lagre som PDF. Én logg per måned.</p>
<p><button class="btn y" type="button" onclick="print()">Skriv ut eller lagre som PDF</button> <a class="btn arrow" href="../artikler/internkontroll-skadedyr.html">Les om kravene </a></p>
</div></section>
<section class="band" style="padding-top:0"><div class="wrap" style="max-width:980px"><div class="sheet">
<h2>Logg for skadedyrkontroll</h2>
<div class="hdr">
<label>Virksomhet<input></label><label>Måned og år<input></label>
<label>Ansvarlig for skadedyrkontroll<input></label><label>Skadedyrfirma og telefon (hvis avtale)<input></label>
</div>
<h2>Ukentlig kontroll</h2>
<table class="lt"><thead><tr><th>Kontrollpunkt</th><th>Uke 1</th><th>Uke 2</th><th>Uke 3</th><th>Uke 4</th><th>Uke 5</th></tr></thead><tbody>""" + rows + """</tbody></table>
<p class="legend">Kryss av når punktet er OK. Er noe ikke i orden, skriv det inn under «Funn og tiltak».</p>
<h2>Funn og tiltak</h2>
<table class="lt"><thead><tr><th>Dato</th><th>Hvor</th><th>Hva ble funnet</th><th>Tiltak</th><th>Fulgt opp (dato)</th><th>Sign.</th></tr></thead><tbody>""" + blank + """</tbody></table>
<p class="legend">Ved funn: fjern årsaken, iverksett bekjempelse og kontakt skadedyrfirma om nødvendig. Ta vare på protokollen fra skadedyrfirmaet sammen med denne loggen. Gift mot gnagere kan bare brukes av godkjente skadedyrbekjempere.</p>
<p class="legend">Kryp.as · kryp.as/verktoy/skadedyrlogg.html</p>
</div></div></section>"""


NOTICE = {
 "mus": ("Mus i bygget", "Det er sett mus i bygget. Mus kommer gjennom åpninger på bare 6 millimeter og finner mat overalt der det er søl.",
         ["Oppbevar mat og dyrefôr i tette bokser.", "Ikke sett søppelposer i oppgangen, kjelleren eller på balkongen.", "Si fra hvis du ser ekskrementer, gnag eller hull i vegger og gulv.", "Klappfeller i egen bolig er greit. Sett dem langs veggene der du ser spor."],
         ["Ikke bruk musegift. Det er forbudt for privatpersoner."]),
 "rotter": ("Rotter ved bygget", "Det er sett rotter ved bygget. Rotter trekkes mot mat og skjul, og kan komme inn gjennom åpninger på 12 millimeter, avløp og sluk.",
         ["Hold lokket på søppeldunker og containere lukket, og lukk døra til søppelrommet.", "Ikke mat fugler på bakken, og ikke la dyrefôr stå ute.", "Si fra med en gang hvis du ser rotter, ekskrementer eller hull i bakken inntil veggen.", "Si fra hvis du hører lyder i vegger eller tak."],
         ["Ikke bruk gift. Det er forbudt for privatpersoner.", "Ikke prøv å tette hull selv i fellesarealer. Si fra til styret."]),
 "veggedyr": ("Veggedyr i bygget", "Det er funnet veggedyr i bygget. Veggedyr sprer seg mellom leiligheter, og bekjempelsen virker bare hvis vi gjør det sammen. Veggedyr har ingenting med renhold å gjøre.",
         ["Si fra hvis du får bitt om natta, eller ser små svarte prikker eller blodflekker i senga.", "Gi skadedyrfirmaet tilgang til leiligheten for inspeksjon når du blir bedt om det.", "Følg rådene fra skadedyrfirmaet om vask og forberedelse."],
         ["Ikke spray med insektmiddel selv. Det sprer dyrene.", "Ikke flytt madrasser, møbler eller klær ut eller gjennom oppgangen før de er behandlet.", "Ikke sett møbler i fellesarealer eller ved søppelet."]),
 "kakerlakker": ("Kakerlakker i bygget", "Det er funnet kakerlakker i bygget. De sprer seg mellom leiligheter langs rør og ledninger, og alle berørte leiligheter må behandles samtidig.",
         ["Oppbevar all mat i tette bokser, og tørk opp søl.", "Ikke la oppvask, dyrefôr eller søppel stå over natta.", "Si fra hvis du ser kakerlakker, også om det bare er én.", "Gi skadedyrfirmaet tilgang til leiligheten når du blir bedt om det."],
         ["Ikke spray med insektmiddel selv. Det sprer dyrene og kan ødelegge for bekjempelsen."]),
 "skjeggkre": ("Skjeggkre i bygget", "Det er funnet skjeggkre i bygget. Skjeggkre bekjempes over tid med åte, og det virker best når alle leiligheter er med.",
         ["Si fra hvis du ser skjeggkre, og noter omtrent hvor mange og hvor.", "Gi skadedyrfirmaet tilgang til å legge ut åte.", "Støvsug jevnlig, særlig langs lister."],
         ["Ikke fjern, vask bort eller flytt åtet som er lagt ut.", "Ikke spray med insektmiddel. La åtet gjøre jobben."]),
 "faraomaur": ("Faraomaur i bygget", "Det er funnet faraomaur i bygget. Det er bitte små, brungule maur på rundt 2 millimeter som trives ved varme rør, sluk og på kjøkken og bad.",
         ["Si fra hvis du ser små gulbrune maur, særlig på kjøkkenet eller badet.", "Gi skadedyrfirmaet tilgang til leiligheten når du blir bedt om det.", "Oppbevar søt mat i tette bokser."],
         ["Ikke spray maurene. Det kan få kolonien til å dele seg og spre seg.", "Ikke fjern åtet som er lagt ut."]),
}


def _notice_body():
    import json as _json
    opts = "".join(f'<label><input type="radio" name="dyr" value="{k}"{" checked" if k == "mus" else ""}>{v[0].split(" ")[0]}</label>' for k, v in NOTICE.items())
    return STYLE + """<style>
.notice{background:#fff;color:#111;border:1px solid var(--line);border-radius:16px;padding:clamp(22px,4vw,48px)}
.notice h2{font:400 clamp(36px,5vw,58px)/1 "Instrument Serif",Georgia,serif;margin:0 0 14px}
.notice h3{font-size:20px;margin:22px 0 6px}.notice ul{margin:0;padding-left:1.2em}.notice li{margin:6px 0}
.notice .from{margin-top:26px;padding-top:14px;border-top:1px solid #ccc;font-size:15px}
.form input[type=text],.form input[type=date]{font:inherit;width:100%;min-height:44px;padding:8px 12px;border:1.5px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink)}
@media print{@page{size:A4;margin:16mm}.top,footer,.noprint,.note,.recs{display:none!important}.band{padding:0!important}.cols2{display:block}.wrap{max-width:none!important;padding:0!important}.notice{border:0;padding:0}}
</style>
<section class="band noprint" style="padding-bottom:0"><div class="wrap">
<span class="kicker">Verktøy · For styret</span><h1 style="font-size:clamp(40px,5.4vw,72px)">Oppslag til <em>beboerne</em></h1>
<p class="mute" style="font-size:19px;max-width:60ch">Når det er skadedyr i et borettslag eller sameie, avhenger resultatet av at alle gjør det samme. Velg skadedyr, fyll inn feltene, og skriv ut oppslaget til oppgangen eller lagre det som PDF til e-post.</p>
</div></section>
<section class="band"><div class="wrap cols2">
<form class="form noprint" id="f" onsubmit="return false">
 <div class="field"><fieldset><legend>Hvilket skadedyr gjelder det?</legend><div class="chips2">""" + opts + """</div></fieldset></div>
 <div class="field"><label for="bygg">Borettslag, sameie eller adresse</label><input type="text" id="bygg" placeholder="For eksempel Solbakken borettslag, oppgang B"></div>
 <div class="field"><label for="fra">Fra</label><input type="text" id="fra" placeholder="Styret"></div>
 <div class="field"><label for="kontakt">Si fra til (navn, telefon eller e-post)</label><input type="text" id="kontakt" placeholder="styret@eksempel.no eller 400 00 000"></div>
 <div class="field"><label for="firma">Skadedyrfirma (valgfritt)</label><input type="text" id="firma" placeholder="Navn på firmaet"></div>
 <div class="field"><label for="dato">Dato for inspeksjon eller behandling (valgfritt)</label><input type="date" id="dato"></div>
 <p><button class="btn y" type="button" onclick="print()">Skriv ut eller lagre som PDF</button></p>
 <p class="small mute">Teksten bygger på rådene fra Folkehelseinstituttet. Les mer om <a href="../artikler/hvem-betaler-for-skadedyr.html">hvem som har ansvaret</a>.</p>
</form>
<div class="notice" id="out" aria-live="polite"></div>
</div></section>
<script>{
const N=""" + _json.dumps(NOTICE, ensure_ascii=False) + """;
const f=document.getElementById("f"),out=document.getElementById("out"),$=(id)=>document.getElementById(id).value.trim();
const esc=(s)=>s.replace(/[&<>"]/g,(c)=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function draw(){
 const k=new FormData(f).get("dyr"),[title,intro,dos,donts]=N[k],bygg=$("bygg"),fra=$("fra")||"Styret",kontakt=$("kontakt"),firma=$("firma"),d=$("dato");
 const dato=d?new Date(d+"T12:00").toLocaleDateString("nb-NO",{day:"numeric",month:"long",year:"numeric"}):"";
 let h=`<span class="kicker">${esc(bygg||"Til alle beboere")}</span><h2>${title}</h2><p>${intro}</p>`;
 if(firma||dato)h+=`<p><b>${firma?esc(firma)+" ":"Skadedyrfirmaet "}kommer${dato?" "+dato:""}.</b> Gi tilgang til boligen din, eller avtal et annet tidspunkt.</p>`;
 h+=`<h3>Dette ber vi deg om</h3><ul>${dos.map(x=>`<li>${x}</li>`).join("")}</ul><h3>Dette må du ikke gjøre</h3><ul>${donts.map(x=>`<li>${x}</li>`).join("")}</ul>`;
 h+=`<div class="from"><b>Si fra til:</b> ${esc(kontakt||"styret")}<br>Hilsen ${esc(fra)}</div>`;
 out.innerHTML=h;
}
f.addEventListener("input",draw);f.addEventListener("change",draw);draw();
}</script>"""


TOOLS = {
 "skadedyrlogg": ("Logg for skadedyrkontroll i matbedrifter (utskrivbar)", "Gratis logg for internkontroll mot skadedyr i bakeri, restaurant og kantine: ukentlig sjekkliste og tabell for funn og tiltak. Skriv ut eller lagre som PDF.", _log_body()),
 "oppslag-til-beboere": ("Oppslag til beboere om skadedyr: mal for borettslag og sameie", "Lag et oppslag til oppgangen om mus, rotter, veggedyr, kakerlakker, skjeggkre eller faraomaur, med hva beboerne skal gjøre og ikke gjøre. Skriv ut eller lagre som PDF.", _notice_body()),
 "hvem-betaler": ("Hvem betaler for skadedyr? Leie, borettslag og sameie", "Svar på tre spørsmål og få hovedregelen for hvem som må ordne og betale for skadedyr: leietaker eller utleier, andelseier eller borettslag, seksjonseier eller sameie.", _who_body()),
 "tett-huset": ("Tett huset mot mus før vinteren: sjekkliste", "Interaktiv sjekkliste for å tette huset mot mus: gå runden ute og inne, kryss av for åpningene og få en handleliste før vinteren.", _check_body()),
 "fellekalkulator": ("Hvor mange musefeller trenger du? Fellekalkulator", "Regn ut hvor mange musefeller du trenger, hvor de skal stå, hvilket åte som virker og hvorfor musa noen ganger ikke går i fella.", _calc_body()),
}
