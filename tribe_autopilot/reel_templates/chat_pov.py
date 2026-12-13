"""Chat-POV-Reel (04.12.2026): ein Gruppenchat, in den im Takt Nachrichten und echte
Fotos ploppen; am Ende eine Info-Karte. Format "chat-pov", Design "chat-dark-gold".

Fotos sitzen als Bild-Nachrichten (~620 px breit) im Chat -> immer verkleinert, scharf.
Nachrichten sind ein illustrierter POV-Dialog, keine echten Personen/Namen.

Aufruf (Musik vorher mit tribe_autopilot/musik_holen.py holen):
  REEL_MUSIC=/pfad.mp3 REEL_MUSIC_START=82.308 REEL_BEAT=0.4644 \
  python tribe_autopilot/reel_templates/chat_pov.py <ausgabe.mp4>
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dinner_for_6 import BD, FPS, GOLD, H, INTER_BLACK, INTER_BOLD, INTER_REG, OSWALD, TA, W, ease, font, grade

BEAT = float(os.environ.get("REEL_BEAT", "0.4644"))
MUSIC = os.environ.get("REEL_MUSIC", "")
MSTART = float(os.environ.get("REEL_MUSIC_START", "0"))
STEP = 2                                  # Beats pro Nachricht

HOOK_TAG = "HEUTE · WEEKEND STARTER"
HOOK = "Freitag, 19:04."
MSGS = [("L", "img:rooftop-vier.jpg"),
        ("L", "Heute Abend jemand Bock rauszugehen?"),
        ("R", "Bin neu hier und kenn noch keinen"),
        ("L", "Perfekt. Heute ist Weekend Starter!"),
        ("L", "img:party-selfie-1.jpg"),
        ("L", "Neue Leute, rausgehen, feiern. Du musst niemanden kennen."),
        ("L", "img:kneipe-selfie-gruppe.jpg"),
        ("R", "Okay. Bin dabei!"),
        ("L", "Ort & Uhrzeit stehen in der Community")]
END_LINES = ("Heute ist", "Weekend Starter", "Starte mit The Tribe ins Wochenende.")

PANEL = (48, 330, W - 48, 1500)           # Chat-Fenster (unten 20 % frei)
GREY, DARK = (38, 38, 40), (14, 14, 16)


def rounded(img, r):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=r, fill=255)
    out = img.convert("RGBA")
    out.putalpha(m)
    return out


def wrap(d, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def bubble(side, content, f):
    if content.startswith("img:"):
        im = grade(Image.open(os.path.join(TA, "images", content[4:])).convert("RGB"))
        w = 620
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        if im.height > 700:
            im = im.crop((0, (im.height - 700) // 2, w, (im.height - 700) // 2 + 700))
        im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=2))
        b = Image.new("RGBA", (w + 16, im.height + 16), GREY + (255,) if side == "L" else GOLD + (255,))
        b = rounded(b, 38)
        b.alpha_composite(rounded(im, 30), (8, 8))
        return b
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = wrap(d, content, f, 640)
    tw = max(d.textlength(l, font=f) for l in lines)
    lh = 60
    b = Image.new("RGBA", (int(tw) + 64, lh * len(lines) + 44), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b)
    bd.rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=38, fill=GREY if side == "L" else GOLD)
    for k, l in enumerate(lines):
        bd.text((32, 22 + k * lh), l, font=f, fill=(255, 255, 255) if side == "L" else (12, 12, 12))
    return b


def text(d, xy, s, f, fill=(255, 255, 255), alpha=1.0, anchor="la", spacing=0):
    if alpha <= 0:
        return
    col = tuple(fill[:3]) + (int(255 * alpha),)
    if spacing:
        x, y = xy
        for c in s:
            d.text((x, y), c, font=f, fill=col, anchor=anchor)
            x += d.textlength(c, font=f) + spacing
    else:
        d.text(xy, s, font=f, fill=col, anchor=anchor)


def main(out):
    f_msg = font(INTER_BOLD, 42)
    f_tag = font(OSWALD, 36, 600)
    f_hook = font(INTER_BLACK, 104)
    f_head = font(INTER_BOLD, 38)
    f_sub = font(INTER_REG, 28)
    f_end1 = font(OSWALD, 64, 600)
    f_end2 = font(INTER_BLACK, 132)
    f_end3 = font(INTER_REG, 44)
    f_endb = font(INTER_BOLD, 44)
    f_cta = font(INTER_BLACK, 64)
    logo = Image.open(os.path.join(BD, "logo.png")).convert("RGBA")
    av = Image.new("RGBA", (84, 84), (0, 0, 0, 255))
    lg = logo.resize((64, int(logo.height * 64 / logo.width)), Image.LANCZOS)
    av.alpha_composite(lg, (10, (84 - lg.height) // 2))
    av = rounded(av, 42)
    logo_big = logo.resize((200, int(logo.height * 200 / logo.width)), Image.LANCZOS)

    bubbles = [(s, bubble(s, c, f_msg)) for s, c in MSGS]
    gap = 22
    top = PANEL[1] + 130
    times = [max(0, k - 1) * STEP * BEAT for k in range(len(MSGS))]   # Foto + erste Nachricht ab Frame 0
    t_end = times[-1] + 2.2 * STEP * BEAT
    total = int((t_end + 3.4) * FPS)
    bottom_limit = PANEL[3] - 40

    tmp = tempfile.mkdtemp()
    for i in range(total):
        t = i / FPS
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(base)
        if t < t_end:
            text(d, (60, 112), HOOK_TAG, f_tag, GOLD, spacing=5)
            text(d, (54, 160), HOOK, f_hook)
            d.rounded_rectangle(PANEL, radius=44, fill=DARK, outline=(60, 60, 60), width=2)
            # Kopf des Chats
            base.alpha_composite(av, (PANEL[0] + 30, PANEL[1] + 22))
            text(d, (PANEL[0] + 132, PANEL[1] + 30), "THE TRIBE · Community", f_head)
            typing = int(t / 0.3) % 4
            text(d, (PANEL[0] + 132, PANEL[1] + 76), "schreibt" + "." * typing, f_sub, (150, 150, 150))
            d.line((PANEL[0], PANEL[1] + 126, PANEL[2], PANEL[1] + 126), fill=(50, 50, 50), width=2)
            # Nachrichten stapeln, bei Ueberlauf weich nach oben scrollen
            vis = [k for k in range(len(MSGS)) if t >= times[k]]
            ys, y = [], top + 20
            for k in vis:
                ys.append(y)
                y += bubbles[k][1].height + gap
            over = max(0, y - gap - bottom_limit)
            # weich: Ueberlauf der vorigen Nachricht -> aktueller
            prev_y = top + 20 + sum(bubbles[k][1].height + gap for k in vis[:-1]) if vis else top
            prev_over = max(0, prev_y - gap - bottom_limit)
            u = (t - times[vis[-1]]) if vis else 1
            scroll = prev_over + (over - prev_over) * ease(u / 0.22)
            chat = Image.new("RGBA", (PANEL[2] - PANEL[0] - 4, PANEL[3] - PANEL[1] - 130), (0, 0, 0, 0))
            for k, yy in zip(vis, ys):
                side, b = bubbles[k]
                a = 1.0 if times[k] == 0 else ease((t - times[k]) / 0.15)
                s = 0.85 + 0.15 * a
                bb = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))), Image.LANCZOS) if s < 0.999 else b
                if a < 1:
                    bb = bb.copy()
                    bb.putalpha(bb.getchannel("A").point(lambda v: int(v * a)))
                x = 26 if side == "L" else chat.width - 26 - bb.width
                cy = int(yy - top - scroll)
                chat.alpha_composite(bb, (x, max(-bb.height, cy)) if cy > -bb.height else (x, -bb.height))
            base.alpha_composite(chat, (PANEL[0] + 2, PANEL[1] + 128))
        else:
            u = t - t_end
            if u < 0.08:
                pass
            base.alpha_composite(logo_big, (60, 110))

            def fa(beats):
                return ease((u - beats * BEAT) / 0.25)
            text(d, (60, 520), END_LINES[0].upper(), f_end1, alpha=fa(0), spacing=3)
            text(d, (52, 600), END_LINES[1].split(" ", 1)[0], f_end2, alpha=fa(0))
            text(d, (52, 750), END_LINES[1].split(" ", 1)[-1], f_end2, GOLD, alpha=fa(1))
            text(d, (60, 930), END_LINES[2], f_end3, alpha=fa(2))
            text(d, (60, 1000), "Bielefeld & Münster · kostenlos", f_endb, alpha=fa(2) * 0.85)
            text(d, (60, 1150), "Community: Link in Bio", f_cta, alpha=fa(3))
            text(d, (60, 1240), "Schick das der Person, die mitkommt.", f_end3, alpha=fa(3) * 0.8)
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
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(TA, "footage", "weekend-starter-chat.mp4"))
