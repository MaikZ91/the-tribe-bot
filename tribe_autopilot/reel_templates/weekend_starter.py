"""Weekend-Starter-Reel im neuen Tribe-Look (wie die Dinner-for-6-Seite):
schwarz, Inter Black, Oswald-Versalien, Gold #E2A77A. Nur echte Community-Fotos.

Aufbau (12,6 s, 1080x1920, 30 fps):
  0,0-2,4  Weekend-Starter-Foto mit Zoom + Hook-Frage (ab Frame 0)
  2,4-4,8  Titel "Weekend Starter", Unterzeile in Oswald
  4,8-8,4  vier Community-Fotos, je 0,9 s, ein Wort pro Bild, Blitz-Schnitt
  8,4-12,6 Info-Karte: jeden Freitag, Bielefeld & Muenster, kostenlos, Link in Bio

Aufruf: python tribe_autopilot/reel_templates/weekend_starter.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import (BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, ROOT, TA, W, X0,
                          cover, ease, font, grad, grade, text)


def load(name, bw=False):
    from PIL import Image as _I
    return grade(_I.open(os.path.join(TA, "images", name)).convert("RGB"), bw)


def main(out):
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    hero = load("weekend-starter-tisch.jpg")
    photos = [(load("bar-tisch-lachen.jpg"), "Ankommen.", 0.45),
              (load("bar-tischrunde-gross.jpg"), "Connecten.", 0.5),
              (load("bar-tisch-gespraech.jpg", bw=True), "Feiern.", 0.55),
              (load("bar-selfie-zwei.jpg"), "Wiederkommen.", 0.5)]

    f_hook = font(INTER_BLACK, 112)
    f_big = font(INTER_BLACK, 190)
    f_cap = font(OSWALD, 62, 600)
    f_tag = font(OSWALD, 36, 600)
    f_word = font(INTER_BLACK, 124)
    f_date = font(OSWALD, 132, 600)
    f_body = font(INTER_REG, 44)
    f_bold = font(INTER_BOLD, 44)
    f_pill = font(OSWALD, 40, 600)
    f_label = font(OSWALD, 30, 500)
    f_end = font(INTER_BLACK, 104)
    f_cta = font(INTER_BLACK, 64)

    shade_top = grad(700, 1300, 40, 235)
    shade_photo = grad(900, 1500, 0, 210)
    tag = "BIELEFELD & MÜNSTER · JEDEN FREITAG"

    total = int(12.6 * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        if t < 4.8:
            base = cover(hero, zoom=1.18 - 0.12 * ease(t / 4.8), cx=0.55, cy=0.4).convert("RGBA")
            base.alpha_composite(shade_top)
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo, (X0, 110))
            if t < 2.4:
                text(d, (X0, 1010), tag, f_tag, GOLD, spacing=6)
                for k, ln in enumerate(["Freitag.", "Noch nichts", "vor?"]):
                    text(d, (X0, 1075 + k * 128), ln, f_hook)
            else:
                u = t - 2.4
                if u < 0.08:
                    base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - u / 0.08)))))
                text(d, (X0, 860), tag, f_tag, GOLD, spacing=6)
                a1 = ease(u / 0.3)
                text(d, (X0 - 8, 900 + int(40 * (1 - a1))), "Weekend", f_big, alpha=a1)
                a2 = ease((u - 0.2) / 0.3)
                text(d, (X0 - 8, 1090 + int(40 * (1 - a2))), "Starter", f_big, GOLD, alpha=a2)
                a4 = ease((u - 0.7) / 0.3)
                text(d, (X0, 1350), "NEUE LEUTE. RAUSGEHEN.", f_cap, alpha=a4)
                text(d, (X0, 1422), "STARTE MIT THE TRIBE INS WOCHENENDE.", f_cap, alpha=a4)
        elif t < 8.4:
            u = t - 4.8
            k = min(3, int(u / 0.9))
            p, word, cx = photos[k]
            lu = (u - k * 0.9) / 0.9
            base = cover(p, zoom=1.06 + 0.06 * lu, cx=cx, cy=0.45).convert("RGBA")
            base.alpha_composite(shade_photo)
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo, (X0, 110))
            text(d, (X0, 1240), "THE TRIBE · WEEKEND STARTER", f_label, GOLD, spacing=5)
            a = ease(lu / 0.18)
            fw = f_word
            while d.textlength(word, font=fw) > W - 2 * X0:
                fw = font(INTER_BLACK, fw.size - 6)
            text(d, (X0, 1290 + int(30 * (1 - a))), word, fw, alpha=a)
            if lu < 0.08:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lu / 0.08)))))
        else:
            u = t - 8.4
            base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            strip = cover(hero, W, 620, zoom=1.0 + 0.03 * u / 4.2, cx=0.55, cy=0.45).convert("RGBA")
            sh = Image.new("L", (1, 620))
            for y in range(620):
                sh.putpixel((0, y), int(255 * max(0, (y - 280) / 340)))
            dark = Image.new("RGBA", (W, 620), (0, 0, 0, 0))
            dark.putalpha(sh.resize((W, 620)))
            strip.alpha_composite(dark)
            base.alpha_composite(strip, (0, 0))
            base.alpha_composite(logo, (X0, 110))
            d = ImageDraw.Draw(base)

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
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.jpg"), quality=93)

    music = os.path.join(ROOT, "instagram_autopilot", "music", "one-more-dance.mp3")
    start = "9.0"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.jpg"),
                    "-ss", start, "-i", music, "-t", str(total / FPS),
                    "-filter_complex", f"[1:a]afade=t=out:st={total / FPS - 1.2}:d=1.2,volume=0.9[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                    "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "weekend-starter.mp4"))
