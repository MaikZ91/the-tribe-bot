"""Lagebericht (01.01.2027): Balken fuellen sich im Beat, jede Zeile hat ihr eigenes Hochformat-Foto im Vollbild.

Aufruf: REEL_MUSIC, REEL_MUSIC_START, REEL_BEAT setzen, dann python lagebericht.py <out.mp4>.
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
HOOK = ("kneipe-selfie-gruppe.jpg", 0.9)
# (Foto, vertikaler Ausschnitt, Wert, Prozent, Kommentar)
ROWS = [("gitarre-live.jpg", 0.30, "STIMME", 12, "Letzte Nacht in Gebrauch."),
        ("dj-solo-sw.jpg", 0.40, "SCHLAF", 20, "Muss reichen."),
        ("anstossen-aperitif.jpg", 0.40, "VORSÄTZE", 50, "Einer ist schon weg."),
        ("rooftop-vier.jpg", 0.60, "BOCK AUF NEUE LEUTE", 100, "Hält das ganze Jahr.")]
B_HOOK, B_ROW, B_LAST, B_END = 4, 3, 5, 7
T_HOOK = B_HOOK * BEAT
T_ROWS = T_HOOK + (B_ROW * (len(ROWS) - 1) + B_LAST) * BEAT
TOTAL = int((T_ROWS + B_END * BEAT) * FPS)


def fit(d, s, path, size, width, wght=None):
    f = font(path, size, wght) if wght else font(path, size)
    while d.textlength(s, font=f) > width:
        size -= 4
        f = font(path, size, wght) if wght else font(path, size)
    return f


def render(job):
    idx, tmp = job
    pics = {n: grade(Image.open(os.path.join(TA, "images", n)).convert("RGB"), bw=False) for n in {HOOK[0]} | {r[0] for r in ROWS}}
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)
    top, shade = grad(0, 300, 170, 0), grad(760, 1350, 0, 225)
    f_tag = font(OSWALD, 36, 600)
    for i in idx:
        t = i / FPS
        if t < T_ROWS:
            if t < T_HOOK:
                k, v, name, cy = -1, t, *HOOK
            else:
                k = min(int((t - T_HOOK) / (B_ROW * BEAT)), len(ROWS) - 1)
                v = t - T_HOOK - k * B_ROW * BEAT
                name, cy = ROWS[k][:2]
            pop = 0.10 * (1 - ease(v / 0.2)) if k >= 0 else 0.06 * (1 - ease(v / 0.3))
            base = cover(pics[name], W, H, zoom=1.0 + pop + 0.015 * v, cy=cy).convert("RGBA")
            base.alpha_composite(shade)
            base.alpha_composite(top)
            base.alpha_composite(logo_s, (70, 70))
            d = ImageDraw.Draw(base)
            text(d, (210, 96), "THE TRIBE", f_tag, spacing=4, alpha=0.9)
            if k < 0:
                text(d, (70, 1000), "HEUTE, 1. JANUAR", font(OSWALD, 84, 700), GOLD)
                text(d, (62, 1105), "LAGEBERICHT.", fit(d, "LAGEBERICHT.", OSWALD, 230, W - 130, 700), (255, 255, 255))
                a = ease((v - 1.5 * BEAT) / 0.2)
                text(d, (70, 1360), "Wie geht's dir heute so?", font(INTER_BOLD, 56), alpha=a)
            else:
                _, _, word, pct, note = ROWS[k]
                full = pct == 100
                p = ease(v / (1.6 * BEAT if not full else 2.2 * BEAT))
                cur = round(pct * p)
                f = fit(d, word, OSWALD, 170, W - 140, 700)
                text(d, (70, 1040 - int((f.size - 115) * 1.5)), word, f, (255, 255, 255))
                text(d, (64, 1215), f"{cur} %", font(INTER_BLACK, 150), GOLD)
                d.rounded_rectangle((70, 1400, 1010, 1456), radius=28, outline=(255, 255, 255), width=4)
                x = 82 + (998 - 82) * cur / 100
                if x > 118:
                    d.rounded_rectangle((82, 1412, x, 1444), radius=16, fill=GOLD)
                text(d, (70, 1486), note, font(INTER_BOLD, 54), alpha=ease((v - 1.5 * BEAT) / 0.2))
                if v < 0.07:
                    base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - v / 0.07)))))
        else:
            u = t - T_ROWS
            base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            base.alpha_composite(logo_b, (60, 110))
            d = ImageDraw.Draw(base)

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 400), "2027 HAT NOCH 364 TAGE.", font(OSWALD, 76, 600), GOLD)
            text(d, (52, 510), "Geh nicht", font(INTER_BLACK, 145), alpha=fa(.5))
            text(d, (52, 680), "allein raus.", font(INTER_BLACK, 145), alpha=fa(1))
            text(d, (62, 890), "Du musst niemanden kennen.", font(INTER_BOLD, 48), alpha=fa(2))
            text(d, (62, 958), "Bielefeld & Münster · kostenlos", font(INTER_REG, 44), alpha=fa(2) * 0.85)
            text(d, (62, 1065), "Komm in die Community", font(INTER_BLACK, 62), alpha=fa(3))
            text(d, (62, 1145), "Link in Bio", font(INTER_BLACK, 62), alpha=fa(3))
            a = fa(4)
            g = int(120 * a)
            if g:
                d.rounded_rectangle((62, 1275, 1018, 1425), radius=26, outline=(g, g, g, 255), width=3)
            text(d, (100, 1323), "Schick das der Person, die noch schläft.", fit(d, "Schick das der Person, die noch schläft.", INTER_REG, 44, 880), alpha=a * 0.95)
            if u < 0.07:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - u / 0.07)))))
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
                    "-crf", "14", "-maxrate", "16M", "-bufsize", "32M", "-preset", "fast",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print(out, round(dur, 2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "lagebericht.mp4"))
