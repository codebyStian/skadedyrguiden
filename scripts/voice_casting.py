"""Stemmeprøve for Kryp.as-podkasten (Gemini 3.8 Flash TTS).

Lager korte norske prøveklipp med:
  1) norske stemmer fra Geminis utvidede stemmebibliotek (voices.list, nb/no/nn),
  2) designede stemmer (Voice design) for Trond (vestlandsk), Kenneth (østnorsk) og to kvinnelige verter,
  3) noen ferdige studiostemmer som reserve.
Resultat: casting/*.mp3 + casting/index.md + casting/voices_raw.json. Krever GEMINI_API_KEY og ffmpeg.
"""
import base64, json, os, pathlib, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

KEY = os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY mangler")
BASE = "https://generativelanguage.googleapis.com/v1beta"
MODEL = "gemini-3.8-flash-tts"
OUT = pathlib.Path("casting"); OUT.mkdir(exist_ok=True)
STYLE = "naturlig og avslappet, som i en ekte podkastsamtale mellom kolleger"

MALE = ("Ja, det er faraomauren. <breath> Den er opprinnelig tropisk, så her i landet lever den bare innendørs, "
        "der det er varmt, rundt varme rør og sluk. <short pause> Og rådet mitt er enkelt: ikke spray, bruk åte. "
        "<laugh> Musa på hytta, derimot. Hun har sikkert pyntet til jul allerede.")
FEMALE = ("Hei, og velkommen til Kryp og kunnskap. <breath> I dag snakker vi om desember. "
          "Jeg tok fram mandlene til julebaksten i går, og det var noe spinn i posen. <laugh> "
          "<short pause> Skal jeg være bekymret?")

DESIGNS = [
    ("trond", "male", "A Norwegian man in his mid-fifties from Western Norway (Vestlandet), speaking a natural, "
     "genuine Western Norwegian dialect. Serious and trustworthy pest-control expert with a dry sense of humour. "
     "Warm, slightly gravelly voice, relaxed natural podcast delivery with natural breathing."),
    ("kenneth", "male", "A Norwegian man aged fifty from Eastern Norway (Østlandet), speaking natural Eastern "
     "Norwegian. Calm, knowledgeable and trustworthy expert. Clear, steady and warm voice, natural relaxed "
     "podcast delivery with natural breathing."),
    ("kvinne-ost", "female", "A Norwegian woman in her late forties from Eastern Norway, speaking natural Eastern "
     "Norwegian. Warm, curious and friendly podcast host who laughs easily. Natural, relaxed delivery with "
     "natural breathing."),
    ("kvinne-midt", "female", "A Norwegian woman in her early forties from Trøndelag in Mid-Norway, speaking a "
     "natural Trøndelag dialect. Clear, warm and engaged podcast host who asks good follow-up questions. "
     "Natural, relaxed delivery with natural breathing."),
]
PREBUILT = {"male": ["Algenib", "Sadaltager", "Charon", "Schedar", "Iapetus", "Alnilam"],
            "female": ["Gacrux", "Sulafat", "Vindemiatrix", "Kore", "Erinome"]}

index = []


def call(method, path, body=None, params=None):
    url = f"{BASE}/{path}" + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read()[:400].decode(errors="replace")
            if e.code in (429, 500, 503) and attempt < 2:
                time.sleep(15 * (attempt + 1)); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")


