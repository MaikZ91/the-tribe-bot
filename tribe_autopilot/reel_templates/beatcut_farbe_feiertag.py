"""Beat-Cut, der von Schwarz-Weiss auf Farbe springt (25.12.2026, Feiertag).

Belegt (G6): Beat-Cut mit echten Menschen im Vollbild + Uhrzeit-Hook. Neu: Look
"sw-kippt-in-farbe" -- der Hook steht ueber dem S/W-Foto, auf den Beat wird dasselbe Foto
farbig, danach nur noch Farbe. Kein Termin, nur Community (Weekend Starter war unbestaetigt).

Aufruf wie beatcut_sw_heute.py (REEL_MUSIC, REEL_MUSIC_START, REEL_BEAT).
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grad, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

HOOK_PHOTO = ("kneipe-selfie-gruppe.jpg", 0.60)
HOOK_BEATS = 5
# (Foto, vertikaler Ausschnitt, Wort, Beats) -- das erste ist das Hook-Foto, jetzt in Farbe
ITEMS = [("kneipe-selfie-gruppe.jpg", 0.60, "WER IST", 2),
         ("anstossen-aperitif.jpg", 0.40, "NOCH", 1),
         ("dinner-tischrunde-halle.jpg", 0.60, "HIER?", 2),
         ("party-rock-geste.jpg", 0.35, "SCHREIB", 2),
         ("gitarre-live.jpg", 0.40, "UNS", 1),
         ("rooftop-vier.jpg", 0.60, "REIN.", 2)]
END_BEATS = 7


def load(name, bw=False):
    im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw=bw)
    assert im.height > im.width, f"{name} ist kein Hochformat"
    return im


def main(out):
    f_tag = font(OSWALD, 36, 600)
    f_heute = font(OSWALD, 300, 700)
    f_hook = font(INTER_BLACK, 100)
    f_word = font(OSWALD, 190, 700)
    f_badge = font(OSWALD, 44, 700)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 145)
    f_endb = font(INTER_BOLD, 46)
    f_end3 = font(INTER_REG, 44)
    f_cta = font(INTER_BLACK, 62)
    f_small = font(INTER_REG, 40)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    shade = grad(900, 1500, 0, 190)
    top = grad(0, 260, 150, 0)

    hook = load(HOOK_PHOTO[0], bw=True)
    photos = [load(n) for n, *_ in ITEMS]

    t_hook = HOOK_BEATS * BEAT
    starts, t = [], t_hook
    for it in ITEMS:
        starts.append(t)
        t += it[3] * BEAT
    t_list = t
    total = int((t_list + END_BEATS * BEAT) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        if t < t_list:
            if t < t_hook:
                im, cy, v, dur = hook, HOOK_PHOTO[1], t, t_hook
                zoom = 1.0 + 0.07 * (v / dur)
            else:
                k = max(j for j, s in enumerate(starts) if s <= t)
                im, cy, v = photos[k], ITEMS[k][1], t - starts[k]
                dur = ITEMS[k][3] * BEAT
                zoom = 1.0 + 0.10 * (1 - ease(v / 0.18)) + 0.03 * (v / dur)
            base = cover(im, W, H, zoom=zoom, cy=cy).convert("RGBA")
            base.alpha_composite(shade)
            base.alpha_composite(top)
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo_s, (70, 70))
            text(d, (210, 96), "THE TRIBE · 25. DEZEMBER", f_tag, spacing=4, alpha=0.9)
            if t < t_hook:
                text(d, (64, 800), "20:15", f_heute, GOLD)
                text(d, (70, 1190), "Du so: noch", f_hook)
                text(d, (70, 1300), "ein Film?", f_hook)
            else:
                word = ITEMS[k][2]
                f = f_word
                while d.textlength(word, font=f) > W - 140:
                    f = font(OSWALD, f.size - 10, 700)
                a = ease(v / 0.10)
                dy = int((1 - a) * 40)
                text(d, (70, 1210 + dy + (190 - f.size) // 2), word, f, alpha=a)
                n = len(ITEMS)
                for j in range(n):
                    x = 72 + j * 64
                    d.rounded_rectangle((x, 1460, x + 46, 1468), radius=4,
                                        fill=(255, 255, 255, 255 if j <= k else 70))
                if v < 0.07:
                    base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - v / 0.07)))))
        else:
            u = t - t_list
            base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            d = ImageDraw.Draw(base)
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 400), "ÜBER DIE FEIERTAGE HIER?", f_end1, GOLD, alpha=fa(0))
            text(d, (52, 480), "Du bist", f_end2, alpha=fa(0))
            text(d, (52, 655), "nicht allein.", f_end2, alpha=fa(0.5))
            text(d, (62, 870), "Schreib, worauf du Lust hast.", f_endb, alpha=fa(1.5))
            text(d, (62, 935), "Bielefeld & Münster · kostenlos", f_end3, alpha=fa(1.5) * 0.85)
            text(d, (62, 1040), "Komm in die Community", f_cta, alpha=fa(2.5))
            text(d, (62, 1120), "Link in Bio", f_cta, alpha=fa(2.5))
            a = fa(3.5)
            g = int(120 * a)   # opaque grey: alpha would be lost in convert("RGB")
            if g:
                d.rounded_rectangle((62, 1250, 1018, 1400), radius=26, outline=(g, g, g, 255), width=3)
            text(d, (100, 1296), "Schick das deiner Couch-Begleitung.", f_small, alpha=a * 0.95)
            if u < 0.08:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - u / 0.08)))))
        base.convert("RGB").save(os.path.join(tmp, f"f{i:04d}.png"), compress_level=1)

    dur = total / FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%04d.png"),
                    "-ss", f"{MSTART:.3f}", "-i", MUSIC, "-t", f"{dur:.3f}",
                    "-filter_complex", f"[1:a]afade=t=out:st={dur - 1.0:.2f}:d=1.0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "feiertag-beatcut-farbe.mp4"))
