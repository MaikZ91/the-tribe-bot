"""Ticket-Abriss-Reel (12.12.2026, Coffee-Walk-Vorschau): Ein goldenes Ticket
"COFFEE WALK · SONNTAG" steht ab Frame 0 im Bild, darunter der POV-Hook. Im Beat reisst
der Abschnitt an der Perforation ab und faellt, die Goldflaeche reisst auf und gibt ein
Fenster mit echten Community-Fotos frei (Filmkorn + Datumsstempel). Danach wechselt das
Foto im Beat, darunter je ein Wort. Fotos nur als Karte, nie hochgezogen.
Format "ticket-abriss", Design "ticket-film-gold".

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=9.971 REEL_BEAT=0.4992 \
  python tribe_autopilot/reel_templates/ticket_abriss.py <ausgabe.mp4>
"""
import math
import os
import random
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, cover, ease, font, grade, text

BEAT = float(os.environ.get("REEL_BEAT", "0.4992"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))

STAMP = "13 12 26"
# (Foto, cy, s/w, Wort, Beats)
SEGS = [("cafe-tisch-gruppe.jpg", 0.45, False, "Kaffee.", 5),
        ("wandern-selfie-wald.jpg", 0.40, False, "Laufen.", 3),
        ("gruppe-altstadt-2.jpg", 0.45, True, "Quatschen.", 3),
        ("rooftop-vier.jpg", 0.40, False, "Neue Leute.", 3)]
TEAR_AT = 2  # Beats bis zum Abriss
END_HOLD = 3.4
END = ("SONNTAG · MORGEN", "Coffee", "Walk.", "Kaffee holen, laufen, quatschen.",
       "Allein kommen ausdrücklich erlaubt.", "Bielefeld & Münster · kostenlos",
       "Treffpunkt in der Community", "Link in Bio",
       "Schick das der Person, die morgen mitläuft.")

TX0, TX1 = 90, 990                 # Ticket
TY0, PERF, TY1 = 250, 1000, 1170   # oben, Perforation, unten (Abschnitt)
WIN = (130, 290, 950, 960)         # Fotofenster 820 x 670
DARK = (24, 22, 20)
NOTCH = 30


def zigzag(x0, x1, y, amp, step, rnd):
    pts, x = [], x0
    while x < x1:
        pts.append((x, y + rnd.uniform(-amp, amp)))
        x += step
    pts.append((x1, y))
    return pts


