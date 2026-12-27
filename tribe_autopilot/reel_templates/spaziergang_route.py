"""Spaziergang-Route (27.12.2026, "Der letzte Coffee Walk 2026").

Das Reel ist selbst der Spaziergang: grosse Foto-Karten mit echten Menschen haengen an einer
goldenen Route, die Kamera laeuft im Beat von Station zu Station, ein Kaffeebecher laeuft mit.
Oben Fortschrittsbalken (Story-Balken, T58). Am Ende zoomt die Kamera raus und zeigt den
ganzen Weg, darueber die Info-Karte. Querformat-Fotos bleiben Karten (nie Vollbild).

Aufruf: REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=.. REEL_BEAT=.. \
  python tribe_autopilot/reel_templates/spaziergang_route.py <ausgabe.mp4>
"""
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, font, grad, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.6037"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

# (Foto, Kartengroesse, Mitte in der Welt, Text, Beats, horizontaler Ausschnitt)
STOPS = [("wandern-selfie-wald.jpg", (980, 860), (900, 1100), "", 3, 0.5),
         ("cafe-tisch-gruppe.jpg", (960, 800), (2300, 1500), "Kaffee holen.", 2, 0.55),
         ("wandern-gruppe-ausblick.jpg", (920, 900), (2500, 3000), "Loslaufen.", 2, 0.5),
         ("wandern-selfie-baum.jpg", (980, 800), (1050, 3300), "Quatschen.", 2, 0.5),
         ("gruppe-altstadt-hoch.jpg", (920, 900), (900, 4800), "Neue Leute.", 2, 0.5)]
END_BEATS = 5
WW, WH = 3400, 6000
CAM_DY = 130  # Karte sitzt etwas ueber der Bildmitte, darunter steht der Text


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def route(u):
    """Catmull-Rom durch die Stationen, u = 0 .. n-1."""
    p = [s[2] for s in STOPS]
    p = [(p[0][0] - 700, p[0][1] - 500)] + p + [(p[-1][0] + 900, p[-1][1] + 700)]
    i = min(int(u), len(STOPS) - 2)
    t = u - i
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1))


def cup(size=230):
    s = 4
    im = Image.new("RGBA", (size * s, size * s))
    d = ImageDraw.Draw(im)
    n = size * s
    d.polygon([(n * .26, n * .24), (n * .74, n * .24), (n * .67, n * .94), (n * .33, n * .94)], fill=(250, 247, 242, 255))
    d.polygon([(n * .282, n * .44), (n * .718, n * .44), (n * .689, n * .73), (n * .311, n * .73)], fill=GOLD + (255,))
    d.rounded_rectangle((n * .21, n * .15, n * .79, n * .26), radius=n * .035, fill=(25, 25, 25, 255), outline=(250, 247, 242, 255), width=int(n * .012))
    d.rounded_rectangle((n * .29, n * .07, n * .71, n * .17), radius=n * .03, fill=(25, 25, 25, 255), outline=(250, 247, 242, 255), width=int(n * .012))
    return im.resize((size, size), Image.LANCZOS)


def build_world():
    im = Image.new("RGB", (WW, WH), (10, 10, 10))
    d = ImageDraw.Draw(im)
    for x in range(0, WW, 110):
        for y in range(0, WH, 110):
            d.ellipse((x, y, x + 5, y + 5), fill=(38, 35, 33))
    pts = [route(k / 200) for k in range(200 * (len(STOPS) - 1) + 1)]
    for a in pts[::1]:
        d.ellipse((a[0] - 13, a[1] - 13, a[0] + 13, a[1] + 13), fill=GOLD)
    for name, (w, h), (cx, cy), _, _, px in STOPS:
        ph = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"))
        ph = cover(ph, w, h, cx=px, cy=0.45).convert("RGB")
        m = Image.new("L", (w * 2, h * 2))
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=72, fill=255)
        x, y = cx - w // 2, cy - h // 2
        d.rounded_rectangle((x - 8, y - 8, x + w + 8, y + h + 8), radius=44, fill=GOLD)
        im.paste(ph, (x, y), m.resize((w, h), Image.LANCZOS))
    return im


T = [0.0]
for s in STOPS:
    T.append(T[-1] + s[4] * BEAT)
T_END = T[-1]
TOTAL = int((T_END + END_BEATS * BEAT) * FPS)
A = {}


def init():
    A["world"] = build_world()
    A["cup"] = cup()
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    A["ls"] = logo.resize((110, int(logo.height * 110 / logo.width)), Image.LANCZOS)
    A["lb"] = logo.resize((190, int(logo.height * 190 / logo.width)), Image.LANCZOS)
    A["shade"] = grad(1050, 1450, 0, 235)
    A["top"] = grad(0, 300, 215, 0)