def to_mp3(raw, name):
    tmp = OUT / f"{name}.raw"; tmp.write_bytes(raw)
    inp = ["-i", str(tmp)] if raw[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(tmp)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar", "44100", "-codec:a", "libmp3lame", "-b:a", "128k", str(OUT / f"{name}.mp3")], check=True)
    tmp.unlink()


def speak(voice, text, name, info):
    vc = {"voice": voice}
    body = {"contents": [{"role": "user", "parts": [{"text": text, "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": vc}}}
    try:
        j = call("POST", f"models/{MODEL}:generateContent", body)
        part = next(p for p in j["candidates"][0]["content"]["parts"] if "inlineData" in p)
        to_mp3(base64.b64decode(part["inlineData"]["data"]), name)
        index.append(f"| {name}.mp3 | `{voice}` | {info} |"); print("ok", name)
    except Exception as e:
        index.append(f"| {name} (FEILET) | `{voice}` | {info} — {str(e)[:150]} |"); print("FEIL", name, e)


def list_norwegian():
    found, raw = {}, []
    for lang in ["nb-NO", "no-NO", "nn-NO"]:
        token = None
        for _ in range(10):
            params = {"language_code": lang, "pageSize": 100}
            if token: params["pageToken"] = token
            try:
                j = call("GET", "voices", params=params)
            except Exception as e:
                print("list", lang, e); break
            raw.append({"lang": lang, "resp": j})
            for v in j.get("voices", []):
                vid = v.get("id") or v.get("name", "").split("/")[-1]
                if vid: found[vid] = v
            token = j.get("nextPageToken")
            if not token: break
    # Bredt søk uten filter: plukk alt som ser norsk ut
    token = None
    for _ in range(30):
        params = {"pageSize": 100}
        if token: params["pageToken"] = token
        try:
            j = call("GET", "voices", params=params)
        except Exception as e:
            raw.append({"unfiltered_error": str(e)}); break
        raw.append({"lang": "alle", "count": len(j.get("voices", [])), "first": j.get("voices", [])[:3]})
        for v in j.get("voices", []):
            t = json.dumps(v, ensure_ascii=False).lower()
            if any(k in t for k in ('"nb', '"no-', '"nn', 'norw', 'norsk', 'norge')):
                vid = v.get("id") or v.get("name", "").split("/")[-1]
                if vid: found[vid] = v
        token = j.get("nextPageToken")
        if not token: break
    (OUT / "voices_raw.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1))
    return found


def cleanup_old_designs():
    try:
        j = call("GET", "voices", params={"type": "prompted", "pageSize": 100})
        for v in j.get("voices", []):
            if str(v.get("display_name", "")).startswith("Kryp "):
                vid = v.get("id") or v.get("name", "").split("/")[-1]
                call("DELETE", f"voices/{vid}"); print("slettet gammel", vid)
    except Exception as e:
        print("opprydding", e)


def gender_of(v):
    g = str(v.get("gender", "")).lower()
    return "female" if "fem" in g else "male" if "male" in g else "ukjent"


def main():
    cleanup_old_designs()
    # 1) Utvidet bibliotek, norske stemmer
    lib = list_norwegian()
    print("norske bibliotekstemmer:", len(lib))
    for i, (vid, v) in enumerate(list(lib.items())[:30]):
        g = gender_of(v)
        info = " · ".join(str(v.get(k)) for k in ("display_name", "gender", "accent", "language_code",
                                                    "region_code", "description") if v.get(k))
        if g in ("male", "ukjent"): speak(vid, MALE, f"bibliotek-{i:02}-mann", info)
        if g in ("female", "ukjent"): speak(vid, FEMALE, f"bibliotek-{i:02}-kvinne", info)
    # 2) Designede stemmer, to forsøk per rolle
    for role, gender, prompt in DESIGNS:
        for n in (1, 2):
            try:
                j = call("POST", "voices", {"store": True, "voice": {
                    "model": MODEL, "type": "prompted", "display_name": f"Kryp {role} {n}", "gender": gender,
                    "language_code": "nb-NO", "prompted": {"input": prompt}}})
                vid = j.get("id") or j.get("name", "").split("/")[-1]
                speak(vid, MALE if gender == "male" else FEMALE, f"design-{role}-{n}", f"designet: {role}")
            except Exception as e:
                index.append(f"| design-{role}-{n} (FEILET) | – | {str(e)[:200]} |"); print("FEIL design", role, e)
    # 3) Ferdige studiostemmer som reserve
    for g, names in PREBUILT.items():
        for v in names:
            speak(v, MALE if g == "male" else FEMALE, f"ferdig-{v.lower()}", f"ferdig studiostemme ({g})")
    (OUT / "index.md").write_text("| Fil | Stemme-ID | Info |\n|---|---|---|\n" + "\n".join(index) + "\n")


main()
