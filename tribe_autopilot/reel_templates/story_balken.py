"""Story-Balken-Reel (06.12.2026): sieht aus wie eine Instagram-Story von innen – oben laufen
Fortschrittsbalken, je Balken eine Foto-Karte (echte Community-Fotos, abgerundet, nie Vollbild),
darunter eine Zeile im Datumsstempel-Look. Hook ab Frame 0. Am Ende Info-Karte.
Format "story-balken", Design "film-datum-gold". Erstes Thema: "Heute ist Coffee Walk" (Sonntag).

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=53.04 REEL_BEAT=0.5341 \
  python tribe_autopilot/reel_templates/story_balken.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5341"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"

HOOK = ("Heute ist", "Coffee Walk.")
TAG = "THE TRIBE · COFFEE WALK"
# (Foto, cy, s/w, Zeile, Datumsstempel)
SEGS = [("wandern-selfie-wald.jpg", 0.40, False, "Raus aus der Bude.", "06 12 '26"),
        ("gruppe-altstadt-fest.jpg", 0.45, False, "Neue Leute. Ganz entspannt.", "06 12 '26"),
        ("rooftop-gruppe.jpg", 0.45, False, "Allein kommen? Gerne.", "06 12 '26"),
        ("wandern-gruppe-ausblick.jpg", 0.45, True, "Kaffee, laufen, quatschen.", "06 12 '26")]
SEG_BEATS = 4
END_HOLD = 3.4
END = ("SONNTAG", "Coffee", "Walk.", "Kaffee, Spaziergang, neue Leute.",
       "Bielefeld & Münster · kostenlos", "Treffpunkt in der Community", "Link in Bio",
       "Schick das deiner Sonntags-Begleitung.")

CARD = (90, 560, 990, 1460)      # Foto-Karte 900x900


def main(out):
    f_hook = font(INTER_BLACK, 128)
    f_line = font(INTER_BOLD, 58)
    f_stamp = font(MONO, 40)
    f_tag = font(OSWALD, 38, 600)
    f_end1 = font(OSWALD, 64, 600)
    f_end2 = font(INTER_BLACK, 150)
    f_end3 = font(INTER_REG, 44)
    f_endb = font(INTER_BOLD, 44)
    f_cta = font(INTER_BLACK, 64)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((130, int(logo.height * 130 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    cw, ch = CARD[2] - CARD[0], CARD[3] - CARD[1]
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=34, fill=255)
    photos = []
    for name, cy, bw, _, _ in SEGS:
        im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw=bw)
        photos.append([cover(im, cw, ch, zoom=1.0 + 0.06 * z / 24, cy=cy) for z in range(25)])

    seg_len = SEG_BEATS * BEAT
    t_end = len(SEGS) * seg_len
    total = int((t_end + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            k = min(len(SEGS) - 1, int(t / seg_len))
            u = t - k * seg_len
            # Fortschrittsbalken
            n, gap, x0, x1, y = len(SEGS), 12, 54, W - 54, 70
            bwid = (x1 - x0 - gap * (n - 1)) / n
            for j in range(n):
                bx = x0 + j * (bwid + gap)
                d.rounded_rectangle((bx, y, bx + bwid, y + 8), radius=4, fill=(255, 255, 255, 70))
                p = 1.0 if j < k else (u / seg_len if j == k else 0.0)
                if p > 0:
                    d.rounded_rectangle((bx, y, bx + max(8, bwid * p), y + 8), radius=4, fill=GOLD + (255,))
            base.alpha_composite(logo_s, (54, 112))
            text(d, (210, 128), TAG, f_tag, GOLD, spacing=4)
            # Hook steht ab Frame 0
            text(d, (50, 230), HOOK[0], f_hook)
            text(d, (50, 380), HOOK[1], f_hook, GOLD)
            # Foto-Karte mit leichtem Push-in, Einschub von rechts beim Segmentwechsel
            z = min(24, int(u / seg_len * 24))
            ph = photos[k][z].convert("RGBA")
            ph.putalpha(mask)
            dx = int((1 - ease(u / 0.18)) * 140) if k > 0 else 0
            base.alpha_composite(ph, (CARD[0] + dx, CARD[1]))
            d.rounded_rectangle((CARD[0] + dx, CARD[1], CARD[2] + dx, CARD[3]), radius=34,
                                outline=GOLD + (110,), width=3)
            # Datumsstempel unten rechts in der Karte (Film-Look, orange-gold)
            st = SEGS[k][4]
            sw = d.textlength(st, font=f_stamp)
            text(d, (CARD[2] + dx - sw - 34, CARD[3] - 76), st, f_stamp, (255, 170, 90), alpha=0.92)
            # Zeile unter der Karte
            a = ease((u - 0.05) / 0.2)
            text(d, (CARD[0], CARD[3] + 46), SEGS[k][3], f_line, alpha=a)
            if k > 0 and u < 0.06:   # Blitz-Schnitt
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - u / 0.06)))))
        else:
            u = t - t_end
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 470), END[0], f_end1, GOLD, alpha=fa(0), spacing=3)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "coffee-walk-story-balken.mp4"))
