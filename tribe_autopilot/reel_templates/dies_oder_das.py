"""Dies-oder-das-Reel (08.12.2026): Umfrage im Beat. Pro Runde eine Frage ("Bar oder Club?")
und zwei echte Community-Fotos als Karten uebereinander, dazwischen ein goldenes ODER-Badge.
Die Karten fliegen von links/rechts ein, auf den Beats leuchtet erst die obere, dann die untere
Karte auf ("Wahl"). Hook ab Frame 0 (erste Frage steht schon), Ende: "Egal was. Hauptsache nicht
allein." + Sende-Grund im Bild. Format "dies-oder-das", Design "split-gold-oder".
Fotos nie hochskaliert (Karte 920x500, nur Fotos >= 920x500).

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=95.947 REEL_BEAT=0.4644 \
  python tribe_autopilot/reel_templates/dies_oder_das.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.4644"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

KICKER = "DEIN WOCHENENDE:"
# (Frage, (Foto oben, cy, s/w), (Foto unten, cy, s/w))
ROUNDS = [("Bar oder Club?", ("bar-tisch-lachen.jpg", 0.50, False), ("club-drei-freunde.jpg", 0.40, False)),
          ("Livemusik oder DJ?", ("gitarre-live.jpg", 0.45, False), ("dj-solo-sw.jpg", 0.30, True)),
          ("Rooftop oder Kneipe?", ("rooftop-gruppe.jpg", 0.45, False), ("kneipe-selfie-gruppe.jpg", 0.35, False)),
          ("Wandern oder Party?", ("wandern-selfie-wald.jpg", 0.45, False), ("party-selfie-2.jpg", 0.45, False))]
HOOK_BEATS, ROUND_BEATS, END_BEATS = 6, 4, 6
END = ("Egal was.", "Hauptsache", "nicht allein.", "Weekend Starter freitags · Coffee Walk sonntags",
       "Community kostenlos · Link in Bio", "Schick das deinem", "Wochenend-Partner.", "Was wählt ihr?")

CW, CH = 920, 500
CX = (W - CW) // 2
TOP_Y, BOT_Y = 450, 1010


def main(out):
    f_kick = font(OSWALD, 50, 600)
    f_q = font(INTER_BLACK, 104)
    f_oder = font(OSWALD, 46, 700)
    f_cnt = font(OSWALD, 44, 600)
    f_end1 = font(INTER_BLACK, 124)
    f_end3 = font(INTER_BOLD, 40)
    f_send = font(INTER_BLACK, 56)
    f_vote = font(INTER_BOLD, 42)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=26, fill=255)

    def card(name, cy, bw, lit):
        im = Image.open(os.path.join(TA, "images", name)).convert("RGB")
        assert min(im.size[0] / CW, im.size[1] / CH) >= 1.0, f"{name} zu klein fuer die Karte"
        c = cover(grade(im, bw=bw), CW, CH, cy=cy).convert("RGBA")
        c.putalpha(mask)
        b = 10 if lit else 4
        fr = Image.new("RGBA", (CW + 2 * b, CH + 2 * b), (0, 0, 0, 0))
        col = GOLD + (255,) if lit else (255, 255, 255, 70)
        ImageDraw.Draw(fr).rounded_rectangle((0, 0, CW + 2 * b - 1, CH + 2 * b - 1), radius=26 + b, fill=col)
        fr.alpha_composite(c, (b, b))
        return fr

    cards = [((card(*a, False), card(*a, True)), (card(*bb, False), card(*bb, True))) for _, a, bb in ROUNDS]

    seg = ROUND_BEATS * BEAT
    t_hook = HOOK_BEATS * BEAT
    t_end = t_hook + (len(ROUNDS) - 1) * seg
    total = int((t_end + END_BEATS * BEAT + 0.4) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            if t < t_hook:
                k, u, first = 0, t, True
            else:
                k = 1 + min(len(ROUNDS) - 2, int((t - t_hook) / seg))
                u = t - t_hook - (k - 1) * seg
                first = False
            base.alpha_composite(logo_s, (60, 70))
            cnt = f"{k + 1}/{len(ROUNDS)}"
            cw = d.textlength(cnt, font=f_cnt)
            text(d, (W - 60 - cw, 92), cnt, f_cnt, GOLD, spacing=3)
            text(d, (64, 205), KICKER, f_kick, GOLD, spacing=4)
            q = ROUNDS[k][0]
            fq = f_q
            while d.textlength(q, font=fq) > W - 120:
                fq = font(INTER_BLACK, fq.size - 6)
            text(d, (60, 280), q, fq)
            # Wahl: erst oben, dann unten leuchtet (Hook: Beat 2/3, Runde: Beat 1/2)
            b0 = 2 if first else 1
            lit_top = b0 * BEAT <= u < (b0 + 1) * BEAT
            lit_bot = (b0 + 1) * BEAT <= u < (b0 + 2) * BEAT
            fly = 1.0 if first else ease(u / 0.22)
            (top_n, top_l), (bot_n, bot_l) = cards[k]
            tc = top_l if lit_top else top_n
            bc = bot_l if lit_bot else bot_n
            ox = int((1 - fly) * -W)
            base.alpha_composite(tc, (CX - (tc.width - CW) // 2 + ox, TOP_Y - (tc.height - CH) // 2))
            base.alpha_composite(bc, (CX - (bc.width - CW) // 2 - ox, BOT_Y - (bc.height - CH) // 2))
            # ODER-Badge mit Puls auf jedem Beat
            ph = (u % BEAT) / BEAT
            r = int(78 + 10 * (1 - ease(min(1, ph / 0.3))))
            cy0 = (TOP_Y + CH + BOT_Y) // 2
            d.ellipse((W // 2 - r, cy0 - r, W // 2 + r, cy0 + r), fill=GOLD + (255,), outline=(0, 0, 0, 255), width=8)
            ow = d.textlength("ODER", font=f_oder)
            text(d, (W // 2 - ow / 2, cy0 - 30), "ODER", f_oder, (0, 0, 0))
            if not first and u < 0.06:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - u / 0.06)))))
        else:
            u = t - t_end
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.22)
            text(d, (52, 400), END[0], f_end1, alpha=fa(0))
            text(d, (52, 550), END[1], f_end1, GOLD, alpha=fa(1))
            text(d, (52, 700), END[2], f_end1, GOLD, alpha=fa(1))
            text(d, (62, 930), END[3], f_end3, alpha=fa(2) * 0.9)
            text(d, (62, 988), END[4], f_end3, alpha=fa(2) * 0.9)
            a = fa(3)
            if a > 0:
                d.rounded_rectangle((52, 1110, W - 52, 1400), radius=26, fill=GOLD + (int(255 * a),))
                text(d, (92, 1145), END[5], f_send, (0, 0, 0), alpha=a)
                text(d, (92, 1225), END[6], f_send, (0, 0, 0), alpha=a)
                text(d, (92, 1315), END[7], f_vote, (0, 0, 0), alpha=a)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "dies-oder-das.mp4"))
