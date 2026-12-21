"""Zoom-Tunnel durch echte Community-Fotos (21.12.2026, freier Montag, "Neu in der Stadt").

Neues Format (G2-Pool "Zoom durch Fotos / Foto im Foto"): Jedes Foto liegt als goldgerahmtes
Fenster im vorigen Foto. Die Kamera faehrt im Beat in das Fenster hinein, bis es den Bildschirm
fuellt, dann wartet darin schon das naechste Fenster. Look "duoton-gold-fenster": der Hintergrund
ist Duoton (Schwarz -> Gold-Creme), das Fenster zeigt das naechste Foto in Farbe; ist es gross,
blendet es selbst in Duoton ueber. Hook ab Frame 0: Uhrzeit (belegt vorn, G6) "19:04. MONTAG."
Nur Hochformat-Fotos, Fenster werden direkt aus der Quelle gerendert (kein Hochziehen kleiner
Pixel). Ende: Community-Karte + Sende-Kasten.

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=46.866 REEL_BEAT=0.5457 \
  python tribe_autopilot/reel_templates/zoom_tunnel.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grad, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5457"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

# (Foto, vertikaler Ausschnitt, Zeile, Beats, Fenster-Anker (x, y) relativ, Fenstergroesse)
ITEMS = [("kneipe-selfie-gruppe.jpg", 0.40, None, 4.0, (0.80, 0.24), 0.30),
         ("rooftop-vier.jpg", 0.40, "Ein Chat.", 2.5, (0.18, 0.26), 0.30),
         ("gitarre-live.jpg", 0.40, "Echte Leute.", 2.5, (0.82, 0.22), 0.30),
         ("anstossen-aperitif.jpg", 0.40, "Rausgehen.", 2.5, (0.20, 0.24), 0.30),
         ("dj-solo-sw.jpg", 0.35, "Jede Woche was los.", 2.5, (0.80, 0.26), 0.30),
         ("wandern-gruppe-ausblick.jpg", 0.40, "Allein kommen? Gerne.", 3.0, None, None)]
ZOOM_BEATS = 1.25
END_BEATS = 5
DARK = (14, 11, 9)
LIGHT = (250, 229, 204)


def duotone(img):
    g = ImageOps.autocontrast(img.convert("L"), cutoff=1)
    return ImageOps.colorize(g, DARK, LIGHT, mid=GOLD)


def load(name):
    im = Image.open(os.path.join(TA, "images", name)).convert("RGB")
    assert im.height > im.width, f"{name} ist kein Hochformat"
    return im


def zoomed(bg, ax, ay, z):
    """bg (W x H) um den Anker (ax, ay) mit Faktor z vergroessern."""
    x0, y0 = ax - ax / z, ay - ay / z
    return bg.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + W / z, y0 + H / z))


def main(out):
    f_tag = font(OSWALD, 36, 600)
    f_clock = font(OSWALD, 270, 700)
    f_day = font(OSWALD, 96, 700)
    f_hook = font(INTER_BLACK, 70)
    f_line = font(INTER_BLACK, 92)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 128)
    f_endb = font(INTER_BOLD, 46)
    f_end3 = font(INTER_REG, 42)
    f_cta = font(INTER_BLACK, 62)
    f_small = font(INTER_REG, 38)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    shade = grad(1050, 1700, 0, 200)
    top = grad(0, 260, 150, 0)

    src = [load(n) for n, *_ in ITEMS]
    col = [cover(im, W, H, cy=it[1]) for im, it in zip(src, ITEMS)]   # Farbe, Vollbild
    duo = [duotone(c) for c in col]                                     # Duoton, Vollbild

    starts, t = [], 0.0
    for it in ITEMS:
        starts.append(t)
        t += it[3] * BEAT
    t_list = t
    total = int((t_list + END_BEATS * BEAT) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        if t < t_list:
            k = max(j for j, s in enumerate(starts) if s <= t)
            v = t - starts[k]
            dur = ITEMS[k][3] * BEAT
            # Hintergrund: kommt farbig aus dem Fenster und wird in 0,4 s zu Duoton
            mix = 1.0 if k == 0 else ease(min(1.0, v / 0.4))
            bg = Image.blend(col[k], duo[k], mix) if mix < 1 else duo[k]
            anchor, s = ITEMS[k][4], ITEMS[k][5]
            if anchor:
                ax, ay = anchor[0] * W, anchor[1] * H
                tz = dur - ZOOM_BEATS * BEAT
                p = ease(max(0.0, (v - tz) / (ZOOM_BEATS * BEAT)))
                z = (1 / s) ** p                       # 1 -> 1/s, gleichmaessig im Gefuehl
                # leichtes Atmen vor dem Zoom
                z *= 1.0 + 0.025 * min(1.0, v / max(tz, 0.01))
                frame = zoomed(bg, ax, ay, z) if z > 1.0001 else bg.copy()
                frame = frame.convert("RGBA")
                # Fenster direkt aus der Quelle in Zielgroesse rendern
                cw, ch = W * s * z, H * s * z
                cx0, cy0 = ax + (ax * (1 - s) - ax) * z, ay + (ay * (1 - s) - ay) * z
                iw, ih = max(2, int(round(cw))), max(2, int(round(ch)))
                card = cover(src[k + 1], iw, ih, cy=ITEMS[k + 1][1]).convert("RGBA")
                r = int(28 * z * s / 0.30 * (1 - p) + 0.5)
                m = Image.new("L", (iw, ih), 0)
                ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), radius=r, fill=255)
                frame.paste(card, (int(round(cx0)), int(round(cy0))), m)
                bwid = max(0, int(round(6 * (1 - p))))
                if bwid:
                    ImageDraw.Draw(frame).rounded_rectangle(
                        (int(cx0) - bwid, int(cy0) - bwid, int(cx0 + cw) + bwid, int(cy0 + ch) + bwid),
                        radius=r + bwid, outline=GOLD + (255,), width=bwid)
                text_a = 1.0 - ease(max(0.0, (v - tz) / (0.35 * ZOOM_BEATS * BEAT)))
            else:
                frame = bg.convert("RGBA")
                text_a = 1.0
            frame.alpha_composite(shade)
            frame.alpha_composite(top)
            d = ImageDraw.Draw(frame)
            frame.alpha_composite(logo_s, (70, 70))
            text(d, (210, 96), "THE TRIBE · COMMUNITY", f_tag, spacing=4, alpha=0.9)
            if k == 0:
                text(d, (62, 1000), "19:04", f_clock, GOLD, alpha=text_a)
                text(d, (70, 1300), "MONTAG.", f_day, alpha=text_a)
                a2 = ease(max(0.0, (v - 2 * BEAT) / 0.2)) * text_a
                text(d, (70, 1440), "Du so: Diese Woche lern", f_hook, alpha=a2)
                text(d, (70, 1525), "ich endlich Leute kennen.", f_hook, alpha=a2)
            else:
                line = ITEMS[k][2]
                f = f_line
                while d.textlength(line, font=f) > W - 140:
                    f = font(INTER_BLACK, f.size - 6)
                a = ease(min(1.0, (v - 0.12) / 0.18)) * text_a if v > 0.12 else 0.0
                dy = int((1 - a) * 30)
                text(d, (70, 1420 + dy), line, f, alpha=a)
                n = len(ITEMS) - 1
                for j in range(n):
                    x = 72 + j * 64
                    d.rounded_rectangle((x, 1580, x + 46, 1588), radius=4,
                                        fill=GOLD + (255,) if j < k else (255, 255, 255, 70))
            if k > 0 and v < 0.06:
                frame.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - v / 0.06)))))
            base = frame
        else:
            u = t - t_list
            base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 400), "NEU IN DER STADT?", f_end1, GOLD, alpha=fa(0))
            text(d, (52, 480), "Komm einfach", f_end2, alpha=fa(0))
            text(d, (52, 650), "mit.", f_end2, alpha=fa(0.5))
            text(d, (62, 870), "Neue Leute kennenlernen, rausgehen.", f_endb, alpha=fa(1))
            text(d, (62, 935), "Bielefeld & Münster · kostenlos", f_end3, alpha=fa(1.5) * 0.85)
            text(d, (62, 1040), "Community · Link in Bio", f_cta, GOLD, alpha=fa(2))
            a = fa(3)
            box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(box).rounded_rectangle((62, 1180, 1018, 1330), radius=26,
                                                  outline=(255, 255, 255, int(120 * a)), width=3)
            base.alpha_composite(box)
            text(d, (100, 1226), "Schick das der Person, die auch neu ist.", f_small, alpha=a * 0.95)
            if u < 0.08:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - u / 0.08)))))
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.png"), compress_level=1)

    dur = total / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.png"),
                    "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                    "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "slow",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "zoom-tunnel-montag.mp4"))
