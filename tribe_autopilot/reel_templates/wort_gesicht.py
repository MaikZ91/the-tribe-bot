"""Wort-Gesicht-Reel (07.12.2026): pro Beat-Takt eine echte Community-Foto-Karte, darueber
ein einziges riesiges Wort, das auf den Schnitt knallt. Karten wechseln leicht gekippt
(abwechselnd links/rechts), Zaehler "01/07" in Gold. Hook ab Frame 0 mit Uhrzeit + Frage.
Format "wort-gesicht", Design "riesenwort-karte". Fotos nie hochskaliert (Karte 720x900,
nur Fotos >= 720x900 verwenden), Farbe Standard, jedes 3.-4. Bild S/W.

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=24.075 REEL_BEAT=0.3715 \
  python tribe_autopilot/reel_templates/wort_gesicht.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.3715"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

HOOK_TAG = "MONTAG, 19:30."
HOOK = ("Neu hier", "und kennst", "noch keinen?")
HOOK_PHOTO = ("party-selfie-1.jpg", 0.45, False)
# (Foto, cy, s/w, Wort)
SEQ = [("party-selfie-2.jpg", 0.45, False, "Rausgehen."),
       ("gitarre-live.jpg", 0.40, False, "Livemusik."),
       ("anstossen-aperitif.jpg", 0.40, False, "Anstoßen."),
       ("dj-solo-sw.jpg", 0.35, True, "Tanzen."),
       ("rooftop-gruppe.jpg", 0.45, False, "Quatschen."),
       ("dinner-tischrunde-halle.jpg", 0.40, False, "Lachen."),
       ("rooftop-vier.jpg", 0.40, True, "Neue Leute.")]
HOOK_BEATS, SEG_BEATS, END_HOLD = 5, 3, 3.2
END = ("Neu hier?", "Komm einfach", "mit.", "Weekend Starter freitags · Coffee Walk sonntags",
       "Community kostenlos · Link in Bio", "Schick das der Person,", "die neu hier ist.")

CW, CH = 720, 900
CX, CY = (W - CW) // 2, 625


def main(out):
    f_tag = font(OSWALD, 54, 600)
    f_hook = font(INTER_BLACK, 112)
    f_cnt = font(OSWALD, 44, 600)
    f_end1 = font(INTER_BLACK, 128)
    f_end3 = font(INTER_BOLD, 42)
    f_send = font(INTER_BLACK, 58)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=28, fill=255)

    def card(name, cy, bw):
        im = Image.open(os.path.join(TA, "images", name)).convert("RGB")
        assert min(im.size[0] / CW, im.size[1] / CH) >= 1.0, f"{name} zu klein fuer die Karte"
        c = cover(grade(im, bw=bw), CW, CH, cy=cy).convert("RGBA")
        c.putalpha(mask)
        fr = Image.new("RGBA", (CW + 16, CH + 16), (0, 0, 0, 0))
        ImageDraw.Draw(fr).rounded_rectangle((0, 0, CW + 15, CH + 15), radius=34, fill=GOLD + (255,))
        fr.alpha_composite(c, (8, 8))
        return fr

    hook_card = card(*HOOK_PHOTO)
    cards = [card(n, cy, bw) for n, cy, bw, _ in SEQ]

    def word_font(s):
        size = 200
        while size > 90:
            f = font(INTER_BLACK, size)
            if ImageDraw.Draw(Image.new("L", (1, 1))).textlength(s, font=f) <= W - 100:
                return f
            size -= 8
        return font(INTER_BLACK, 90)

    t_hook = HOOK_BEATS * BEAT
    seg = SEG_BEATS * BEAT
    t_end = t_hook + len(SEQ) * seg
    total = int((t_end + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            base.alpha_composite(logo_s, (60, 70))
            if t < t_hook:
                # Hook ab Frame 0: Karte mit Menschen steht schon, Text darueber
                k, u, im = -1, t, hook_card
            else:
                k = min(len(SEQ) - 1, int((t - t_hook) / seg))
                u = t - t_hook - k * seg
                im = cards[k]
            ang = 0 if k < 0 else (2.2 if k % 2 == 0 else -2.2)
            pop = 1.0 + 0.07 * (1 - ease(u / 0.22)) if k >= 0 else 1.0 + 0.02 * t / t_hook
            rim = im.resize((int(im.width * pop), int(im.height * pop)), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
            base.alpha_composite(rim, ((W - rim.width) // 2, CY + (CH - rim.height) // 2 + 8))
            if k < 0:
                text(d, (64, 175), HOOK_TAG, f_tag, GOLD, spacing=4)
                # schwarzer Verlauf oben auf der Karte, damit der Hook lesbar bleibt
                for j, line in enumerate(HOOK):
                    a = 1.0 if j == 0 else ease((t - j * BEAT) / 0.15)
                    text(d, (60, 250 + j * 118), line, f_hook, GOLD if j == 2 else (255, 255, 255), alpha=a)
            else:
                cnt = f"{k + 1:02d}/{len(SEQ):02d}"
                cw = d.textlength(cnt, font=f_cnt)
                text(d, (W - 60 - cw, 92), cnt, f_cnt, GOLD, spacing=3)
                w = SEQ[k][3]
                fw = word_font(w)
                ww = d.textlength(w, font=fw)
                a = ease(u / 0.12)
                y = CY + CH - 150 + int((1 - a) * 40)
                # Schatten fuer Lesbarkeit
                sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(sh).text(((W - ww) / 2 + 6, y + 8), w, font=fw, fill=(0, 0, 0, int(200 * a)))
                base.alpha_composite(sh)
                text(d, ((W - ww) / 2, y), w, fw, GOLD if k == len(SEQ) - 1 else (255, 255, 255), alpha=a)
                if u < 0.06:
                    base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - u / 0.06)))))
        else:
            u = t - t_end
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.22)
            text(d, (52, 430), END[0], f_end1, alpha=fa(0))
            text(d, (52, 580), END[1], f_end1, GOLD, alpha=fa(1))
            text(d, (52, 730), END[2], f_end1, GOLD, alpha=fa(1))
            text(d, (62, 990), END[3], f_end3, alpha=fa(2) * 0.9)
            text(d, (62, 1050), END[4], f_end3, alpha=fa(2) * 0.9)
            a = fa(3)
            if a > 0:
                d.rounded_rectangle((52, 1180, W - 52, 1400), radius=26, fill=GOLD + (int(255 * a),))
                text(d, (92, 1218), END[5], f_send, (0, 0, 0), alpha=a)
                text(d, (92, 1300), END[6], f_send, (0, 0, 0), alpha=a)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "wort-gesicht.mp4"))
