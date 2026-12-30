"""Vorsatz-Liste (30.12.2026): zwei Vorsaetze werden im Beat durchgestrichen, der dritte bleibt.

Oben laeuft das Community-Foto ueber die volle Breite, unten waechst die Liste. Danach
Beat-Cut im Vollbild (nur Hochformat-Fotos) und Endkarte mit Sende-Grund.
Aufruf: REEL_MUSIC, REEL_MUSIC_START, REEL_BEAT setzen, dann python vorsatz_liste.py <out.mp4>.
"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grad, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))
PH = 1000  # Hoehe des Fotos ueber der Liste

# (Foto, vertikaler Ausschnitt, Vorsatz, Kommentar, haelt?, Beats)
ROWS = [("party-rock-geste.jpg", 0.30, "Mehr Sport.", "Hält bis 9. Januar.", False, 5),
        ("kneipe-selfie-gruppe.jpg", 1.0, "Weniger Handy.", "Hält bis 0:01 Uhr.", False, 4),
        ("rooftop-gruppe.jpg", 0.50, "Öfter rausgehen.", "Den halten wir zusammen.", True, 4)]
CUTS = [("gitarre-live.jpg", 0.40, "MUSIK."), ("rooftop-vier.jpg", 0.60, "SONNE."),
        ("anstossen-aperitif.jpg", 0.40, "DRINKS."), ("dinner-tischrunde-halle.jpg", 0.60, "NEUE LEUTE.")]
END_BEATS = 7
T_ROWS = sum(r[5] for r in ROWS) * BEAT
T_CUTS = T_ROWS + (len(CUTS) + 1) * BEAT  # letztes Bild zwei Beats
TOTAL = int((T_CUTS + END_BEATS * BEAT) * FPS)


def flash(base, v, strength=150):
    if v < 0.07:
        base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(strength * (1 - v / 0.07)))))


def render(job):
    idx, tmp = job
    pics = {n: grade(Image.open(os.path.join(TA, "images", n)).convert("RGB"), bw=False)
            for n in {r[0] for r in ROWS} | {c[0] for c in CUTS}}
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    f_head, f_tag = font(OSWALD, 150, 700), font(OSWALD, 36, 600)
    f_row, f_note, f_word = font(INTER_BLACK, 84), font(INTER_BOLD, 42), font(OSWALD, 210, 700)
    top, shade = grad(0, 260, 150, 0), grad(900, 1500, 0, 190)
    for i in idx:
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < T_ROWS:
            k, s = 0, 0.0
            while t >= s + ROWS[k][5] * BEAT:
                s += ROWS[k][5] * BEAT
                k += 1
            v, name, cy = t - s, ROWS[k][0], ROWS[k][1]
            zoom = 1.0 + 0.09 * (1 - ease(v / 0.2)) * (k > 0) + 0.018 * v
            base.paste(cover(pics[name], W, PH, zoom=zoom, cy=cy).convert("RGB"), (0, 0))
            fade = Image.new("L", (1, 420))
            for y in range(420):
                fade.putpixel((0, y), int(255 * (y / 419) ** 1.3))
            base.paste(Image.new("RGB", (W, 420), (0, 0, 0)), (0, PH - 420), fade.resize((W, 420)))
            base.alpha_composite(top)
            base.alpha_composite(logo_s, (70, 70))
            d = ImageDraw.Draw(base)
            text(d, (210, 96), "THE TRIBE", f_tag, spacing=4, alpha=0.9)
            text(d, (64, 795), "VORSATZ 2027", f_head, GOLD)
            for j in range(k + 1):
                u = v if j == k else 99
                a = 1.0 if j == 0 else ease(u / 0.14)
                y = 1010 + j * 178 + int((1 - a) * 40)
                keep = ROWS[j][4]
                su = u - (2 if j == 0 else 1.5) * BEAT      # Strich / Haken auf den Beat
                done = su >= 0
                col = GOLD if keep and done else (255, 255, 255)
                dim = 0.45 if done and not keep else 1.0
                d.rounded_rectangle((66, y + 14, 136, y + 84), radius=14, outline=col, width=6)
                text(d, (166, y), ROWS[j][2], f_row, col, alpha=a * dim)
                if done:
                    p = ease(su / 0.2)
                    if keep:
                        pts = [(80, y + 48), (97, y + 66), (124, y + 30)]
                        d.line(pts if p > .5 else pts[:2], fill=GOLD, width=11, joint="curve")
                    else:
                        x1 = 160 + (d.textlength(ROWS[j][2], font=f_row) + 14) * p
                        d.line((160, y + 56, x1, y + 48), fill=GOLD, width=11)
                    text(d, (168, y + 104), ROWS[j][3], f_note, GOLD if not keep else (255, 255, 255), alpha=ease(su / 0.25))
            if k:
                flash(base, v)
        elif t < T_CUTS:
            c = min(int((t - T_ROWS) / BEAT), len(CUTS) - 1)
            v = t - T_ROWS - c * BEAT
            name, cy, word = CUTS[c]
            assert pics[name].height > pics[name].width, name
            base = cover(pics[name], W, H, zoom=1.0 + 0.10 * (1 - ease(v / 0.18)) + 0.02 * v, cy=cy).convert("RGBA")
            base.alpha_composite(shade)
            base.alpha_composite(top)
            base.alpha_composite(logo_s, (70, 70))
            d = ImageDraw.Draw(base)
            f = f_word
            while d.textlength(word, font=f) > W - 140:
                f = font(OSWALD, f.size - 10, 700)
            text(d, (70, 1190), word, f, GOLD if c == len(CUTS) - 1 else (255, 255, 255))
            flash(base, v)
        else:
            u = t - T_CUTS
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 400), "DEIN VORSATZ FÜR 2027?", font(OSWALD, 60, 600), GOLD, alpha=1)
            text(d, (52, 480), "Nicht mehr", font(INTER_BLACK, 135), alpha=1)
            text(d, (52, 645), "allein los.", font(INTER_BLACK, 135), alpha=fa(0.5))
            text(d, (62, 860), "Du musst niemanden kennen.", font(INTER_BOLD, 46), alpha=fa(1.5))
            text(d, (62, 925), "Bielefeld & Münster · kostenlos", font(INTER_REG, 44), alpha=fa(1.5) * 0.85)
            text(d, (62, 1035), "Komm in die Community", font(INTER_BLACK, 62), alpha=fa(2.5))
            text(d, (62, 1115), "Link in Bio", font(INTER_BLACK, 62), alpha=fa(2.5))
            a = fa(3.5)
            g = int(120 * a)
            if g:
                d.rounded_rectangle((62, 1250, 1018, 1400), radius=26, outline=(g, g, g, 255), width=3)
            text(d, (100, 1296), "Schick das der Person, die mitmuss.", font(INTER_REG, 40), alpha=a * 0.95)
            flash(base, u, 200)
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.png"), compress_level=1)


def main(out):
    tmp = tempfile.mkdtemp()
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(render, [(range(p, TOTAL, 4), tmp) for p in range(4)]))
    dur = TOTAL / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.png"),
                    "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                    "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "vorsatz-liste.mp4"))
