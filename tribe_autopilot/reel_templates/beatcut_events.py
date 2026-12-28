"""Beat-Cut im Vollbild mit echten Events (28.12.2026, Silvester).

Belegt (G6): Beat-Cut mit echten Menschen im Vollbild. Neu: jede Szene traegt ein konkretes,
beim Veranstalter geprueftes Event (Uhrzeit gross in Gold, Ort, eine Zeile). Hook = die Frage,
die jeder kennt, mit Antwort "Aehm ..." auf den Beat. Fotos sind Community-Fotos, nicht von den
Partys -- das steht klein im Bild.

Aufruf: REEL_MUSIC, REEL_MUSIC_START, REEL_BEAT wie beatcut_sw_heute.py; "still 0.2 3 ..." = Kontaktbogen.
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grad, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.476"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

HOOK = ("dinner-tischrunde-halle.jpg", 0.75)
HOOK_BEATS, SHOW, END_BEATS = 5, 4, 7
# (Foto, vertikaler Ausschnitt, Uhrzeit, Ort, Zeile)
ITEMS = [("party-rock-geste.jpg", 0.25, "21:00", "Lokschuppen", "80er, 90er, 2000er & Charts"),
         ("gitarre-live.jpg", 0.40, "22:00", "Forum", "Silvestika"),
         ("dj-solo-sw.jpg", 0.40, "22:30", "Sam’s", "Silvester Rave · Hard Techno"),
         ("rooftop-vier.jpg", 0.60, "23:00", "Café Europa", "Cafe Silvesterparty")]
END_PHOTO = "club-drei-freunde.jpg"


def load(name):
    return grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"))


F = dict(tag=font(OSWALD, 36, 600), hook=font(INTER_BLACK, 112), aehm=font(OSWALD, 250, 700), time=font(OSWALD, 290, 700),
         place=font(INTER_BLACK, 116), line=font(INTER_BOLD, 50), foto=font(INTER_REG, 30), end1=font(OSWALD, 56, 600),
         end2=font(INTER_BLACK, 118), endb=font(INTER_BOLD, 46), cta=font(INTER_BLACK, 62), small=font(INTER_REG, 40))
LOGO = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
LOGO_S = LOGO.resize((120, int(LOGO.height * 120 / LOGO.width)), Image.LANCZOS)
SHADE, TOP = grad(780, 1400, 0, 215), grad(0, 300, 170, 0)
PH = [load(n) for n, *_ in ITEMS]
PH[3] = ImageEnhance.Brightness(PH[3]).enhance(0.68)
HK = load(HOOK[0])
_e = load(END_PHOTO)
EP = _e.resize((W, int(_e.height * W / _e.width)), Image.LANCZOS)
T_HOOK, T_LIST = HOOK_BEATS * BEAT, (HOOK_BEATS + SHOW * len(ITEMS)) * BEAT
TOTAL = int((T_LIST + END_BEATS * BEAT) * FPS)


def flash(base, v, amount=150, length=0.08):
    if v < length:
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(amount * (1 - v / length)))))


def header(base, d):
    base.alpha_composite(LOGO_S, (70, 200))
    text(d, (210, 226), "THE TRIBE · SILVESTER 2026", F["tag"], spacing=4, alpha=0.92)


def frame(t):
    if t < T_HOOK:
        base = cover(HK, W, H, zoom=1.03 + 0.09 * t / T_HOOK, cy=HOOK[1]).convert("RGBA")
        base.alpha_composite(SHADE)
        base.alpha_composite(TOP)
        d = ImageDraw.Draw(base)
        header(base, d)
        text(d, (66, 1000), "„Und, was machst", F["hook"].font_variant(size=102))
        text(d, (66, 1112), "du Silvester?“", F["hook"].font_variant(size=102))
        a = ease((t - 2 * BEAT) / 0.12)
        text(d, (60, 1205 + int((1 - a) * 50)), "ÄHM …", F["aehm"], GOLD, alpha=a)
        return base.convert("RGB")
    if t < T_LIST:
        k = int((t - T_HOOK) / (SHOW * BEAT) + 1e-6)
        photo, cy, tm, place, line = ITEMS[k]
        v = t - T_HOOK - k * SHOW * BEAT
        second = v >= 2 * BEAT
        w = v - 2 * BEAT if second else v
        zoom = (1.12 if second else 1.0) + 0.09 * (1 - ease(w / 0.16)) + 0.02 * v
        if photo == "rooftop-vier.jpg":   # day photo: closer on the people, darker
            zoom *= 1.22
        base = cover(PH[k], W, H, zoom=zoom, cy=cy).convert("RGBA")
        base.alpha_composite(SHADE)
        base.alpha_composite(TOP)
        d = ImageDraw.Draw(base)
        header(base, d)
        dy = int((1 - ease(v / 0.10)) * 45)
        text(d, (62, 860 + dy), tm, F["time"], GOLD)
        text(d, (66, 1215 + dy), place, F["place"])
        text(d, (70, 1360 + dy), line, F["line"])
        text(d, (70, 1436), "Bielefeld · Do 31.12. · Foto: unsere Community", F["foto"], alpha=0.75)
        for j in range(len(ITEMS)):
            d.rounded_rectangle((72 + j * 100, 1496, 72 + j * 100 + 82, 1504), radius=4, fill=(255, 255, 255, 255) if j <= k else (95, 95, 95, 255))
        flash(base, v)
        return base.convert("RGB")
    u = t - T_LIST
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    z = 1.0 + 0.012 * u
    base.paste(cover(EP, W, EP.height, zoom=z), (0, 170))
    fade = np.zeros((H, W), np.uint8)
    fade[170 + EP.height - 260:170 + EP.height] = np.linspace(0, 255, 260).astype(np.uint8)[:, None]
    fade[170:290] = np.linspace(200, 0, 120).astype(np.uint8)[:, None]
    blk = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    blk.putalpha(Image.fromarray(fade))
    base.alpha_composite(blk)
    d = ImageDraw.Draw(base)
    header(base, d)

    def fa(b):
        return ease((u - b * BEAT) / 0.22)
    text(d, (64, 850), "PLAN STEHT.", F["end1"], GOLD, alpha=1)
    text(d, (58, 925), "Und wer", F["end2"], alpha=1)
    text(d, (58, 1055), "kommt mit?", F["end2"], alpha=fa(1))
    text(d, (64, 1215), "Leute zum Mitgehen: in der Community.", F["endb"].font_variant(size=44), alpha=fa(2))
    text(d, (64, 1285), "Kostenlos · Link in Bio", F["cta"], alpha=fa(2))
    a = fa(3.5)
    g = int(130 * a)
    if g:
        d.rounded_rectangle((62, 1395, 960, 1505), radius=26, outline=(g, g, g, 255), width=3)
    text(d, (100, 1425), "Schick das deiner „Ähm …“-Person.", F["small"], alpha=a * 0.95)
    flash(base, u, 200)
    return base.convert("RGB")


def main(out):
    dur = TOTAL / FPS
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                          "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]", "-map", "0:v", "-map", "[a]",
                          "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "14", "-maxrate", "16M", "-bufsize", "32M",
                          "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(TOTAL):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out, round(dur, 2))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "still":
        ims = [frame(float(x)).resize((432, 768), Image.LANCZOS) for x in sys.argv[3:]]
        s = Image.new("RGB", (436 * len(ims), 768))
        for i, im in enumerate(ims):
            s.paste(im, (436 * i, 0))
        s.save(sys.argv[2])
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "silvester-beatcut-events.mp4"))
