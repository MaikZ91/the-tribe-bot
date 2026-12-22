"""Zeitraffer-Abend mit goldener Uhr (22.12.2026, "Zwischen den Jahren").

Belegtes Element (G6): echte Menschen im Vollbild, Schnitte auf den Beat. Neu getestet:
Format "zeitraffer-abend" -- eine grosse goldene Uhr laeuft im Zeitraffer von 19:00 bis 01:30
durch den Abend, je Foto ein Wort (Anstossen -> Essen -> Quatschen -> Livemusik -> Tanzen ->
Bis spaet), dazu ein POV-Hook ab Frame 0. Fotos in Farbe (ein S/W-Foto als Akzent), nur
Hochformat. Ende: "Zwischen den Jahren allein? Musst du nicht." + Community/Link in Bio +
Sende-Kasten.

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=70.488 REEL_BEAT=0.4992 \
  python tribe_autopilot/reel_templates/zeitraffer_abend.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grad, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.4992"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

# (Foto, vertikaler Ausschnitt, Wort, Beats, Uhrzeit in Minuten ab 0:00 beim Schnitt)
HOOK = ("anstossen-aperitif.jpg", 0.45, 4, 19 * 60)
ITEMS = [("dinner-tischrunde-halle.jpg", 0.55, "ESSEN.", 2, 20 * 60),
         ("kneipe-selfie-gruppe.jpg", 0.45, "QUATSCHEN.", 2, 21 * 60 + 30),
         ("gitarre-live.jpg", 0.40, "LIVEMUSIK.", 1.5, 22 * 60 + 30),
         ("dj-solo-sw.jpg", 0.40, "TANZEN.", 1.5, 23 * 60 + 45),
         ("party-rock-geste.jpg", 0.35, "BIS SPÄT.", 2, 25 * 60)]
CLOCK_END = 25 * 60 + 30
END_BEATS = 6


def load(name):
    im = Image.open(os.path.join(TA, "images", name)).convert("RGB")
    assert im.height > im.width, f"{name} ist kein Hochformat"
    return grade(im, bw=False)


def hhmm(minutes):
    m = int(minutes) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


def main(out):
    f_tag = font(OSWALD, 36, 600)
    f_clock = font(OSWALD, 230, 700)
    f_pov = font(OSWALD, 64, 700)
    f_hook = font(INTER_BLACK, 118)
    f_word = font(OSWALD, 180, 700)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 132)
    f_endb = font(INTER_BOLD, 46)
    f_cta = font(INTER_BLACK, 62)
    f_small = font(INTER_REG, 40)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    shade = grad(880, 1500, 0, 200)
    top = grad(0, 640, 175, 0)

    hook = load(HOOK[0])
    photos = [load(n) for n, *_ in ITEMS]
    t_hook = HOOK[2] * BEAT
    starts, t = [], t_hook
    for it in ITEMS:
        starts.append(t)
        t += it[3] * BEAT
    t_list = t
    total = int((t_list + END_BEATS * BEAT) * FPS)
    # clock keyframes: (time, minutes)
    keys = [(0.0, HOOK[3])] + [(s, it[4]) for s, it in zip(starts, ITEMS)] + [(t_list, CLOCK_END)]

    def clock(t):
        for (t0, m0), (t1, m1) in zip(keys, keys[1:]):
            if t0 <= t < t1:
                return m0 + (m1 - m0) * (t - t0) / (t1 - t0)
        return CLOCK_END

    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        if t < t_list:
            if t < t_hook:
                im, cy, v, dur = hook, HOOK[1], t, t_hook
                zoom = 1.08 - 0.06 * (v / dur)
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
            text(d, (210, 96), "THE TRIBE · COMMUNITY", f_tag, spacing=4, alpha=0.9)
            # golden clock, ticking through the evening
            text(d, (62, 190), hhmm(clock(t)), f_clock, GOLD)
            if t < t_hook:
                text(d, (70, 1060), "POV:", f_pov, GOLD)
                text(d, (70, 1150), "Feiertage.", f_hook)
                text(d, (70, 1280), "Alle sind weg.", f_hook)
                a = ease((t - 1.5 * BEAT) / 0.15)
                text(d, (70, 1410), "Du nicht.", f_hook, GOLD, alpha=max(a, 0.0))
            else:
                word = ITEMS[k][2]
                f = f_word
                while d.textlength(word, font=f) > W - 140:
                    f = font(OSWALD, f.size - 10, 700)
                a = ease(v / 0.10)
                text(d, (70, 1230 + int((1 - a) * 40) + (180 - f.size) // 2), word, f, alpha=a)
                for j in range(len(ITEMS)):
                    x = 72 + j * 64
                    d.rounded_rectangle((x, 1500, x + 46, 1508), radius=4,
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
            text(d, (62, 400), "ZWISCHEN DEN JAHREN", f_end1, GOLD, alpha=fa(0))
            text(d, (52, 480), "Allein?", f_end2, alpha=fa(0))
            text(d, (52, 630), "Musst du", f_end2, alpha=fa(0.5))
            text(d, (52, 780), "nicht.", f_end2, GOLD, alpha=fa(0.5))
            text(d, (62, 990), "Neue Leute. Rausgehen. Zusammen.", f_endb, alpha=fa(1.5))
            text(d, (62, 1090), "Community · Link in Bio", f_cta, alpha=fa(2))
            a = fa(3)
            d.rounded_rectangle((62, 1230, 1018, 1380), radius=26, outline=(255, 255, 255, int(120 * a)), width=3)
            text(d, (100, 1276), "Schick das der Person, die auch hier ist.", f_small, alpha=a * 0.95)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "zeitraffer-abend.mp4"))
