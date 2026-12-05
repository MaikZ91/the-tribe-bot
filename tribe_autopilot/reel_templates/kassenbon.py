"""Kassenbon-Reel (05.12.2026): oben ein Fotofenster mit echten Community-Fotos (Schnitt im Takt),
darunter druckt ein Café-Kassenbon Zeile für Zeile im Beat aus. Am Ende Stempel + Info-Karte.
Format "kassenbon-beat", Design "bon-papier-gold". Erstes Thema: Coffee-Walk-Vorschau (Samstag).

Fotos sitzen verkleinert im Fenster (960x540) -> scharf, nie Querfoto auf Vollbild.

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=56.226 REEL_BEAT=0.4992 \
  python tribe_autopilot/reel_templates/kassenbon.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.4992"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
MONO_REG = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf"

TAG = "MORGEN · SONNTAG"
HOOK = ("Morgen ist", "Coffee Walk.")
# (Foto, cy-Ausschnitt) – Wechsel alle PHOTO_STEP Beats
PHOTOS = [("cafe-tisch-gruppe.jpg", 0.45), ("gruppe-altstadt-2.jpg", 0.55),
          ("bar-tisch-lachen.jpg", 0.40), ("bar-tisch-gespraech.jpg", 0.50)]
PHOTO_STEP = 3
HEAD = ["THE TRIBE · COFFEE WALK", "SONNTAG · TREFFPUNKT: COMMUNITY"]
LINES = [("1x KAFFEE", "DEINE WAHL"), ("1x SPAZIERGANG", "INKLUSIVE"),
         ("NEUE LEUTE", "INKLUSIVE"), ("ALLEIN KOMMEN", "ERLAUBT")]
TOTAL = ("TEILNAHME", "KOSTENLOS")
LINE_BEATS = [2, 4, 6, 8]       # Beat, an dem jede Zeile druckt
TOTAL_BEAT = 10
STAMP_BEAT = 12
END_BEAT = 15                    # danach Info-Karte
END_HOLD = 3.6
END = ("MORGEN IST", "Coffee", "Walk.", "Kaffee, Spaziergang, neue Leute.",
       "Bielefeld & Münster · kostenlos", "Treffpunkt in der Community", "Link in Bio",
       "Schick das deiner Kaffee-Begleitung.")

WIN = (60, 530, 1020, 960)       # Fotofenster 960x430
BON_X, BON_W, BON_Y = 90, 900, 990
PAPER, INK = (246, 242, 234), (24, 22, 20)


def bon_image(n_lines, show_total, f, fb, lh):
    rows = len(HEAD) + 0.5 + n_lines + (1.5 if show_total else 0)
    h = int(34 + rows * lh + 30)
    im = Image.new("RGBA", (BON_W, h), PAPER + (255,))
    d = ImageDraw.Draw(im)
    y = 30
    for s in HEAD:
        d.text(((BON_W - d.textlength(s, font=fb)) / 2, y), s, font=fb, fill=INK)
        y += lh
    d.line((36, y + lh * 0.25, BON_W - 36, y + lh * 0.25), fill=(150, 146, 140), width=3)
    y += lh // 2
    for k in range(n_lines):
        a, b = LINES[k]
        d.text((36, y), a, font=f, fill=INK)
        d.text((BON_W - 36 - d.textlength(b, font=fb), y), b, font=fb, fill=INK)
        y += lh
    if show_total:
        d.line((36, y + lh * 0.25, BON_W - 36, y + lh * 0.25), fill=(150, 146, 140), width=3)
        y += lh // 2
        d.text((36, y), TOTAL[0], font=fb, fill=INK)
        d.text((BON_W - 36 - d.textlength(TOTAL[1], font=fb), y), TOTAL[1], font=fb, fill=(176, 104, 52))
    # gezackte Abrisskante unten
    z = 18
    for x in range(0, BON_W, z * 2):
        d.polygon([(x, h), (x + z, h - z), (x + 2 * z, h)], fill=(0, 0, 0, 0))
    return im


def main(out):
    f_tag = font(OSWALD, 38, 600)
    f_hook = font(INTER_BLACK, 112)
    f_mono = font(MONO_REG, 42)
    f_monob = font(MONO, 42)
    f_stamp = font(OSWALD, 64, 700)
    f_end1 = font(OSWALD, 64, 600)
    f_end2 = font(INTER_BLACK, 150)
    f_end3 = font(INTER_REG, 44)
    f_endb = font(INTER_BOLD, 44)
    f_cta = font(INTER_BLACK, 64)
    lh = 56
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((150, int(logo.height * 150 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    ww, wh = WIN[2] - WIN[0], WIN[3] - WIN[1]
    photos = []
    for name, cy in PHOTOS:
        im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"))
        photos.append([cover(im, ww, wh, zoom=1.0 + 0.04 * z / 20, cy=cy) for z in range(0, 21)])

    t_end = END_BEAT * BEAT
    total = int((t_end + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            base.alpha_composite(logo_s, (60, 96))
            text(d, (62, 230), TAG, f_tag, GOLD, spacing=5)
            text(d, (54, 278), HOOK[0], f_hook)
            text(d, (54, 392), HOOK[1], f_hook, GOLD)
            # Fotofenster
            k = min(len(PHOTOS) - 1, int(t / (PHOTO_STEP * BEAT)))
            u = t - k * PHOTO_STEP * BEAT
            z = min(20, int(u / (PHOTO_STEP * BEAT) * 20)) if k < len(PHOTOS) - 1 else min(20, int(u / 2.5 * 20))
            ph = photos[k][z]
            m = Image.new("L", (ww, wh), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, ww - 1, wh - 1), radius=28, fill=255)
            phr = ph.convert("RGBA")
            phr.putalpha(m)
            base.alpha_composite(phr, (WIN[0], WIN[1]))
            if k > 0 and u < 0.07:   # Blitz-Schnitt
                fl = Image.new("RGBA", (ww, wh), (255, 255, 255, int(170 * (1 - u / 0.07))))
                fl.putalpha(Image.eval(m, lambda v: int(v * 170 / 255 * (1 - u / 0.07))))
                base.alpha_composite(fl, (WIN[0], WIN[1]))
            # Kassenbon druckt im Beat
            n = sum(1 for b in LINE_BEATS if t >= b * BEAT)
            show_total = t >= TOTAL_BEAT * BEAT
            bon = bon_image(n, show_total, f_mono, f_monob, lh)
            # neue Zeile schiebt sich von oben heraus (Drucker-Ruck)
            last = max([0] + [b for b in LINE_BEATS + [TOTAL_BEAT] if t >= b * BEAT])
            pr = ease((t - last * BEAT) / 0.16) if last else ease(t / 0.3)
            vis_h = int(bon.height - (1 - pr) * lh)
            crop = bon.crop((0, bon.height - vis_h, BON_W, bon.height))
            base.alpha_composite(crop, (BON_X, BON_Y))
            # Druckerschlitz
            d.rounded_rectangle((BON_X - 24, BON_Y - 16, BON_X + BON_W + 24, BON_Y + 4), radius=8, fill=(40, 40, 42))
            if t >= STAMP_BEAT * BEAT:
                a = ease((t - STAMP_BEAT * BEAT) / 0.12)
                s = 1.6 - 0.6 * a
                st = Image.new("RGBA", (440, 120), (0, 0, 0, 0))
                sd = ImageDraw.Draw(st)
                sd.rounded_rectangle((4, 4, 436, 116), radius=14, outline=GOLD + (255,), width=7)
                tw = sd.textlength("MORGEN · SO", font=f_stamp)
                sd.text(((440 - tw) / 2, 18), "MORGEN · SO", font=f_stamp, fill=GOLD + (255,))
                st = st.resize((int(440 * s), int(120 * s)), Image.LANCZOS).rotate(-9, expand=True, resample=Image.BICUBIC)
                st.putalpha(st.getchannel("A").point(lambda v: int(v * a)))
                base.alpha_composite(st, (WIN[2] - st.width - 10, WIN[3] - st.height - 20))
        else:
            u = t - t_end
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 470), END[0], f_end1, alpha=fa(0), spacing=3)
            text(d, (52, 550), END[1], f_end2, alpha=fa(0))
            text(d, (52, 720), END[2], f_end2, GOLD, alpha=fa(1))
            text(d, (62, 930), END[3], f_end3, alpha=fa(2))
            text(d, (62, 1000), END[4], f_endb, alpha=fa(2) * 0.85)
            text(d, (62, 1140), END[5], f_cta, alpha=fa(3))
            text(d, (62, 1220), END[6], f_cta, GOLD, alpha=fa(3))
            text(d, (62, 1330), END[7], f_end3, alpha=fa(4) * 0.8)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "coffee-walk-kassenbon.mp4"))
