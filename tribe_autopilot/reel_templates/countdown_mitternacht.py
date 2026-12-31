"""Mitternachts-Countdown (31.12.2026, "HEUTE, 23:59. Wer steht neben dir?").

Zwei unbeschnittene 4:3-Community-Fotos uebereinander, dazwischen ein schwarzes Band mit
grosser goldener Ziffer und einer Zeile. Auf jeden Beat zaehlt die Ziffer herunter und
abwechselnd wechselt das obere oder untere Foto. Bei 0 Blitz, goldenes 2027 mit Konfetti.

  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=64.267 REEL_BEAT=0.4876 \
  python tribe_autopilot/reel_templates/countdown_mitternacht.py <ausgabe.mp4>
"""
import os
import random
import subprocess
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grad, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.4876"))
MUSIC = os.environ["REEL_MUSIC"]
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))
PH = 800                      # Hoehe je Foto, Band dazwischen = 320
HOOK_BEATS, END_BEATS = 4, 10
# Foto + vertikaler Ausschnitt; Start oben/unten, danach je Beat ein Wechsel (oben, unten, ...)
START = [("party-selfie-2.jpg", 0.5), ("gruppe-altstadt-fest.jpg", 0.5)]
SWAP = [("cafe-tisch-gruppe.jpg", 0.5), ("wandern-selfie-baum.jpg", 0.5), ("bar-selfie-zwei.jpg", 0.5),
        ("dinner-restaurant.jpg", 0.5), ("wandern-selfie-wald.jpg", 0.5), ("party-selfie-1.jpg", 0.5),
        ("anstossen-aperitif.jpg", 0.45), ("dinner-gruppe-bar.jpg", 0.5), ("club-drei-freunde.jpg", 0.5),
        ("party-rock-geste.jpg", 0.3)]
LINES = {10: ("Noch zehn", "Sekunden."), 7: ("Alle zählen", "laut mit."), 4: ("Keiner steht", "allein da.")}
END_PHOTO = "rooftop-gruppe.jpg"


def load(name):
    im = Image.open(os.path.join(TA, "images", name)).convert("RGB")
    if name.startswith("club-drei"):          # schwarze Raender oben/unten weg
        im = im.crop((0, 12, im.width, im.height - 12))
    return grade(im)


def main(out):
    f_line = font(INTER_BLACK, 78)
    f_h2 = font(INTER_BLACK, 76)
    f_e1 = font(INTER_BLACK, 68)
    f_e2, f_e3, f_box = font(INTER_REG, 42), font(INTER_BOLD, 46), font(INTER_BOLD, 40)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo = logo.resize((110, int(logo.height * 110 / logo.width)), Image.LANCZOS)
    top = grad(0, 330, 190, 0)
    pics = {n: (load(n), cy) for n, cy in START + SWAP + [(END_PHOTO, 0.5)]}
    t0, t1 = HOOK_BEATS * BEAT, (HOOK_BEATS + 10) * BEAT
    total = int((t1 + END_BEATS * BEAT) * FPS)
    dur = total / FPS
    rnd = random.Random(27)
    conf = [(rnd.uniform(0, W), rnd.uniform(-900, 0), rnd.uniform(330, 700), rnd.uniform(8, 20), rnd.uniform(0, 6),
             rnd.choice([GOLD, (255, 255, 255), (180, 120, 78)])) for _ in range(120)]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                          "-filter_complex", f"[1:a]loudnorm=I=-14:TP=-1.5,afade=t=out:st={dur - 1:.2f}:d=1[a]",
                          "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                          "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "medium", "-c:a", "aac",
                          "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], stdin=subprocess.PIPE)

    def photo(base, name, y, age, h=PH, z0=0.0):
        im, cy = pics[name]
        base.paste(cover(im, W, h, zoom=1.0 + z0 + 0.09 * (1 - ease(age / 0.22)) + 0.025 * min(age, 2), cy=cy), (0, y))

    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if t < t1:
            k = int((t - t0) / BEAT + 1e-6) if t >= t0 else -1   # 0..9 = Ziffer 10..1
            slot, since = [START[0][0], START[1][0]], [0.0, 0.0]
            for j in range(k + 1):
                slot[j % 2], since[j % 2] = SWAP[j][0], t0 + j * BEAT
            photo(base, slot[0], 0, t - since[0] + (0 if since[0] else .06))
            photo(base, slot[1], H - PH, t - since[1] + (0 if since[1] else .06))
            d = ImageDraw.Draw(base)
            d.rectangle((0, PH, W, PH + 5), fill=GOLD + (255,))
            d.rectangle((0, H - PH - 5, W, H - PH), fill=GOLD + (255,))
            if k < 0:
                s = 1 + 0.10 * (1 - ease(t / 0.25))
                text(d, (64, PH + 2 - int(20 * (s - 1))), "HEUTE, 23:59.", font(OSWALD, int(138 * s), 700), GOLD)
                text(d, (66, PH + 206), "Wer steht neben dir?", f_h2)
            else:
                v, n = (t - t0) - k * BEAT, 10 - k
                fn = font(OSWALD, int(330 * (1 + 0.28 * (1 - ease(v / 0.18)))), 700)
                b = d.textbbox((0, 0), str(n), font=fn)
                cx = 230
                d.text((cx - (b[0] + b[2]) / 2, H / 2 - (b[1] + b[3]) / 2), str(n), font=fn, fill=GOLD + (255,))
                l = LINES[max(q for q in LINES if q >= n and q - n < 3)] if n > 1 else ("Jetzt.",)
                y0 = H // 2 - 49 * len(l) - 4
                for q, s in enumerate(l):
                    text(d, (450, y0 + q * 96), s, f_line)
            base.alpha_composite(top)
            base.alpha_composite(logo, (56, 56))
        else:
            u = t - t1
            photo(base, END_PHOTO, 0, u)
            d = ImageDraw.Draw(base)
            d.rectangle((0, PH, W, PH + 5), fill=GOLD + (255,))
            fy = font(OSWALD, int(300 * (1 + 0.25 * (1 - ease(u / 0.25)))), 700)
            b = d.textbbox((0, 0), "2027", font=fy)
            d.text((64 - b[0], 985 - (b[1] + b[3]) / 2), "2027", font=fy, fill=GOLD + (255,))

            def a(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (64, 1145), "Nie wieder allein los.", f_e1, alpha=a(1))
            text(d, (64, 1245), "Neue Leute in Bielefeld & Münster. Kostenlos.", f_e2, alpha=a(2) * .9)
            text(d, (64, 1318), "Komm in die Community · Link in Bio", f_e3, alpha=a(2))
            al = a(3)
            if al > 0:
                d.rounded_rectangle((64, 1412, 1000, 1548), radius=24, outline=GOLD + (int(255 * al),), width=4)
                text(d, (96, 1428), "Schick das der Person, die um", f_box, alpha=al)
                text(d, (96, 1480), "Mitternacht neben dir steht.", f_box, alpha=al)
            for x, y, sp, sz, ph, c in conf:      # Konfetti nur ueber dem Foto und am Rand
                yy = y + 700 + sp * u
                if 0 < yy < PH - 10:
                    w_ = sz * abs(((u * 2 + ph) % 2) - 1) + 3
                    d.rectangle((x, yy, x + w_, yy + sz * 1.5), fill=c + (255,))
            base.alpha_composite(top)
            base.alpha_composite(logo, (56, 56))
            if u < 0.12:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(230 * (1 - u / 0.12)))))
        p.stdin.write(base.convert("RGB").tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1])
