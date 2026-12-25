"""Frische Musik pro Reel holen (Maik 04.12.2026: "nicht lokal laden, sondern immer
wieder neue Musik holen, passend zum Reel").

Quelle: Mixkit (Mixkit Stock Music Free License, Social Media erlaubt, keine Namensnennung).
Kein fester Vorrat im Repo: jeder Track wird fuer das Reel frisch geladen, gemessen
(Tempo, Beat-Phase, energiereichster Abschnitt) und nach dem Posten im Log vermerkt,
damit er nicht wiederkommt.

  python tribe_autopilot/musik_holen.py suche party energetic house   # Kandidaten (ungenutzt)
  python tribe_autopilot/musik_holen.py hol 1062 /pfad/track.mp3      # laden + messen -> JSON
  python tribe_autopilot/musik_holen.py verwendet 1062 T55-...        # nach dem Posten eintragen

Stile (Listen-Seiten auf mixkit.co/free-stock-music/<stil>/):
  Genres: house, hip-hop, electronic, dance, pop, funk, techno
  Stimmungen: mood/energetic, mood/party, mood/happy, mood/groovy, mood/romantic, mood/chill
"""
import json
import random
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

LOG = Path(__file__).resolve().parent / "data" / "musik_log.json"
UA = {"User-Agent": "Mozilla/5.0"}
ALIAS = {"energetic": "mood/energetic", "party": "mood/party", "happy": "mood/happy", "groovy": "mood/groovy",
         "romantic": "mood/romantic", "chill": "mood/chill"}


def log():
    return json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {"verwendet": {}}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def listing(style):
    path = ALIAS.get(style, style)
    out = {}
    for page in ("", "?page=2"):
        try:
            t = fetch(f"https://mixkit.co/free-stock-music/{path}/{page}")
        except Exception:
            continue
        for m in re.finditer(r'"name":"([^"]+)"(?:,"genre":"([^"]*)")?,"byArtist":"([^"]*)","duration":"PT(\d+)M(\d+)S",'
                             r'"url":"https://assets\.mixkit\.co/music/(\d+)/', t):
            out[m.group(6)] = {"id": m.group(6), "titel": m.group(1), "artist": m.group(3),
                               "dauer_s": int(m.group(4)) * 60 + int(m.group(5)), "stil": style}
        for i in set(re.findall(r"assets\.mixkit\.co/music/(\d+)/\1\.mp3", t)) - set(out):
            out[i] = {"id": i, "titel": "?", "stil": style}
    return out


def measure(path):
    sr = 22050
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    dur = len(a) / sr
    cs = np.concatenate(([0.0], np.cumsum(a.astype(np.float64) ** 2)))                     # running mean, fast
    rms = np.sqrt(np.maximum(0, cs[sr // 2:] - cs[:-(sr // 2)]) / (sr // 2))[:: sr // 4]   # 0,25-s-Raster
    win = 60                                                                                 # 15 s
    start = float(np.argmax([rms[j:j + win].mean() for j in range(max(1, len(rms) - win))]) * 0.25)
    seg = a[int(start * sr): int((start + 20) * sr)]
    hop = 256
    fr = np.lib.stride_tricks.sliding_window_view(seg, 1024)[::hop]
    spec = np.abs(np.fft.rfft(fr * np.hanning(1024), axis=1))
    flux = np.maximum(0, np.diff(np.log1p(spec), axis=0)).sum(1)
    flux -= flux.mean()
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    fps = sr / hop
    lags = np.arange(len(ac)) / fps
    m = (lags > 0.33) & (lags < 0.75)
    beat = float(lags[m][np.argmax(ac[m])])
    phase = max(np.arange(0, beat, 1 / fps),
                key=lambda o: sum(flux[int((o + k * beat) * fps)] for k in range(int(15 / beat)) if int((o + k * beat) * fps) < len(flux)))
    return {"dauer_s": round(dur, 1), "start_s": round(start + float(phase), 3), "beat_s": round(beat, 4),
            "bpm": round(60 / beat, 1), "hinweis": "start_s = energiereichster 15-s-Abschnitt, auf den ersten Beat gelegt"}


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "suche":
        used = set(log()["verwendet"])
        found = {}
        for s in args or ["mood/party", "house", "dance"]:
            found.update(listing(s))
        cand = [v for k, v in found.items() if k not in used]
        random.shuffle(cand)
        print(json.dumps(cand[:12], ensure_ascii=False, indent=1))
    elif cmd == "hol":
        tid, out = args
        urllib.request.urlretrieve(f"https://assets.mixkit.co/music/{tid}/{tid}.mp3", out)
        print(json.dumps({"id": tid, "datei": out, **measure(out)}, ensure_ascii=False))
    elif cmd == "verwendet":
        tid, post = args[:2]
        d = log()
        d["verwendet"][tid] = {"post": post, "quelle": f"https://assets.mixkit.co/music/{tid}/{tid}.mp3",
                               "lizenz": "Mixkit Stock Music Free License"}
        LOG.parent.mkdir(exist_ok=True)
        LOG.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
