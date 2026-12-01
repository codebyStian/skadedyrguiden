"""Lager podkastlyd med Gemini 3.8 Flash TTS fra podcast/*.txt til site/assets/podcast/<navn>.mp3.
Krever GEMINI_API_KEY og ffmpeg. Hopper over episoder som finnes (FORCE=1 lager alle på nytt, ONLY=<filnavn> lager én).

Faste stemmer (byttes aldri, se docs/PODCAST.md):
  Kenneth = designet østnorsk stemme, Trond = Algenib, Marte = designet østnorsk kvinnestemme.
Designede stemmer (voice_...) lever i Google-prosjektet og har ett års levetid; må fornyes før de utløper.
Tagger som <breath>, <laugh> og <short pause> i manuset går til TTS og fjernes fra teksten på nettsiden.
"""
import base64, json, os, pathlib, re, subprocess, sys, tempfile, time, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site/assets/podcast"; OUT.mkdir(parents=True, exist_ok=True)
KEY = os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY mangler: legg den inn som repository secret")
MODEL = "gemini-3.8-flash-tts"  # låst modell, så stemmene holder seg like
VOICES = {
    "Kenneth": "voice_iypwq7qsqmw2",
    "Trond": "algenib",
    "Marte": "voice_ejwrwzcw95kx",
    "Jonas": "rasalgethi",  # bare for gamle episoder (1–8)
}
STYLE = "naturlig og avslappet norsk podkastsamtale mellom to kolleger som liker temaet, med naturlige pauser"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"


def post(body):
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
            with urllib.request.urlopen(req, timeout=300) as r:
                j = json.load(r)
            part = next(p for p in j["candidates"][0]["content"]["parts"] if "inlineData" in p)
            return base64.b64decode(part["inlineData"]["data"])
        except urllib.error.HTTPError as e:
            msg = e.read()[:300].decode(errors="replace")
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(15 * (attempt + 1)); continue
            raise RuntimeError(f"HTTP {e.code}: {msg}")


def pcm(audio):
    """WAV (RIFF) eller rå PCM -> rå 16-bit 24 kHz mono."""
    if audio[:4] != b"RIFF":
        return audio
    i = audio.find(b"data")
    return audio[i + 8:] if i > 0 else audio[44:]


def dialogue(rows):
    """To talere i én forespørsel (best flyt)."""
    speakers = sorted({n for n, _ in rows})
    body = {"contents": [{"role": "user", "parts": [{"text": t, "speech_metadata": {"speaker": n, "style": STYLE}} for n, t in rows]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": {
                "speakerVoiceConfigs": [{"speaker": s, "voiceConfig": {"voice": VOICES[s]}} for s in speakers]}}}}
    return pcm(post(body))


def line_by_line(rows):
    """Reserve: én replikk om gangen, satt sammen med korte pauser."""
    gap = b"\x00\x00" * 7200  # 0,3 s
    out = []
    for n, t in rows:
        body = {"contents": [{"role": "user", "parts": [{"text": t, "speech_metadata": {"style": STYLE}}]}],
                "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": VOICES[n]}}}}
        out.append(pcm(post(body)))
    return gap.join(out)


def main():
    only = os.environ.get("ONLY")
    for src in sorted((ROOT / "podcast").glob("*.txt")):
        if only and src.stem != only:
            continue
        mp3 = OUT / (src.stem + ".mp3")
        if mp3.exists() and not os.environ.get("FORCE") and not only:
            print("skip", src.stem); continue
        rows = [tuple(x.strip() for x in l.split(":", 1)) for l in src.read_text().splitlines()
                if l.strip() and not l.startswith("#")]
        unknown = {n for n, _ in rows} - VOICES.keys()
        if unknown:
            sys.exit(f"{src.name}: ukjent vert {unknown}; legg til stemme i VOICES")
        chunks = [rows[i:i + 10] for i in range(0, len(rows), 10)]
        parts = []
        for n, ch in enumerate(chunks):
            try:
                parts.append(dialogue(ch)); how = "dialog"
            except Exception as e:
                print(src.stem, "part", n, "dialog feilet, tar én og én replikk:", str(e)[:200])
                parts.append(line_by_line(ch)); how = "replikk for replikk"
            print(src.stem, "part", n, how, len(parts[-1]) // 48000, "s")
        with tempfile.TemporaryDirectory() as d:
            raw = pathlib.Path(d) / "all.pcm"
            raw.write_bytes((b"\x00\x00" * 9600).join(parts))  # 0,4 s mellom delene
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", str(raw),
                            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-codec:a", "libmp3lame", "-b:a", "96k", str(mp3)], check=True)
        print("ok", mp3.name, mp3.stat().st_size // 1024, "KB")


main()
