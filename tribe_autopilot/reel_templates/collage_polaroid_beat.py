"""Collage -> Polaroid-Beatschnitt im neuen Tribe-Look (04.12.2026).

Nach Maiks eigenen Lieblings-Reels (250 Mitglieder / Collage-Polaroid, siehe
tribe_autopilot/footage/referenz/): Collage baut sich Kachel fuer Kachel auf,
grosser Text darueber; dann Sofortbild-Rahmen mit Herz auf dem unscharfen,
abgedunkelten Foto dahinter; Schnitt exakt auf jeden Beat; ruhiges Ende mit CTA.
Fotos werden im Rahmen hoechstens leicht skaliert -> scharf.

Zeitachse in Beats (Mixkit "Party", 136 BPM, 0,441 s):
  Beat  0-7   Collage + Hook (ab Frame 0), Zeilen poppen auf den Beat
  Beat  7-10  Hero-Polaroid "Weekend Starter"
  Beat 10-10+N  N Polaroids, ein Foto pro Beat
  danach 9 Beats End-Polaroid mit Infos + CTA

Aufruf: python tribe_autopilot/reel_templates/collage_polaroid_beat.py <ausgabe.mp4>
"""
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, ROOT, TA, W, BD, ease, font, grade

BEAT = float(os.environ.get("REEL_BEAT", "0.441"))  # aus musik_holen.py (beat_s)
MUSIC = (os.environ.get("REEL_MUSIC", ""), float(os.environ.get("REEL_MUSIC_START", "0")))  # per musik_holen.py frisch geladen
HEART = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
PAPER = (244, 242, 237)

COLLAGE = ["bar-tisch-lachen.jpg", "party-selfie-1.jpg", "rooftop-vier.jpg", "kneipe-selfie-gruppe.jpg",
           "bar-tischrunde-gross.jpg", "anstossen-aperitif.jpg", "party-rock-geste.jpg", "club-drei-freunde.jpg",
           "dinner-restaurant.jpg", "gitarre-live.jpg", "bar-selfie-zwei.jpg", "gruppe-altstadt-fest.jpg",
           "dj-solo-sw.jpg", "party-selfie-2.jpg", "rooftop-gruppe.jpg"]
HERO = "party-rock-geste.jpg"
SEQ = [("party-selfie-1.jpg", False), ("club-drei-freunde.jpg", False), ("anstossen-aperitif.jpg", False),
       ("kneipe-selfie-gruppe.jpg", False), ("dj-solo-sw.jpg", True), ("rooftop-vier.jpg", False),
       ("party-selfie-2.jpg", False), ("bar-happy-hour-selfie.jpg", False), ("gruppe-altstadt-fest.jpg", False),
       ("dj-pult-gruppe.jpg", True), ("bar-selfie-zwei.jpg", False), ("rooftop-gruppe.jpg", False),
       ("bar-tisch-lachen.jpg", False), ("gitarre-live.jpg", False)]
END = "rooftop-gruppe.jpg"
N = len(SEQ)

PW, PH = 800, 880                  # Foto im Rahmen
FW, FH = PW + 56, PH + 200         # Rahmen
FX, FY = (W - FW) // 2, 300


def load(name, bw=False):
    return grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw)


def cover(img, w, h, zoom=1.0, cx=0.5, cy=0.45):
    iw, ih = img.size
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    x, y = (iw - cw) * cx, (ih - ch) * cy
    return img.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def blurbg(img):
    small = cover(img, W // 8, H // 8, 1.1).filter(ImageFilter.GaussianBlur(4))
    return ImageEnhance.Brightness(small.resize((W, H), Image.BICUBIC)).enhance(0.42)


def polaroid(img, heart_font, dark=0.0):
    ph = cover(img, PW, PH).filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=2))
    if dark:
        ph = ImageEnhance.Brightness(ph).enhance(1 - dark)
    fr = Image.new("RGB", (FW, FH), PAPER)
    fr.paste(ph, (28, 28))
    ImageDraw.Draw(fr).text((FW - 46, FH - 86), "♡", font=heart_font, fill=(110, 105, 100), anchor="mm")
    return fr


