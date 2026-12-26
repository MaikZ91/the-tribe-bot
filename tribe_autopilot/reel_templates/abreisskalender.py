"""Abreisskalender (26.12.2026, Coffee-Walk-Vorschau).

Ein Kalender mit echten Community-Fotos: im Beat reissen die Blaetter ab (24 Essen. / 25 Mehr
essen. / 26 Reste essen.), darunter kommt das goldene Blatt mit dem Termin. Danach Beat-Cut
und Info-Karte. Querfotos liegen im Blatt (1080x850), nie hochgezogen.

Aufruf: REEL_MUSIC=... REEL_MUSIC_START=... REEL_BEAT=... python abreisskalender.py <out.mp4> [t,t,... = nur Standbilder]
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
PH = 850                        # photo height inside a sheet
TOP = 240                       # binding strip
# (Tag, Wochentag, Zeile, Foto, cx, Beats, Gold-Blatt)
SHEETS = [("24", "DONNERSTAG", "Essen.", "dinner-restaurant.jpg", 0.45, 4, False),
          ("25", "FREITAG", "Mehr essen.", "dinner-tischrunde-halle.jpg", 0.5, 3, False),
          ("26", "SAMSTAG", "Reste essen.", "cafe-tisch-gruppe.jpg", 0.85, 3, False),
          ("27", "SONNTAG", "Endlich raus.", "wandern-selfie-wald.jpg", 0.5, 4, True),
          ("27", "COFFEE WALK", "Kaffee holen.", "wandern-selfie-baum.jpg", 0.45, 2, True),
          ("27", "COFFEE WALK", "Laufen.", "gruppe-altstadt-hoch.jpg", 0.5, 2, True),
          ("27", "COFFEE WALK", "Neue Leute.", "wandern-gruppe-ausblick.jpg", 0.5, 2, True)]
CY = {"dinner-tischrunde-halle.jpg": 0.85, "gruppe-altstadt-hoch.jpg": 0.6, "wandern-gruppe-ausblick.jpg": 0.62}
END_BEATS = 7
TEAR = 0.34                     # seconds a sheet needs to come off
STARTS, _t = [], 0.0
for _s in SHEETS:
    STARTS.append(_t)
    _t += _s[5] * BEAT
T_END = _t
DUR = T_END + END_BEATS * BEAT
_c = {}


def init():
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    _c["logo"] = logo.resize((110, int(logo.height * 110 / logo.width)), Image.LANCZOS)
    _c["logo_b"] = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    _c["ph"] = [grade(Image.open(os.path.join(TA, "images", s[3])).convert("RGB")) for s in SHEETS]


def sheet(k, v):
    day, week, line, name, cx, beats, gold = SHEETS[k]
    zoom = 1.0 + 0.05 * v / (beats * BEAT) + 0.05 * (1 - ease(v / 0.2))
    bg = GOLD if gold else (244, 241, 234)
    im = Image.new("RGBA", (W, H - TOP), bg + (255,))
    im.paste(cover(_c["ph"][k], W, PH, zoom=zoom, cx=cx, cy=CY.get(name, 0.5)), (0, 0))
    d = ImageDraw.Draw(im)
    text(d, (66, PH - 20), day, font(OSWALD, 330, 700), INK)
    text(d, (440, PH + 78), week, font(OSWALD, 74, 600), INK, spacing=3)
    text(d, (440, PH + 175), "DEZEMBER", font(OSWALD, 74, 600), INK, spacing=3, alpha=0.55)
    f = font(INTER_BLACK, 128)
    while d.textlength(line, font=f) > W - 140:
        f = font(INTER_BLACK, f.size - 4)
    text(d, (68, PH + 385), line, f, INK)
    return im


def calendar(t):
    k = max(j for j, s in enumerate(STARTS) if s <= t)
    v = t - STARTS[k]
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    base.paste(sheet(k, v), (0, TOP))
    # previous sheet comes off: drops, swings and leaves the frame
    if 0 < k <= 3 and v < TEAR:
        p = (v / TEAR) ** 1.6
        old = sheet(k - 1, SHEETS[k - 1][5] * BEAT)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, int(120 * (1 - p))))
        base.alpha_composite(sh)
        lay = Image.new("RGBA", (W + 600, H + 600), (0, 0, 0, 0))
        lay.paste(old, (300, 300 + TOP))
        rot = lay.rotate((-1 if k % 2 else 1) * 26 * p, center=(300 + (W if k % 2 else 0), 300 + TOP), resample=Image.BICUBIC)
        off = int(p * 2100)
        base.alpha_composite(rot.crop((300, max(0, 300 - off), 300 + W, max(0, 300 - off) + H))
                             if off <= 300 else _shift(rot, off))
    elif k > 3 and v < 0.07:
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - v / 0.07)))))
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, W, TOP), fill=(0, 0, 0, 255))
    for x in range(90, W, 180):
        d.rounded_rectangle((x - 9, TOP - 34, x + 9, TOP + 30), radius=9, fill=(190, 190, 190, 255))
    base.alpha_composite(_c["logo"], (60, 116))
    text(d, (190, 130), "DEIN KALENDER GERADE" if k < 3 else "MORGEN BEI THE TRIBE", font(OSWALD, 46, 600), GOLD if k > 2 else (255, 255, 255), spacing=3)
    return base


def _shift(rot, off):
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(rot.crop((300, 0, 300 + W, H + 600)), (0, off - 300))
    return out


def end(u):
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(base)
    base.alpha_composite(_c["logo_b"], (60, 130))

    def fa(b):
        return ease((u - b * BEAT) / 0.25)
    text(d, (62, 400), "MORGEN · SONNTAG, 27.12.", font(OSWALD, 60, 600), GOLD, alpha=1)
    text(d, (52, 480), "Coffee", font(INTER_BLACK, 190), alpha=1)
    text(d, (52, 680), "Walk.", font(INTER_BLACK, 190), alpha=1)
    text(d, (62, 930), "Du musst niemanden kennen.", font(INTER_BOLD, 54), alpha=fa(0.5))
    text(d, (62, 1010), "Kostenlos. Treffpunkt in der Community.", font(INTER_REG, 44), alpha=fa(0.5) * 0.85)
    text(d, (62, 1110), "Link in Bio", font(INTER_BLACK, 66), GOLD, alpha=fa(1.5))
    g = int(120 * fa(2.5))
    if g:
        d.rounded_rectangle((62, 1250, 1018, 1400), radius=26, outline=(g, g, g, 255), width=3)
    text(d, (100, 1296), "Schick das deiner Couch-Begleitung.", font(INTER_REG, 40), alpha=fa(2.5) * 0.95)
    if u < 0.08:
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - u / 0.08)))))
    return base


def frame(a):
    t, path = a
    (calendar(t) if t < T_END else end(t - T_END)).convert("RGB").save(path, compress_level=1)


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
