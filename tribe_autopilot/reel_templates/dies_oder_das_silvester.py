"""Dies-oder-das, Silvester-Ausgabe (T77, 29.12.2026): eine Frage pro Runde, das gewaehlte Foto bleibt in Farbe
und waechst, das andere wird schwarz-weiss und schrumpft ("Wahl" im Beat). Unten laeuft ein goldener Balken bis zur 12.
Aufruf wie dies_oder_das.py (REEL_MUSIC, REEL_MUSIC_START, REEL_BEAT)."""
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

KICKER = "SILVESTER:"
ROUNDS = [("Essen oder feiern?", ("dinner-gruppe-bar.jpg", 0.55), ("party-selfie-1.jpg", 0.45)),
          ("Band oder DJ?", ("creative-circle-band.jpg", 0.50), ("dj-pult-gruppe.jpg", 0.45)),
          ("Aperol oder Bier?", ("anstossen-aperitif.jpg", 0.45), ("kneipe-selfie-gruppe.jpg", 0.35)),
          ("Früh heim oder Letzter?", ("bar-selfie-zwei.jpg", 0.45), ("club-drei-freunde.jpg", 0.35))]
HOOK_BEATS, ROUND_BEATS, END_BEATS = 6, 4, 6
END = ("Egal was.", "Hauptsache", "nicht allein.", "Noch keinen Plan für Silvester?",
       "Frag in der Community · Link in Bio", "Schick das deiner", "Silvester-Gruppe.", "Was wählt ihr?")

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

    def card(name, cy, on):
        im = Image.open(os.path.join(TA, "images", name)).convert("RGB")
        assert min(im.size[0] / CW, im.size[1] / CH) >= 1.0, f"{name} zu klein fuer die Karte"
        c = cover(grade(im, bw=not on), CW, CH, cy=cy).convert("RGBA")
        c.putalpha(mask)
        b = 10
        fr = Image.new("RGBA", (CW + 2 * b, CH + 2 * b), (0, 0, 0, 0))
        ImageDraw.Draw(fr).rounded_rectangle((0, 0, CW + 2 * b - 1, CH + 2 * b - 1), radius=26 + b,
                                             fill=GOLD + (255,) if on else (255, 255, 255, 60))
        fr.alpha_composite(c, (b, b))
        return fr

    def put(base, pair, on, cx, cy, kick=0.0):
        """on 0..1: small b/w -> large colour"""
        im = pair[1] if on > 0.5 else pair[0]
        z = 0.86 + 0.14 * on + 0.035 * kick * on
        im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS)
        x, y = int(cx - im.width / 2), int(cy - im.height / 2)
        if x < 0:
            im = im.crop((-x, 0, im.width, im.height)); x = 0
        if im.width and x < W:
            base.alpha_composite(im, (x, y))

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
            fly = 1.0 if first else ease(u / 0.22)
            # gold bar runs towards midnight
            d.rounded_rectangle((60, 412, W - 60, 420), radius=4, fill=(62, 62, 62, 255))
            d.rounded_rectangle((60, 412, 60 + max(10, int((W - 120) * t / t_end)), 420), radius=4, fill=GOLD + (255,))
            # first beat both in colour, then the choice swings top -> bottom
            def swing(beat):
                return ease((u - beat * BEAT) / 0.16)
            on_t = 1 - swing(b0 + 1)
            on_b = 1 - swing(b0) + swing(b0 + 1)
            ox = int((1 - fly) * W)
            kick = 1 - ease(min(1, (u % BEAT) / BEAT / 0.6))
            put(base, cards[k][0], max(0, min(1, on_t)), W / 2 - ox, TOP_Y + CH / 2, kick)
            put(base, cards[k][1], max(0, min(1, on_b)), W / 2 + ox, BOT_Y + CH / 2, kick)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "dies-oder-das-silvester.mp4"))