def main(out):
    rnd = random.Random(13)
    f_tag = font(OSWALD, 38, 600)
    f_face1 = font(INTER_BLACK, 190)
    f_face2 = font(OSWALD, 44, 600)
    f_stub1 = font(OSWALD, 58, 700)
    f_stub2 = font(OSWALD, 32, 500)
    f_stamp = font(OSWALD, 40, 500)
    f_pov = font(OSWALD, 54, 600)
    f_l1 = font(INTER_BLACK, 100)
    f_end1 = font(OSWALD, 60, 600)
    f_end2 = font(INTER_BLACK, 150)
    f_end3 = font(INTER_REG, 44)
    f_endb = font(INTER_BOLD, 44)
    f_cta = font(INTER_BLACK, 62)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    logo_s = logo.resize((120, int(logo.height * 120 / logo.width)), Image.LANCZOS)
    logo_b = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    ww, wh = WIN[2] - WIN[0], WIN[3] - WIN[1]
    wmask = Image.new("L", (ww, wh), 0)
    ImageDraw.Draw(wmask).rounded_rectangle((0, 0, ww - 1, wh - 1), radius=20, fill=255)
    photos = []
    for name, cy, bw, *_ in SEGS:
        im = grade(Image.open(os.path.join(TA, "images", name)).convert("RGB"), bw=bw)
        s = max(ww / im.width, wh / im.height)
        assert s <= 1.05, f"{name} wuerde hochgezogen ({s:.2f})"
        photos.append([cover(im, ww, wh, zoom=1.0 + 0.05 * z / 24, cy=cy) for z in range(25)])
    grains = []
    for _ in range(6):
        g = Image.effect_noise((ww // 2, wh // 2), 40).resize((ww, wh)).convert("L")
        grains.append(g)

    # Goldflaeche ueber dem Fenster (vor dem Abriss)
    face = Image.new("RGBA", (ww, wh), GOLD + (255,))
    fd = ImageDraw.Draw(face)
    text(fd, (40, 40), "THE TRIBE PRÄSENTIERT", f_face2, (20, 16, 12), spacing=4)
    text(fd, (30, 150), "COFFEE", f_face1, (20, 16, 12))
    text(fd, (30, 340), "WALK.", f_face1, (20, 16, 12))
    text(fd, (40, wh - 90), "SONNTAG · 13.12 · KOSTENLOS", f_face2, (20, 16, 12), spacing=3)
    face.putalpha(wmask)
    tear = zigzag(0, ww, wh * 0.52, 26, 34, rnd)
    m_top = Image.new("L", (ww, wh), 0)
    ImageDraw.Draw(m_top).polygon([(0, 0), (ww, 0)] + tear[::-1], fill=255)
    top = face.copy()
    top.putalpha(Image.composite(face.getchannel("A"), Image.new("L", (ww, wh), 0), m_top))
    bot = face.copy()
    m_bot = Image.eval(m_top, lambda v: 255 - v)
    bot.putalpha(Image.composite(face.getchannel("A"), Image.new("L", (ww, wh), 0), m_bot))

    # Abschnitt (Stub)
    sw, sh = TX1 - TX0, TY1 - PERF
    stub = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stub)
    sd.rounded_rectangle((0, -40, sw - 1, sh - 1), radius=30, fill=DARK + (255,), outline=GOLD + (200,), width=3)
    sd.ellipse((-NOTCH, -NOTCH, NOTCH, NOTCH), fill=(0, 0, 0, 0))
    sd.ellipse((sw - NOTCH, -NOTCH, sw + NOTCH, NOTCH), fill=(0, 0, 0, 0))
    text(sd, (50, 38), "SONNTAG · 13.12", f_stub1, GOLD, spacing=3)
    text(sd, (52, 112), "ADMIT ONE · ALLEIN KOMMEN ERLAUBT", f_stub2, (255, 255, 255), spacing=3, alpha=0.75)
    torn_edge = zigzag(TX0, TX1, PERF, 7, 22, rnd)

    starts, t = [], 0.0
    for sg in SEGS:
        starts.append(t)
        t += sg[4] * BEAT
    t_end = t
    t_tear = TEAR_AT * BEAT
    total = int((t_end + END_HOLD) * FPS)
    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            k = max(j for j in range(len(SEGS)) if starts[j] <= t)
            u = t - starts[k]
            seg_len = SEGS[k][4] * BEAT
            torn = t >= t_tear
            base.alpha_composite(logo_s, (70, 70))
            text(d, (210, 92), "THE TRIBE · COFFEE WALK", f_tag, GOLD, spacing=4)
            # leichtes Wackeln des Tickets bis zum Abriss
            wob = int(4 * math.sin(t * 22)) if t_tear - 0.35 < t < t_tear else 0
            ox = wob
            # Ticketkoerper
            if not torn:
                d.rounded_rectangle((TX0 + ox, TY0, TX1 + ox, PERF + 40), radius=30, fill=DARK + (255,),
                                    outline=GOLD + (200,), width=3)
            else:
                d.rounded_rectangle((TX0, TY0, TX1, PERF), radius=30, fill=DARK + (255,), outline=GOLD + (200,), width=3)
                d.rectangle((TX0, PERF - 30, TX1, PERF + 12), fill=DARK + (255,))
                d.line([(TX0, TY0 + 30), (TX0, PERF)], fill=GOLD + (200,), width=3)
                d.line([(TX1, TY0 + 30), (TX1, PERF)], fill=GOLD + (200,), width=3)
                d.polygon([(TX0 - 2, PERF + 14)] + [(x, y + 6) for x, y in torn_edge] + [(TX1 + 2, PERF + 14)],
                          fill=(0, 0, 0, 255))
            # Fotofenster
            z = min(24, int(u / seg_len * 24))
            ph = photos[k][z].convert("RGBA")
            g = grains[i % len(grains)]
            ph = Image.blend(ph, Image.merge("RGBA", (g, g, g, Image.new("L", g.size, 255))), 0.06)
            ph.putalpha(wmask)
            pd = ImageDraw.Draw(ph)
            text(pd, (ww - 230, wh - 70), STAMP, f_stamp, (255, 150, 60), spacing=2, alpha=0.9)
            base.alpha_composite(ph, (WIN[0] + ox, WIN[1]))
            # Goldflaeche: zu bis Abriss, dann reisst sie auf
            if t < t_tear:
                base.alpha_composite(face, (WIN[0] + ox, WIN[1]))
            elif t < t_tear + 0.5:
                q = ease((t - t_tear) / 0.5)
                a = int(255 * (1 - q))
                for half, sign, ang in ((top, -1, 7), (bot, 1, -6)):
                    hh = half.rotate(ang * q, resample=Image.BICUBIC, expand=False)
                    al = hh.getchannel("A").point(lambda v: v * a // 255)
                    hh.putalpha(al)
                    base.alpha_composite(hh, (WIN[0], WIN[1] + int(sign * 520 * q)))
            # Perforation (vor dem Abriss)
            if not torn:
                for x in range(TX0 + 40, TX1 - 30, 28):
                    d.line((x + ox, PERF, x + 14 + ox, PERF), fill=GOLD + (170,), width=3)
                d.ellipse((TX0 - NOTCH + ox, PERF - NOTCH, TX0 + NOTCH + ox, PERF + NOTCH), fill=(0, 0, 0, 255))
                d.ellipse((TX1 - NOTCH + ox, PERF - NOTCH, TX1 + NOTCH + ox, PERF + NOTCH), fill=(0, 0, 0, 255))
                base.alpha_composite(stub, (TX0 + ox, PERF))
            elif t < t_tear + 0.7:
                q = (t - t_tear) / 0.7
                st = stub.rotate(-18 * q, resample=Image.BICUBIC, expand=True)
                al = st.getchannel("A").point(lambda v: int(v * (1 - q)))
                st.putalpha(al)
                base.alpha_composite(st, (TX0 + int(60 * q), PERF + int(700 * q * q)))
            # Text unter dem Ticket
            if t < t_tear:
                text(d, (TX0, 1215), "POV:", f_pov, GOLD, spacing=3)
                text(d, (TX0, 1285), "Morgen ist", f_l1)
                text(d, (TX0, 1395), "Coffee Walk.", f_l1, GOLD)
            else:
                ts = t_tear if k == 0 else starts[k]
                a = ease((t - ts - 0.04) / 0.18)
                text(d, (TX0, 1215), "MORGEN · COFFEE WALK", f_pov, GOLD, spacing=3, alpha=a)
                text(d, (TX0, 1285), SEGS[k][3], f_l1, alpha=a)
            if (k > 0 and u < 0.06) or (t_tear <= t < t_tear + 0.06):
                uu = u if k > 0 else t - t_tear
                base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - uu / 0.06)))))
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "coffee-walk-ticket-abriss.mp4"))
