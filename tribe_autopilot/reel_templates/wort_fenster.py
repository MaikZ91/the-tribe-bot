"""Wort-Fenster-Reel (19.12.2026, Coffee-Walk-Vorschau): Frage-Hook ab Frame 0 ("Sonntag
schon was vor?") ueber einem echten Gruppenfoto, dann Beat-Cut: je zwei Beats ein neues
Community-Foto in einer abgerundeten Karte (nie Vollbild, nichts hochgezogen), darunter
ein grosses Wort in Kupfer (KAFFEE. / LAUFEN. / QUATSCHEN. / NEUE LEUTE.) mit Zaehler
1/4 ... 4/4 und Blitz auf jedem Schnitt. Ende: Coffee-Walk-Karte ohne Uhrzeit (Treffpunkt
steht in der Community) + Sende-Kasten. Format "wort-fenster", Design "wort-fenster-kupfer".

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=41.43 REEL_BEAT=0.4644 \
  python tribe_autopilot/reel_templates/wort_fenster.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.4644"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

HOOK_PHOTO = ("gruppe-altstadt-2.jpg", 0.45, False)
HOOK_BEATS = 4
HOOK = ("Sonntag", "schon was", "vor?")
ITEMS = [("cafe-tisch-gruppe.jpg", 0.45, False, "KAFFEE."),
         ("wandern-selfie-wald.jpg", 0.40, True, "LAUFEN."),
         ("bar-tisch-gespraech.jpg", 0.45, False, "QUATSCHEN."),
         ("rooftop-vier.jpg", 0.40, False, "NEUE LEUTE.")]
ITEM_BEATS = 2
END_HOLD = 3.4

CARD = (90, 230, 990, 930)           # 900 x 700


def card_frames(name, cy, bw):
    cw, ch = CARD[2] - CARD[0], CARD[3] - CARD[1]
    im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw=bw)
    s = max(cw / im.width, ch / im.height)
    assert s <= 1.05, f"{name} wuerde hochgezogen ({s:.2f})"
    return [cover(im, cw, ch, zoom=1.0 + 0.06 * z / 24, cy=cy) for z in range(25)]


def main(out):
    f_tag = font(OSWALD, 38, 600)
    f_hook = font(INTER_BLACK, 132)
    f_word = font(OSWALD, 150, 700)
    f_cnt = font(OSWALD, 44, 600)
    f_small = font(INTER_REG, 40)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 160)
    f_endb = font(INTER_BOLD, 46)
    f_end3 = font(INTER_REG, 44)
    f_cta = font(INTER_BLACK, 62)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    cw, ch = CARD[2] - CARD[0], CARD[3] - CARD[1]
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=34, fill=255)
    hook_ph = card_frames(*HOOK_PHOTO)
    item_ph = [card_frames(n, cy, bw) for n, cy, bw, _ in ITEMS]

    t_hook = HOOK_BEATS * BEAT
    seg = ITEM_BEATS * BEAT
    t_list = t_hook + len(ITEMS) * seg
    total = int((t_list + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_list:
            base.alpha_composite(logo_s, (70, 70))
            text(d, (210, 92), "THE TRIBE · COFFEE WALK · MORGEN", f_tag, GOLD, spacing=4)

            if t < t_hook:
                frames, v, dur = hook_ph, t, t_hook
            else:
                u = t - t_hook
                k = min(len(ITEMS) - 1, int(u / seg))
                v = u - k * seg
                frames, dur = item_ph[k], seg
            z = min(24, int(v / dur * 24))
            ph = frames[z].convert("RGBA")
            ph.putalpha(mask)
            dy = 0 if t < t_hook else int((1 - ease(v / 0.16)) * 60)
            base.alpha_composite(ph, (CARD[0], CARD[1] + dy))
            d.rounded_rectangle((CARD[0], CARD[1] + dy, CARD[2], CARD[3] + dy), radius=34,
                                outline=GOLD + (120,), width=3)

            if t < t_hook:
                for j, line in enumerate(HOOK):
                    text(d, (CARD[0], CARD[3] + 50 + j * 150), line, f_hook,
                         GOLD if j == 2 else (255, 255, 255))
            else:
                word = ITEMS[k][3]
                a = ease(v / 0.12)
                text(d, (CARD[0], CARD[3] + 70), word, f_word, GOLD, alpha=a)
                text(d, (CARD[0], CARD[3] + 290), f"{k + 1} / {len(ITEMS)}", f_cnt, alpha=0.7)
                for j in range(len(ITEMS)):
                    x = CARD[0] + 150 + j * 70
                    col = GOLD + (255,) if j <= k else (255, 255, 255, 60)
                    d.rounded_rectangle((x, CARD[3] + 310, x + 50, CARD[3] + 320), radius=5, fill=col)
                if v < 0.06:
                    base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - v / 0.06)))))
        else:
            u = t - t_list
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 400), "MORGEN · SONNTAG", f_end1, GOLD, alpha=fa(0), spacing=3)
            text(d, (52, 480), "Coffee", f_end2, alpha=fa(0))
            text(d, (52, 655), "Walk.", f_end2, GOLD, alpha=fa(0.5))
            text(d, (62, 870), "Kaffee holen, laufen, neue Leute.", f_endb, alpha=fa(1))
            text(d, (62, 935), "Bielefeld & Münster · kostenlos", f_end3, alpha=fa(1.5) * 0.85)
            text(d, (62, 1040), "Treffpunkt in der Community", f_cta, alpha=fa(2))
            text(d, (62, 1120), "Link in Bio", f_cta, GOLD, alpha=fa(2))
            a = fa(3)
            d.rounded_rectangle((62, 1250, 1018, 1400), radius=26, outline=GOLD + (int(160 * a),), width=3)
            text(d, (100, 1296), "Schick das deiner Sonntags-Person.", f_small, alpha=a * 0.95)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "coffee-walk-wort-fenster.mp4"))
