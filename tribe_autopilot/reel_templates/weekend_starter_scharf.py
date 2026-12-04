"""Weekend-Starter-Reel, scharfe Fassung (04.12.2026).

Problem der ersten Fassung: die Weekend-Starter-Fotos sind nur ~900-1125 px breit
und quer. Vollbild 1080x1920 hiess 2,2-2,6-fach hochskalieren -> unscharf.
Hier sitzen die Fotos als vollbreites Fenster (1080 px, ~Originalgroesse) auf
Schwarz, Text darunter. Jeder Frame wird direkt aus dem Original skaliert,
Kodierung mit hoher Bitrate (Instagram komprimiert ohnehin nach).

Aufbau (12,6 s, 1080x1920, 30 fps):
  0,0-2,4  Weekend-Starter-Foto im Fenster + Hook (ab Frame 0)
  2,4-4,8  gleiches Foto, Titel "Weekend Starter"
  4,8-8,4  vier Community-Fotos, je 0,9 s, ein Wort, Blitz-Schnitt
  8,4-12,6 Info-Karte

Aufruf: python tribe_autopilot/reel_templates/weekend_starter_scharf.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import (BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, ROOT, TA, W, X0,
                          ease, font, grade, text)

WIN_Y, WIN_H = 330, 900          # Foto-Fenster: volle Breite, y 330..1230
TXT_Y = 1285                     # Text unter dem Fenster (sichere Zone endet bei 1536)


def load(name, bw=False):
    img = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw)
    return img


def window(img, zoom=1.0, cx=0.5, cy=0.5):
    """Crop the photo straight from the original into a W x WIN_H window (no double resampling)."""
    iw, ih = img.size
    s = max(W / iw, WIN_H / ih) * zoom
    cw, ch = W / s, WIN_H / s
    x = (iw - cw) * cx
    y = (ih - ch) * cy
    out = img.resize((W, WIN_H), Image.LANCZOS, box=(x, y, x + cw, y + ch))
    return out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))


def fit(d, s, path, size, maxw):
    f = font(path, size)
    while d.textlength(s, font=f) > maxw:
        size -= 4
        f = font(path, size)
    return f


def main(out):
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    hero = load("weekend-starter-tisch.jpg")
    photos = [(load("bar-tisch-lachen.jpg"), "Ankommen.", 0.45),
              (load("bar-tischrunde-gross.jpg"), "Connecten.", 0.5),
              (load("bar-tisch-gespraech.jpg", bw=True), "Feiern.", 0.55),
              (load("bar-selfie-zwei.jpg"), "Wiederkommen.", 0.5)]

    probe = ImageDraw.Draw(Image.new("RGB", (W, 10)))
    maxw = W - 2 * X0
    f_hook = fit(probe, "Noch nichts vor?", INTER_BLACK, 120, maxw)
    f_title = fit(probe, "Weekend Starter", INTER_BLACK, 140, maxw)
    f_cap = font(OSWALD, 50, 600)
    f_tag = font(OSWALD, 34, 600)
    f_label = font(OSWALD, 30, 500)
    f_date = font(OSWALD, 132, 600)
    f_body = font(INTER_REG, 44)
    f_bold = font(INTER_BOLD, 44)
    f_pill = font(OSWALD, 40, 600)
    f_end = fit(probe, "Weekend Starter", INTER_BLACK, 110, maxw)
    f_cta = font(INTER_BLACK, 64)
    tag = "JEDEN FREITAG · THE TRIBE"

    total = int(12.6 * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < 8.4:
            base.alpha_composite(logo, (X0, 110))
        if t < 4.8:
            base.paste(window(hero, zoom=1.0 + 0.06 * ease(t / 4.8), cx=0.55, cy=0.4), (0, WIN_Y))
            text(d, (X0, WIN_Y - 62), tag, f_tag, GOLD, spacing=6)
            if t < 2.4:
                text(d, (X0, TXT_Y), "Freitag.", f_hook)
                text(d, (X0, TXT_Y + 130), "Noch nichts vor?", f_hook)
            else:
                u = t - 2.4
                a1 = ease(u / 0.3)
                wx = d.textlength("Weekend ", font=f_title)
                text(d, (X0 - 4, TXT_Y + int(30 * (1 - a1))), "Weekend", f_title, alpha=a1)
                a2 = ease((u - 0.2) / 0.3)
                text(d, (X0 - 4 + wx, TXT_Y + int(30 * (1 - a2))), "Starter", f_title, GOLD, alpha=a2)
                a3 = ease((u - 0.6) / 0.3)
                text(d, (X0, TXT_Y + 175), "NEUE LEUTE. RAUSGEHEN.", f_cap, alpha=a3)
                text(d, (X0, TXT_Y + 238), "STARTE MIT THE TRIBE INS WOCHENENDE.", f_cap, alpha=a3)
                if u < 0.08:
                    base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - u / 0.08)))))
        elif t < 8.4:
            u = t - 4.8
            k = min(3, int(u / 0.9))
            p, word, cx = photos[k]
            lu = (u - k * 0.9) / 0.9
            base.paste(window(p, zoom=1.0 + 0.04 * lu, cx=cx, cy=0.45), (0, WIN_Y))
            text(d, (X0, WIN_Y - 62), "THE TRIBE · WEEKEND STARTER", f_label, GOLD, spacing=5)
            a = ease(lu / 0.18)
            text(d, (X0, TXT_Y + 20 + int(30 * (1 - a))), word, fit(d, word, INTER_BLACK, 150, maxw), alpha=a)
            if lu < 0.08:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lu / 0.08)))))
        else:
            u = t - 8.4
            strip = window(hero, zoom=1.0 + 0.03 * u / 4.2, cx=0.55, cy=0.45).crop((0, 140, W, 760))
            sh = Image.new("L", (1, 620))
            for y in range(620):
                sh.putpixel((0, y), int(255 * max(0, (y - 280) / 340)))
            dark = Image.new("RGBA", (W, 620), (0, 0, 0, 0))
            dark.putalpha(sh.resize((W, 620)))
            strip = strip.convert("RGBA")
            strip.alpha_composite(dark)
            base.alpha_composite(strip, (0, 0))
            base.alpha_composite(logo, (X0, 110))

            def fade(delay):
                return ease((u - delay) / 0.3)
            a = fade(0)
            text(d, (X0 - 4, 560), "Weekend", f_end, alpha=a)
            text(d, (X0 - 4 + d.textlength("Weekend ", font=f_end), 560), "Starter", f_end, GOLD, alpha=a)
            text(d, (X0, 730), "JEDEN FREITAG", f_date, alpha=fade(0.15))
            a = fade(0.35)
            text(d, (X0, 920), "Bielefeld & Münster", f_bold, alpha=a)
            text(d, (X0, 984), "wechselnde Orte in der Innenstadt", f_body, alpha=a)
            text(d, (X0, 1048), "kostenlos · du zahlst nur deinen Verzehr", f_body, alpha=a * 0.75)
            a = fade(0.55)
            if a > 0:
                pill = "ORT & UHRZEIT IN DER COMMUNITY"
                pw = d.textlength(pill, font=f_pill) + 4 * len(pill)
                d.rounded_rectangle((X0, 1120, X0 + pw + 64, 1200), radius=40, outline=GOLD + (int(255 * a),), width=3)
                text(d, (X0 + 32, 1133), pill, f_pill, GOLD, spacing=4, alpha=a)
            a = fade(0.8)
            text(d, (X0, 1260), "Community: Link in Bio", f_cta, alpha=a)
            text(d, (X0, 1345), "Schick das der Person, die mitkommt.", f_body, alpha=a * 0.8)
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.png"), compress_level=1)

    music = os.path.join(ROOT, "instagram_autopilot", "music", "one-more-dance.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.png"),
                    "-ss", "9.0", "-i", music, "-t", str(total / FPS),
                    "-filter_complex", f"[1:a]afade=t=out:st={total / FPS - 1.2}:d=1.2,volume=0.9[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "slow", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "weekend-starter-scharf.mp4"))