def frame(i, tmp):
    t = i / FPS
    mv = 0.62 * BEAT  # Laufzeit zwischen zwei Stationen, Ankunft genau auf dem Beat
    k = max(j for j in range(len(STOPS)) if T[j] <= t + 1e-6) if t < T_END else len(STOPS) - 1
    u = float(k)
    if k < len(STOPS) - 1 and t > T[k + 1] - mv:
        u = k + smooth((t - (T[k + 1] - mv)) / mv)
    cx, cy = route(u)
    v = t - T[k]
    walk = 4 * (u - k) * (1 - (u - k))
    z = 1.06 - 0.05 * min(1, v / 0.5) - 0.20 * walk if t < T_END else 1.0
    if t < 0.5:
        z = 1.13 - 0.12 * smooth(t / 0.5)
    cy += CAM_DY + 5 * math.sin(2 * math.pi * t / BEAT)
    if t >= T_END:
        e = smooth((t - T_END) / (1.3 * BEAT))
        cx, cy, z = cx + (1700 - cx) * e, cy + (2950 - cy) * e, 1 + (0.315 - 1) * e
    bw, bh = W / z, H / z
    canvas = Image.new("RGB", (W, H), (10, 10, 10))
    x0, y0, x1, y1 = cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2
    bx = (max(0, x0), max(0, y0), min(WW, x1), min(WH, y1))
    dst = [round((bx[0] - x0) * z), round((bx[1] - y0) * z), round((bx[2] - x0) * z), round((bx[3] - y0) * z)]
    canvas.paste(A["world"].resize((dst[2] - dst[0], dst[3] - dst[1]), Image.LANCZOS, box=bx, reducing_gap=2.0), dst[:2])
    base = canvas.convert("RGBA")
    beat_p = abs(math.sin(math.pi * t / BEAT))
    if t < T_END:
        # Becher: an der Station rechts unten an der Karte, unterwegs auf der Route
        w, h = STOPS[k][1]
        w2, h2 = STOPS[min(k + 1, len(STOPS) - 1)][1]
        f = u - k
        ox = (w / 2 - 90) * (1 - f) + (w2 / 2 - 90) * f
        oy = (h / 2 - 130) * (1 - f) + (h2 / 2 - 130) * f
        c = A["cup"].rotate(8 * math.sin(math.pi * t / BEAT) + 14 * walk, Image.BICUBIC, expand=True)
        rx, ry = route(u)
        sx = (rx + ox - x0) * z - c.width / 2
        sy = (ry + oy - y0) * z - c.height / 2 - 26 * beat_p
        base.alpha_composite(A["shade"])
        base.alpha_composite(A["top"])
        base.alpha_composite(c, (int(max(0, min(W - c.width, sx))), int(max(0, min(H - c.height, sy)))))
        d = ImageDraw.Draw(base)
        n, gap = len(STOPS), 14
        bwid = (W - 140 - gap * (n - 1)) / n
        for j in range(n):
            x = 70 + j * (bwid + gap)
            d.rounded_rectangle((x, 130, x + bwid, 139), radius=4, fill=(85, 82, 80, 255))
            p = max(0, min(1, (t - T[j]) / (T[j + 1] - T[j])))
            if p > 0.02:
                d.rounded_rectangle((x, 130, x + bwid * p, 139), radius=4, fill=GOLD + (255,))
        base.alpha_composite(A["ls"], (70, 165))
        text(d, (200, 192), "THE TRIBE · HEUTE", font(OSWALD, 38, 600), spacing=4)
        if k == 0:
            a = 1 - smooth((u - k) * 3)
            text(d, (64, 1150), "HEUTE:", font(OSWALD, 170, 700), GOLD, alpha=a)
            text(d, (68, 1350), "der letzte", font(INTER_BLACK, 88), alpha=a)
            text(d, (68, 1448), "Coffee Walk 2026.", font(INTER_BLACK, 88), alpha=a)
        else:
            a = smooth(v / 0.10) * (1 - smooth((u - k) * 3) if k < n - 1 else 1)
            size = 190
            while d.textlength(STOPS[k][3].upper(), font=font(OSWALD, size, 700)) > W - 150:
                size -= 6
            text(d, (66, 1260 + int(40 * (1 - smooth(v / 0.14)))), STOPS[k][3].upper(), font(OSWALD, size, 700), alpha=a)
    else:
        q = (t - T_END) / BEAT
        base.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(205 * smooth((q - 0.9) / 0.6)))))
        d = ImageDraw.Draw(base)

        def fa(b):
            return smooth((q - b) / 0.4)
        a = fa(1.1)
        lb = A["lb"].copy()
        lb.putalpha(lb.getchannel("A").point(lambda x: int(x * a)))
        base.alpha_composite(lb, (64, 210))
        text(d, (66, 480), "HEUTE · SONNTAG", font(OSWALD, 64, 700), GOLD, alpha=a)
        text(d, (58, 570), "Coffee", font(INTER_BLACK, 164), alpha=a)
        text(d, (58, 745), "Walk.", font(INTER_BLACK, 164), alpha=a)
        text(d, (66, 960), "Zum letzten Mal in diesem Jahr.", font(INTER_BOLD, 48), alpha=fa(1.5))
        text(d, (66, 1030), "Bielefeld & Münster · kostenlos", font(INTER_REG, 44), alpha=fa(1.5) * .9)
        text(d, (66, 1130), "Treffpunkt: in der Community", font(INTER_BLACK, 56), alpha=fa(2))
        text(d, (66, 1204), "Link in Bio", font(INTER_BLACK, 56), GOLD, alpha=fa(2))
        a = fa(2.4)
        if a > 0:
            g = int(150 * a)
            d.rounded_rectangle((62, 1320, 1010, 1460), radius=26, outline=(g, g, g, 255), width=3)
        text(d, (98, 1363), "Schick das der Person, die mitläuft.", font(INTER_REG, 42), alpha=a)
    base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.jpg"), quality=98, subsampling=0)


def main(out):
    tmp = tempfile.mkdtemp()
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 1), initializer=init) as ex:
        list(ex.map(frame, range(TOTAL), [tmp] * TOTAL, chunksize=8))
    dur = TOTAL / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.jpg"),
                    "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                    "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1])
