"""Gaesteliste-Reel (18.12.2026): Der Hook widmet das Reel einer Person ("Fuer die Person,
die heute noch nichts vorhat."), damit der Sende-Grund schon im ersten Bild steht. Danach
fuellt sich eine schwarze Gaesteliste im Beat (Neue Leute / Connecten / Rausgehen / Feiern,
je mit goldenem Haken), darueber wechselt eine Foto-Karte mit echten Community-Fotos
(abgerundet, nie Vollbild, nichts hochgezogen). Die letzte Zeile bleibt offen: "+1 ____" =
die Person, der man das Reel schickt. Ende: Weekend-Starter-Headline + Community-CTA.
Format "gaesteliste", Design "gaesteliste-gold".

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=77.959 REEL_BEAT=0.5457 \
  python tribe_autopilot/reel_templates/gaesteliste.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.5457"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

HOOK_PHOTO = ("party-selfie-2.jpg", 0.45, False)
HOOK_BEATS = 4
HOOK = ("Für die Person,", "die heute noch", "nichts vorhat.")
# (Foto, cy, s/w, Eintrag)
ITEMS = [("bar-happy-hour-selfie.jpg", 0.45, False, "Neue Leute"),
         ("bar-selfie-zwei.jpg", 0.45, False, "Connecten"),
         ("gruppe-altstadt-hoch.jpg", 0.40, False, "Rausgehen"),
         ("dj-solo-sw.jpg", 0.35, True, "Feiern")]
ITEM_BEATS = 3
END_HOLD = 3.4

HOOK_CARD = (90, 300, 990, 1080)     # 900 x 780
CARD = (90, 240, 990, 800)           # 900 x 560
LIST_Y = 850
ROW_H = 104


def card_frames(name, cy, bw, box):
    cw, ch = box[2] - box[0], box[3] - box[1]
    im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw=bw)
    s = max(cw / im.width, ch / im.height)
    assert s <= 1.05, f"{name} wuerde hochgezogen ({s:.2f})"
    return [cover(im, cw, ch, zoom=1.0 + 0.05 * z / 24, cy=cy) for z in range(25)]


def rmask(box):
    cw, ch = box[2] - box[0], box[3] - box[1]
    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=34, fill=255)
    return m


def check(d, x, y, a):
    """Goldener Haken in einem Kreis."""
    if a <= 0:
        return
    col = GOLD + (int(255 * a),)
    d.ellipse((x, y, x + 64, y + 64), outline=col, width=4)
    d.line((x + 16, y + 34, x + 28, y + 46, x + 49, y + 20), fill=col, width=7, joint="curve")


def main(out):
    f_tag = font(OSWALD, 38, 600)
    f_hook = font(INTER_BLACK, 104)
    f_head = font(OSWALD, 40, 600)
    f_row = font(INTER_BLACK, 70)
    f_plus = font(INTER_BLACK, 70)
    f_small = font(INTER_REG, 40)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 150)
    f_endb = font(INTER_BOLD, 46)
    f_end3 = font(INTER_REG, 44)
    f_cta = font(INTER_BLACK, 62)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    hook_ph = card_frames(*HOOK_PHOTO, HOOK_CARD)
    hook_mask = rmask(HOOK_CARD)
    item_ph = [card_frames(n, cy, bw, CARD) for n, cy, bw, _ in ITEMS]
    mask = rmask(CARD)

    t_hook = HOOK_BEATS * BEAT
    t_list = t_hook + len(ITEMS) * ITEM_BEATS * BEAT
    total = int((t_list + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_list:
            base.alpha_composite(logo_s, (70, 70))
            text(d, (210, 92), "THE TRIBE · WEEKEND STARTER", f_tag, GOLD, spacing=4)
        if t < t_hook:
            z = min(24, int(t / t_hook * 24))
            ph = hook_ph[z].convert("RGBA")
            ph.putalpha(hook_mask)
            base.alpha_composite(ph, HOOK_CARD[:2])
            d.rounded_rectangle(HOOK_CARD, radius=34, outline=GOLD + (120,), width=3)
            for j, line in enumerate(HOOK):
                a = 1.0 if j == 0 else ease((t - j * BEAT) / 0.2)
                text(d, (HOOK_CARD[0], HOOK_CARD[3] + 40 + j * 122), line, f_hook,
                     GOLD if j == 2 else (255, 255, 255), alpha=max(a, 0.0))
        elif t < t_list:
            u = t - t_hook
            seg = ITEM_BEATS * BEAT
            k = min(len(ITEMS) - 1, int(u / seg))
            v = u - k * seg
            z = min(24, int(v / seg * 24))
            ph = item_ph[k][z].convert("RGBA")
            ph.putalpha(mask)
            dy = int((1 - ease(v / 0.2)) * 80)
            base.alpha_composite(ph, (CARD[0], CARD[1] + dy))
            d.rounded_rectangle((CARD[0], CARD[1] + dy, CARD[2], CARD[3] + dy), radius=34,
                                outline=GOLD + (120,), width=3)
            # Gaesteliste
            d.rounded_rectangle((70, LIST_Y, 1010, LIST_Y + 120 + 5 * ROW_H + 20), radius=28,
                                fill=(20, 18, 16, 255), outline=GOLD + (90,), width=2)
            text(d, (110, LIST_Y + 34), "GÄSTELISTE · FREITAG · HEUTE", f_head, GOLD, spacing=4)
            for j, (_, _, _, label) in enumerate(ITEMS):
                y = LIST_Y + 120 + j * ROW_H
                d.line((110, y + ROW_H - 8, 970, y + ROW_H - 8), fill=(255, 255, 255, 40), width=2)
                if j <= k:
                    a = 1.0 if j < k else ease((v - 0.05) / 0.18)
                    text(d, (110, y + 12), label, f_row, alpha=a)
                    check(d, 890, y + 16, a)
            y = LIST_Y + 120 + 4 * ROW_H
            text(d, (110, y + 12), "+1", f_plus, GOLD, alpha=0.35 if k < len(ITEMS) - 1 else 0.35 + 0.65 * ease(v / 0.3))
            d.line((240, y + 78, 960, y + 78), fill=(255, 255, 255, 70), width=3)
            if v < 0.06:
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - v / 0.06)))))
        else:
            u = t - t_list
            base.alpha_composite(logo_b, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (62, 400), "FREITAG · HEUTE", f_end1, GOLD, alpha=fa(0), spacing=3)
            text(d, (52, 480), "Weekend", f_end2, alpha=fa(0))
            text(d, (52, 650), "Starter.", f_end2, GOLD, alpha=fa(0.5))
            text(d, (62, 860), "Starte mit The Tribe ins Wochenende.", f_endb, alpha=fa(1))
            text(d, (62, 925), "Bielefeld & Münster · kostenlos", f_end3, alpha=fa(1.5) * 0.85)
            text(d, (62, 1040), "Ort & Uhrzeit in der Community", f_cta, alpha=fa(2))
            text(d, (62, 1120), "Link in Bio", f_cta, GOLD, alpha=fa(2))
            a = fa(3)
            d.rounded_rectangle((62, 1250, 1018, 1400), radius=26, outline=GOLD + (int(160 * a),), width=3)
            text(d, (100, 1280), "+1", f_plus, GOLD, alpha=a)
            text(d, (230, 1296), "Schick das deiner Person für heute.", f_small, alpha=a * 0.95)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "weekend-starter-gaesteliste.mp4"))
