"""Reel im Dinner-for-6-Design (schwarz, Inter Black, Oswald-Versalien, Gold #E2A77A).

Aufbau (12,6 s, 1080x1920, 30 fps):
  0,0-2,4  Gläser-Clip der Landingpage + Hook-Frage (Text ab Frame 0)
  2,4-4,8  "Dinner for 6" (6 in Gold), Unterzeile in Oswald
  4,8-8,4  vier echte Community-Fotos, je 0,9 s, Ken Burns, ein Wort pro Bild
  8,4-12,6 Info-Karte: Termin, Orte, Anmeldeschluss, Link in Bio

Aufruf: python tribe_autopilot/reel_templates/dinner_for_6.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TA = os.path.join(ROOT, "tribe_autopilot")
BD = os.path.join(ROOT, "docs", "blinddate")
W, H, FPS = 1080, 1920, 30
GOLD = (226, 167, 122)
WHITE = (255, 255, 255)
MUTED = (255, 255, 255, 140)
X0 = 72  # linker Rand

INTER_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
INTER_REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
OSWALD = os.path.join(TA, "fonts", "Oswald.ttf")


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def cover(img, w=W, h=H, zoom=1.0, cx=0.5, cy=0.5):
    iw, ih = img.size
    s = max(w / iw, h / ih) * zoom
    nw, nh = int(iw * s + 1), int(ih * s + 1)
    im = img.resize((nw, nh), Image.LANCZOS)
    x = int((nw - w) * cx)
    y = int((nh - h) * cy)
    return im.crop((x, y, x + w, y + h))


def grad(h0, h1, a0, a1):
    """Black vertical gradient overlay between rows h0..h1 (alpha a0->a1), solid a1 below."""
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        if y < h0:
            v = a0
        elif y > h1:
            v = a1
        else:
            v = a0 + (a1 - a0) * (y - h0) / (h1 - h0)
        g.putpixel((0, y), int(v))
    g = g.resize((W, H))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.putalpha(g)
    return layer


def text(d, xy, s, f, fill=WHITE, spacing=0, alpha=1.0):
    if alpha <= 0:
        return
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    if spacing:
        x, y = xy
        for ch in s:
            d.text((x, y), ch, font=f, fill=fill)
            x += d.textlength(ch, font=f) + spacing
    else:
        d.text(xy, s, font=f, fill=fill)


# --- Material -------------------------------------------------------------
def video_frames(path, n, start=0.0):
    tmp = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", path, "-vf",
                    f"fps={FPS},scale=1080:1920:flags=lanczos", "-frames:v", str(n),
                    os.path.join(tmp, "f%04d.png")], check=True)
    files = sorted(os.listdir(tmp))
    return [Image.open(os.path.join(tmp, f)).convert("RGB") for f in files]


def grade(img, bw=False):
    img = ImageEnhance.Color(img).enhance(0 if bw else 0.85)
    img = ImageEnhance.Contrast(img).enhance(1.1)
    return ImageEnhance.Brightness(img).enhance(0.95)


def main(out):
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    hero = video_frames(os.path.join(BD, "hero.mp4"), int(4.8 * FPS) + 2)
    while len(hero) < int(4.8 * FPS):
        hero += hero[::-1]
    photos = [("dinner-tischrunde-halle.jpg", "Kein Profil.", False, 0.5),
              ("bar-tisch-lachen.jpg", "Kein Chatten.", False, 0.45),
              ("dinner-restaurant.jpg", "Hinsetzen.", True, 0.5),
              ("bar-tischrunde-gross.jpg", "Und reden.", False, 0.5)]
    photos = [(grade(Image.open(os.path.join(TA, "images", p)).convert("RGB"), bw), w, cx)
              for p, w, bw, cx in photos]

    f_hook = font(INTER_BLACK, 112)
    f_big = font(INTER_BLACK, 220)
    f_cap = font(OSWALD, 62, 600)
    f_tag = font(OSWALD, 36, 600)
    f_word = font(INTER_BLACK, 124)
    f_date = font(OSWALD, 132, 600)
    f_uhr = font(OSWALD, 60, 600)
    f_body = font(INTER_REG, 44)
    f_bold = font(INTER_BOLD, 44)
    f_pill = font(OSWALD, 40, 600)
    f_script = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 46) \
        if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf") else f_body
    f_label = font(OSWALD, 30, 500)

    shade_top = grad(700, 1300, 40, 235)
    shade_photo = grad(900, 1500, 0, 210)

    total = int(12.6 * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        if t < 4.8:
            fr = hero[i]
            z = 1.0 + 0.04 * (t / 4.8)
            base = cover(fr, zoom=z, cy=0.35).convert("RGBA")
            base.alpha_composite(shade_top)
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo, (X0, 110))
            if t < 2.4:
                text(d, (X0, 1010), "BIELEFELD & MÜNSTER · SINGLES", f_tag, GOLD, spacing=6)
                lines = ["Keine Lust", "mehr auf", "Swipen?"]
                for k, ln in enumerate(lines):
                    a = 1.0  # ganze Frage ab Frame 0
                    text(d, (X0, 1075 + k * 128), ln, f_hook, alpha=a)
            else:
                u = t - 2.4
                text(d, (X0, 860), "BIELEFELD & MÜNSTER · SINGLES", f_tag, GOLD, spacing=6)
                a1 = ease(u / 0.3)
                off = int(40 * (1 - a1))
                text(d, (X0 - 8, 900 + off), "Dinner", f_big, alpha=a1)
                a2 = ease((u - 0.2) / 0.3)
                text(d, (X0 - 8, 1110 + int(40 * (1 - a2))), "for", f_big, alpha=a2)
                fw = d.textlength("for ", font=f_big)
                a3 = ease((u - 0.45) / 0.25)
                sc = 1.0 + 0.25 * (1 - a3)
                six = Image.new("RGBA", (260, 300), (0, 0, 0, 0))
                ImageDraw.Draw(six).text((0, 0), "6", font=f_big, fill=GOLD + (int(255 * a3),))
                six = six.resize((int(260 * sc), int(300 * sc)), Image.LANCZOS)
                base.alpha_composite(six, (int(X0 - 8 + fw), 1110 - int(30 * (sc - 1) * 4)))
                a4 = ease((u - 0.9) / 0.3)
                text(d, (X0, 1380), "3 FRAUEN. 3 MÄNNER.", f_cap, alpha=a4)
                text(d, (X0, 1452), "EIN TISCH. EIN ABEND.", f_cap, alpha=a4)
        elif t < 8.4:
            u = t - 4.8
            k = min(3, int(u / 0.9))
            p, word, cx = photos[k]
            lu = (u - k * 0.9) / 0.9
            base = cover(p, zoom=1.06 + 0.06 * lu, cx=cx, cy=0.45).convert("RGBA")
            base.alpha_composite(shade_photo)
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo, (X0, 110))
            text(d, (X0, 1240), "THE TRIBE · ECHTE ABENDE", f_label, GOLD, spacing=5)
            a = ease(lu / 0.18)
            text(d, (X0, 1290 + int(30 * (1 - a))), word, f_word, alpha=a)
            if lu < 0.08:  # kurzer Weissblitz als Schnitt
                flash = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lu / 0.08))))
                base.alpha_composite(flash)
        else:
            u = t - 8.4
            base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            # oben ein Streifen vom Glaeser-Clip
            strip = cover(hero[min(len(hero) - 1, int(u * FPS) % len(hero))], W, 620, cy=0.3).convert("RGBA")
            sh = Image.new("L", (1, 620))
            for y in range(620):
                sh.putpixel((0, y), int(255 * max(0, (y - 300) / 320)))
            sh = sh.resize((W, 620))
            dark = Image.new("RGBA", (W, 620), (0, 0, 0, 0))
            dark.putalpha(sh)
            strip.alpha_composite(dark)
            base.alpha_composite(strip, (0, 0))
            base.alpha_composite(logo, (X0, 110))
            d = ImageDraw.Draw(base)

            def fade(delay):
                return ease((u - delay) / 0.3)
            y = 560
            text(d, (X0 - 4, y), "Dinner for", font(INTER_BLACK, 118), alpha=fade(0))
            dw = d.textlength("Dinner for ", font=font(INTER_BLACK, 118))
            text(d, (X0 - 4 + dw, y), "6", font(INTER_BLACK, 118), GOLD, alpha=fade(0))
            a = fade(0.15)
            text(d, (X0, 730), "FR. 11.12.", f_date, alpha=a)
            uw = d.textlength("FR. 11.12. ", font=f_date)
            text(d, (X0 + uw, 790), "19 UHR", f_uhr, alpha=a)
            a = fade(0.35)
            text(d, (X0, 920), "Bielefeld", f_bold, alpha=a)
            text(d, (X0 + d.textlength("Bielefeld ", font=f_bold), 920), "· Fabel Foodbar", f_body, alpha=a)
            text(d, (X0, 984), "Münster", f_bold, alpha=a)
            text(d, (X0 + d.textlength("Münster ", font=f_bold), 984), "· Café Extrablatt am Aegidiimarkt", f_body, alpha=a)
            text(d, (X0, 1048), "Eintragen kostenlos", f_body, (255, 255, 255), alpha=a * 0.75)
            a = fade(0.55)
            if a > 0:
                pill = "ANMELDESCHLUSS: SO. 6.12., 18 UHR"
                pw = d.textlength(pill, font=f_pill) + 4 * len(pill)
                d.rounded_rectangle((X0, 1120, X0 + pw + 64, 1200), radius=40,
                                    outline=GOLD + (int(255 * a),), width=3)
                text(d, (X0 + 32, 1133), pill, f_pill, GOLD, spacing=4, alpha=a)
            a = fade(0.8)
            text(d, (X0, 1260), "Platz sichern: Link in Bio", font(INTER_BLACK, 64), alpha=a)
            text(d, (X0, 1345), "Schick das deiner Single-Freundin.", f_body, alpha=a * 0.8)
            text(d, (X0, 1420), "Real Life Memories", f_script, alpha=fade(1.0))
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.jpg"), quality=93)

    music = os.path.join(ROOT, "instagram_autopilot", "music", "follow-me-home.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.jpg"),
                    "-ss", "14.0", "-i", music, "-t", str(total / FPS),
                    "-filter_complex", f"[1:a]afade=t=out:st={total / FPS - 1.2}:d=1.2,volume=0.9[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                    "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "dinner-for-6.mp4"))
