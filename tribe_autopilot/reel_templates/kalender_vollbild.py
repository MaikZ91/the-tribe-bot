"""Kalenderblatt ueber Vollbild-Foto (02.01.2027, Coffee-Walk-Vorschau).

Countdown-Humor wie T74, aber das Foto fuellt das ganze Bild. Unten haengt ein Kalenderblatt, das im
Beat abreisst (1 Ausschlafen. / 2 Reste essen. / 3 Endlich raus.), danach Beat-Cut mit goldenem Blatt.
Nur Hochformat-Fotos.

Aufruf: REEL_MUSIC=... REEL_MUSIC_START=... REEL_BEAT=... python kalender_vollbild.py <out.mp4> [t,t,... = nur Standbilder]
"""
import os
import subprocess
import sys
import tempfile
from multiprocessing import Pool

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))
INK = (12, 12, 12)
PAPER = (244, 241, 234)
SX, SY, SW, SH = 70, 1110, 860, 480     # sheet, clear of the right-hand and bottom Instagram UI
# (Tag, Wochentag, Zeile, Foto, cx, Beats, Gold-Blatt)
S = [("1", "FREITAG", "Ausschlafen.", "anstossen-aperitif.jpg", 0.5, 3, False),
     ("2", "SAMSTAG", "Reste essen.", "dinner-tischrunde-halle.jpg", 0.5, 2, False),
     ("3", "SONNTAG", "Endlich raus.", "wandern-gruppe-ausblick.jpg", 0.5, 3, True),
     ("3", "SONNTAG", "Laufen.", "gruppe-altstadt-hoch.jpg", 0.5, 1.5, True),
     ("3", "SONNTAG", "Quatschen.", "rooftop-vier.jpg", 0.5, 1.5, True),
     ("3", "SONNTAG", "Neue Leute.", "party-rock-geste.jpg", 0.5, 1.5, True)]
END_BEATS = 6
TEAR = 0.4
STARTS, _t = [], 0.0
for _s in S:
    STARTS.append(_t)
    _t += _s[5] * BEAT
T_END = _t
DUR = T_END + END_BEATS * BEAT
_c = {}


def init():
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    _c["logo"] = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    _c["logo_b"] = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    _c["ph"] = [grade(Image.open(os.path.join(TA, "images", s[3])).convert("RGB")) for s in S]
    m = Image.new("L", (1, H), 0)
    for y in range(H):
        m.putpixel((0, y), int(150 * max(0, 1 - y / 520)) if y < 520 else int(120 * max(0, (y - 1000) / 920)))
    _c["shade"] = m.resize((W, H))


def sheet(k):
    day, week, line, _, _, _, gold = S[k]
    im = Image.new("RGBA", (SW, SH), (GOLD if gold else PAPER) + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, SW, 44), fill=INK + (255,))
    for x in range(70, SW, 120):
        d.ellipse((x - 9, 13, x + 9, 31), fill=(200, 200, 200, 255))
    text(d, (52, 40), day, font(OSWALD, 210, 700), INK)
    text(d, (230, 92), week, font(OSWALD, 66, 600), INK, spacing=3)
    text(d, (230, 172), "JANUAR", font(OSWALD, 66, 600), (128, 92, 66) if gold else (120, 118, 114), spacing=3)
    f = font(INTER_BLACK, 118)
    while d.textlength(line, font=f) > SW - 96:
        f = font(INTER_BLACK, f.size - 3)
    text(d, (50, 318), line, f, INK)
    return im


def scene(t):
    k = max(j for j, s in enumerate(STARTS) if s <= t)
    v = t - STARTS[k]
    zoom = 1.0 + 0.05 * v / (S[k][5] * BEAT) + 0.06 * (1 - ease(v / 0.2))
    base = cover(_c["ph"][k], W, H, zoom=zoom, cx=S[k][4], cy=0.5).convert("RGBA")
    base.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (0, 0), _c["shade"])
    d = ImageDraw.Draw(base)
    base.alpha_composite(_c["logo"], (62, 150))
    head, f = ("DEIN JAHR BIS JETZT:" if k < 2 else "SONNTAGS BEI THE TRIBE:"), font(OSWALD, 72, 700)
    wid = int(d.textlength(head, font=f)) + 2 * len(head) + 56
    d.rectangle((62, 285, 62 + wid, 395), fill=(0, 0, 0, 255))
    text(d, (88, 290), head, f, (255, 255, 255) if k < 2 else GOLD, spacing=2)
    d.rectangle((SX + 12, SY + 14, SX + SW + 12, SY + SH + 14), fill=(0, 0, 0, 255))
    base.alpha_composite(sheet(k), (SX, SY))
    if 0 < k <= 2 and v < TEAR:            # old sheet tears off and falls
        p = (v / TEAR) ** 1.5
        pad = 420
        lay = Image.new("RGBA", (SW + 2 * pad, SH + 2 * pad), (0, 0, 0, 0))
        lay.paste(sheet(k - 1), (pad, pad))
        rot = lay.rotate(-34 * p if k % 2 else 34 * p, center=(pad + (SW if k % 2 else 0), pad), resample=Image.BICUBIC)
        full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        full.paste(rot, (SX - pad, SY - pad + int(p * 1100)))
        base.alpha_composite(full)
    if k and v < 0.07:
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(130 * (1 - v / 0.07)))))
    return base


def end(u):
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(base)
    base.alpha_composite(_c["logo_b"], (60, 130))

    def fa(b):
        return ease((u - b * BEAT) / 0.25)
    text(d, (62, 400), "SONNTAGS IST", font(OSWALD, 76, 600), GOLD, spacing=3)
    text(d, (52, 490), "Coffee", font(INTER_BLACK, 190))
    text(d, (52, 690), "Walk.", font(INTER_BLACK, 190))
    text(d, (62, 940), "Du musst niemanden kennen.", font(INTER_BOLD, 54), alpha=fa(0.5))
    text(d, (62, 1020), "Kostenlos. Infos in der Community.", font(INTER_REG, 46), alpha=fa(0.5) * 0.85)
    text(d, (62, 1120), "Link in Bio", font(INTER_BLACK, 70), GOLD, alpha=fa(1.5))
    g = int(120 * fa(2.5))
    if g:
        d.rounded_rectangle((62, 1260, 960, 1410), radius=26, outline=(g, g, g, 255), width=3)
    text(d, (100, 1306), "Schick das deiner Couch-Begleitung.", font(INTER_REG, 44), alpha=fa(2.5) * 0.95)
    if u < 0.08:
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - u / 0.08)))))
    return base


def frame(a):
    t, path = a
    (scene(t) if t < T_END else end(t - T_END)).convert("RGB").save(path, compress_level=1)


def main(out, stills=None):
    if stills:
        jobs = [(t, f"{out}_{i}.png") for i, t in enumerate(stills)]
    else:
        tmp = tempfile.mkdtemp()
        jobs = [(i / FPS, os.path.join(tmp, f"f{i:04d}.png")) for i in range(int(DUR * FPS))]
    with Pool(min(4, os.cpu_count()), init) as p:
        p.map(frame, jobs, chunksize=4)
    if stills:
        return
    dur = len(jobs) / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.png"),
                    "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                    "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "14", "-maxrate", "16M",
                    "-bufsize", "32M", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1], [float(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None)
