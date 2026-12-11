"""Flip-Uhr-Reel (11.12.2026): Eine Klappziffern-Uhr laeuft durch den Freitagabend
(19:58 -> 00:47). Bei jedem Zeitsprung klappen die Ziffern im Beat um, darunter wechselt
eine Foto-Karte mit einem echten Community-Foto (abgerundet, nie Vollbild, keine Querfotos
hochgezogen) und ein Wort. Hook ab Frame 0: Uhr + "Heute ist Weekend Starter.".
Format "flip-uhr", Design "flipclock-gold".

Die Uhrzeiten erzaehlen den Abend und sind KEINE Eventzeit (die steht in der Community).

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=48.994 REEL_BEAT=0.5224 \
  python tribe_autopilot/reel_templates/flip_uhr.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5224"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

DAY = "FREITAG"
# (Uhrzeit, Foto, cy, s/w, Zeile 1, Zeile 2 (gold), Beats)
SEGS = [("19:58", "party-rock-geste.jpg", 0.35, False, "Heute ist", "Weekend Starter.", 4),
        ("20:41", "anstossen-aperitif.jpg", 0.40, False, "Neue Leute.", "", 3),
        ("21:36", "party-selfie-1.jpg", 0.45, False, "Connecten.", "", 3),
        ("23:12", "club-drei-freunde.jpg", 0.45, True, "Rausgehen.", "", 3),
        ("00:47", "gitarre-live.jpg", 0.40, False, "Feiern.", "", 3)]
END_HOLD = 3.4
END = ("FREITAG · HEUTE", "Weekend", "Starter.", "Starte mit The Tribe ins Wochenende.",
       "Neue Leute · rausgehen · feiern", "Bielefeld & Münster · kostenlos",
       "Ort & Uhrzeit in der Community", "Link in Bio",
       "Schick das der Person, die heute mitkommt.")

CARD = (90, 520, 990, 1290)          # 900 x 770
TILE_W, TILE_H, TILE_Y = 190, 230, 230
TILE_X = [70, 280, 610, 820]          # HH : MM
FLIP = 0.16                           # s


def tile(d, x, y, ch, f, squash=1.0):
    d.rounded_rectangle((x, y, x + TILE_W, y + TILE_H), radius=22, fill=(24, 22, 20, 255))
    if squash > 0.02:
        img = Image.new("RGBA", (TILE_W, TILE_H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(img)
        l, t_, r, b = dd.textbbox((0, 0), ch, font=f)
        dd.text(((TILE_W - (r - l)) / 2 - l, (TILE_H - (b - t_)) / 2 - t_), ch, font=f, fill=(255, 255, 255, 255))
        nh = max(1, int(TILE_H * squash))
        img = img.resize((TILE_W, nh), Image.LANCZOS)
        d._image.alpha_composite(img, (x, y + (TILE_H - nh) // 2))
    d.line((x, y + TILE_H // 2, x + TILE_W, y + TILE_H // 2), fill=(0, 0, 0, 255), width=5)
    d.rounded_rectangle((x, y, x + TILE_W, y + TILE_H), radius=22, outline=GOLD + (90,), width=2)


def main(out):
    f_dig = font(OSWALD, 200, 700)
    f_day = font(OSWALD, 40, 600)
    f_tag = font(OSWALD, 38, 600)
    f_l1 = font(INTER_BLACK, 104)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 150)
    f_end3 = font(INTER_REG, 44)
    f_endb = font(INTER_BOLD, 44)
    f_cta = font(INTER_BLACK, 62)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    cw, ch = CARD[2] - CARD[0], CARD[3] - CARD[1]
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=34, fill=255)
    photos = []
    for _, name, cy, bw, *_ in SEGS:
        im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw=bw)
        s = max(cw / im.width, ch / im.height)
        assert s <= 1.05, f"{name} wuerde hochgezogen ({s:.2f})"
        photos.append([cover(im, cw, ch, zoom=1.0 + 0.05 * z / 24, cy=cy) for z in range(25)])

    starts, t = [], 0.0
    for sg in SEGS:
        starts.append(t)
        t += sg[6] * BEAT
    t_end = t
    total = int((t_end + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            k = max(j for j in range(len(SEGS)) if starts[j] <= t)
            u = t - starts[k]
            seg_len = SEGS[k][6] * BEAT
            base.alpha_composite(logo_s, (70, 70))
            text(d, (210, 92), "THE TRIBE · WEEKEND STARTER", f_tag, GOLD, spacing=4)
            text(d, (72, 170), DAY, f_day, (255, 255, 255), spacing=8, alpha=0.75)
            cur = SEGS[k][0].replace(":", "")
            prev = SEGS[k - 1][0].replace(":", "") if k > 0 else cur
            for j, x in enumerate(TILE_X):
                if k > 0 and cur[j] != prev[j] and u < FLIP:
                    q = u / FLIP
                    ch_, sq = (prev[j], 1 - q * 2) if q < 0.5 else (cur[j], (q - 0.5) * 2)
                    tile(d, x, TILE_Y, ch_, f_dig, max(0.0, sq))
                else:
                    tile(d, x, TILE_Y, cur[j], f_dig)
            for cy_ in (TILE_Y + 75, TILE_Y + 155):
                d.ellipse((537, cy_, 557, cy_ + 20), fill=GOLD + (255,))
            z = min(24, int(u / seg_len * 24))
            ph = photos[k][z].convert("RGBA")
            ph.putalpha(mask)
            dy = int((1 - ease(u / 0.2)) * 90) if k > 0 else 0
            base.alpha_composite(ph, (CARD[0], CARD[1] + dy))
            d.rounded_rectangle((CARD[0], CARD[1] + dy, CARD[2], CARD[3] + dy), radius=34,
                                outline=GOLD + (120,), width=3)
            a = 1.0 if k == 0 else ease((u - 0.04) / 0.18)
            text(d, (CARD[0], CARD[3] + 34), SEGS[k][4], f_l1, alpha=a)
            if SEGS[k][5]:
                text(d, (CARD[0], CARD[3] + 150), SEGS[k][5], f_l1, GOLD, alpha=a)
            if k > 0 and u < 0.06:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - u / 0.06)))))
        else:
            u = t - t_end
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 440), END[0], f_end1, GOLD, alpha=fa(0), spacing=3)
            text(d, (52, 520), END[1], f_end2, alpha=fa(0))
            text(d, (52, 690), END[2], f_end2, GOLD, alpha=fa(0.5))
            text(d, (62, 900), END[3], f_endb, alpha=fa(1))
            text(d, (62, 965), END[4], f_end3, alpha=fa(1.5) * 0.85)
            text(d, (62, 1025), END[5], f_end3, alpha=fa(1.5) * 0.85)
            text(d, (62, 1150), END[6], f_cta, alpha=fa(2.5))
            text(d, (62, 1230), END[7], f_cta, GOLD, alpha=fa(2.5))
            text(d, (62, 1350), END[8], f_end3, alpha=fa(3.5) * 0.9)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "weekend-starter-flip-uhr.mp4"))