def shadow_text(base, xy, s, f, fill=(255, 255, 255), alpha=1.0, anchor="mm", spacing=0):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if spacing:
        tw = sum(d.textlength(c, font=f) + spacing for c in s) - spacing
        x = xy[0] - tw / 2 if anchor[0] == "m" else xy[0]
        for c in s:
            d.text((x + 3, xy[1] + 3), c, font=f, fill=(0, 0, 0, int(170 * alpha)), anchor="l" + anchor[1])
            d.text((x, xy[1]), c, font=f, fill=tuple(fill[:3]) + (int(255 * alpha),), anchor="l" + anchor[1])
            x += d.textlength(c, font=f) + spacing
    else:
        d.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=(0, 0, 0, int(170 * alpha)), anchor=anchor)
        d.text(xy, s, font=f, fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor)
    base.alpha_composite(layer)


def fit(s, path, size, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = font(path, size)
    while d.textlength(s, font=f) > maxw:
        size -= 4
        f = font(path, size)
    return f


def pop(u, dur=0.12):
    """Scale pop on a cut: 1.06 -> 1.0."""
    return 1.0 + 0.06 * (1 - ease(u / dur))


def main(out):
    random.seed(7)
    heart = font(HEART, 54)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo = logo.resize((180, int(logo.height * 180 / logo.width)), Image.LANCZOS)

    imgs = {n: load(n) for n in set(COLLAGE + [HERO, END])}
    seq = [(load(n, bw), n) for n, bw in SEQ]

    # Collage: 3 x 5 Kacheln, Reihenfolge des Aufbaus zufaellig, 6 von Anfang an da
    cw, ch = W // 3, H // 5
    tiles = [ImageEnhance.Brightness(cover(imgs[n], cw - 6, ch - 6)).enhance(0.5) for n in COLLAGE]
    order = list(range(15))
    random.shuffle(order)

    f_tag = font(OSWALD, 38, 600)
    f_big = fit("Noch nichts vor?", INTER_BLACK, 150, W - 120)
    f_line = font(OSWALD, 92, 700)
    f_pol = fit("Weekend Starter", INTER_BLACK, 96, PW - 60)
    f_pol_s = font(OSWALD, 44, 600)
    f_end_t = fit("Weekend Starter", INTER_BLACK, 92, PW - 60)
    f_end_d = font(OSWALD, 96, 700)
    f_end_b = font(INTER_BOLD, 40)
    f_end_r = font(INTER_REG, 36)
    f_pill = font(OSWALD, 34, 600)
    f_cta = font(INTER_BLACK, 62)
    f_send = font(INTER_REG, 40)

    bg_hero, pol_hero = blurbg(imgs[HERO]), imgs[HERO]
    bgs = [blurbg(im) for im, _ in seq]
    bg_end = blurbg(imgs[END])

    total = int((19 + N) * BEAT * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        b = t / BEAT
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        if b < 7:
            shown = 10 + int(t * FPS / 2)                    # +1 Kachel alle 2 Frames
            swap = int(b) if b >= 3 else -1                  # ab Beat 3 wechseln Kacheln im Takt
            for k in range(min(15, shown)):
                slot = order[k]
                src = tiles[(slot + (swap * 4 if swap >= 0 and slot % 4 == swap % 4 else 0)) % 15]
                base.paste(src, ((slot % 3) * cw + 3, (slot // 3) * ch + 3))
            shadow_text(base, (W // 2, 560), "WEEKEND STARTER · JEDEN FREITAG", f_tag, GOLD, spacing=5)
            if b < 3:
                shadow_text(base, (W // 2, 790), "Freitag.", f_big)
                shadow_text(base, (W // 2, 960), "Noch nichts vor?", f_big)
            else:
                for k, line in enumerate(["NEUE LEUTE.", "CONNECTEN.", "RAUSGEHEN.", "FEIERN."]):
                    u = b - 3 - k
                    if u >= 0:
                        a = ease(u / 0.25)
                        col = GOLD if k == 3 else (255, 255, 255)
                        shadow_text(base, (W // 2, 720 + k * 120 + int(20 * (1 - a))), line, f_line, col, a)
            if b >= 6.85:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * ease((b - 6.85) / 0.15)))))
        elif b < 10:
            u = t - 7 * BEAT
            base.paste(bg_hero, (0, 0))
            pol = polaroid(pol_hero, heart, dark=0.0)
            d = ImageDraw.Draw(pol)
            g = Image.new("L", (1, PH))
            for y in range(PH):
                g.putpixel((0, y), int(210 * max(0, (y - PH * 0.45) / (PH * 0.55))))
            shade = Image.new("RGB", (PW, PH), (0, 0, 0))
            pol.paste(shade, (28, 28), g.resize((PW, PH)))
            pl = pol.convert("RGBA")
            a1, a2 = ease(u / 0.2), ease((u - BEAT) / 0.2)
            shadow_text(pl, (FW // 2, PH - 130), "Weekend", f_pol, alpha=a1)
            shadow_text(pl, (FW // 2, PH - 30), "Starter", f_pol, GOLD, alpha=a1)
            shadow_text(pl, (FW // 2, PH + 110), "", f_pol_s)
            s = pop(u)
            pl = pl.resize((int(FW * s), int(FH * s)), Image.LANCZOS) if s > 1.001 else pl
            base.alpha_composite(pl, ((W - pl.width) // 2, FY - (pl.height - FH) // 2))
            shadow_text(base, (W // 2, FY + FH + 70), "STARTE MIT THE TRIBE INS WOCHENENDE", f_tag, GOLD, alpha=a2, spacing=4)
            if u < 0.1:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - u / 0.1)))))
        elif b < 10 + N:
            k = int(b - 10)
            u = t - (10 + k) * BEAT
            img, _ = seq[k]
            base.paste(bgs[k], (0, 0))
            pl = polaroid(img, heart).convert("RGBA")
            s = pop(u)
            if s > 1.001:
                pl = pl.resize((int(FW * s), int(FH * s)), Image.LANCZOS)
            base.alpha_composite(pl, ((W - pl.width) // 2, FY - (pl.height - FH) // 2))
            base.alpha_composite(logo, (W - 180 - 60, 120))
            if u < 0.05:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - u / 0.05)))))
        else:
            u = t - (10 + N) * BEAT
            base.paste(bg_end, (0, 0))
            pol = polaroid(imgs[END], heart, dark=0.72).convert("RGBA")
            cx = FW // 2

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            shadow_text(pol, (cx, 150), "Weekend", f_end_t, alpha=fa(0))
            shadow_text(pol, (cx, 250), "Starter", f_end_t, GOLD, alpha=fa(0))
            shadow_text(pol, (cx, 335), "Starte mit The Tribe ins Wochenende.", f_end_r, alpha=fa(1))
            shadow_text(pol, (cx, 440), "JEDEN FREITAG", f_end_d, alpha=fa(1))
            shadow_text(pol, (cx, 545), "Bielefeld & Münster", f_end_b, alpha=fa(2))
            shadow_text(pol, (cx, 597), "neue Leute · rausgehen · feiern", f_end_r, alpha=fa(2) * 0.85)
            a = fa(3)
            if a > 0:
                d = ImageDraw.Draw(pol)
                pill = "ORT & UHRZEIT IN DER COMMUNITY"
                pw = d.textlength(pill, font=f_pill) + 3 * len(pill) + 60
                d.rounded_rectangle((cx - pw / 2, 680, cx + pw / 2, 750), radius=35,
                                    outline=GOLD + (int(255 * a),), width=3)
                shadow_text(pol, (cx, 715), pill, f_pill, GOLD, alpha=a, spacing=3)
            if u < 0.1:
                s = pop(u)
            base.alpha_composite(pol, (FX, FY))
            base.alpha_composite(logo, (W - 180 - 60, 120))
            shadow_text(base, (W // 2, FY + FH + 80), "Community: Link in Bio", f_cta, alpha=fa(4))
            shadow_text(base, (W // 2, FY + FH + 150), "Schick das der Person, die mitkommt.", f_send, alpha=fa(4) * 0.85)
            if u < 0.08:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - u / 0.08)))))
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.png"), compress_level=1)

    track, start = MUSIC
    dur = total / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.png"),
                    "-ss", f"{start:.3f}", "-i", track,
                    "-t", f"{dur:.3f}", "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "slow",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "weekend-starter-polaroid.mp4"))
