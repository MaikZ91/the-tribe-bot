"""Lernschleife des Tribe-Creative-Directors (Maik 04.12.2026: "der soll sich tracken,
Zahlen holen, sich verbessern ... welche Hooks, Formate, Designs gut ankommen").

Liest data/insights_latest.json (frisch per Insights-Lauf), verbindet jede Zeile mit
ihrer Spec (Felder format, design, konzept, hook_style, hook, music, variable/variant)
und schreibt data/scoreboard.md: je Dimension Mittelwerte von Reichweite, Watch-Ratio,
Sends/Reichweite, Saves/Reichweite, Follows, dazu Top/Flop-Posts und was noch nie
getestet wurde.

  python tribe_autopilot/lernen.py            # schreibt data/scoreboard.md und gibt sie aus
"""
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

HOME = Path(__file__).resolve().parent
DATA = HOME / "data"
POSTS = HOME / "posts"
DIMS = [("format", "Format"), ("design", "Design / Look"), ("konzept", "Konzept"), ("hook_style", "Hook-Art"), ("feature", "App-Feature"),
        ("music", "Musik"), ("topic", "Thema"), ("type", "Typ")]
SINCE = "2026-12-04"   # neuer Look + Lernschleife; aeltere Posts zaehlen als Altdaten


def spec(pid):
    p = POSTS / f"{pid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def rate(r, k):
    return (r.get(k) or 0) / r["reach"] if r.get("reach") else None


def agg(rows):
    def m(vals):
        v = [x for x in vals if x is not None]
        return round(mean(v), 3) if v else None
    return {"n": len(rows), "reach": m([r.get("reach") for r in rows]), "watch": m([r.get("watch_ratio") for r in rows]),
            "sends": m([rate(r, "shares") for r in rows]), "saves": m([rate(r, "saved") for r in rows]),
            "follows": m([r.get("follows") for r in rows])}


def fmt(v, pct=False):
    if v is None:
        return "–"
    return f"{v * 100:.1f} %" if pct else (f"{v:.0f}" if v >= 10 else f"{v:.2f}")


def main():
    snap = json.loads((DATA / "insights_latest.json").read_text(encoding="utf-8"))
    rows = []
    for r in snap["posts"]:
        s = spec(r["post_id"])
        r = {**r, **{k: s.get(k) for k in ("design", "konzept", "feature") if s.get(k)}}
        r.setdefault("design", s.get("design") or ("alt-kupfer" if (r.get("local_date") or "") < SINCE else None))
        if r.get("music") in (None, "original", "bed") and s.get("music"):
            r["music"] = s["music"].split(" (")[0]   # echter Track aus der Spec statt "original"
        if isinstance(r.get("music"), str) and r["music"].startswith("track:"):
            r["music"] = r["music"][6:]
        rows.append(r)
    neu = [r for r in rows if (r.get("local_date") or "") >= SINCE]
    L = [f"# Scoreboard THE TRIBE (Stand {snap.get('generated_at', snap.get('date'))})", "",
         f"{len(rows)} Posts mit Zahlen, davon {len(neu)} seit {SINCE} (neuer Look + Lernschleife).",
         "Sends = Shares/Reichweite (stärkstes Signal für Nicht-Follower), Watch = Ø Watchtime/Länge.",
         "Wenige Posts je Gruppe = Tendenz, keine Regel. Ab n ≥ 3 je Gruppe als Beleg nutzen.", ""]
    for key, label in DIMS:
        groups = defaultdict(list)
        for r in rows:
            if r.get(key):
                groups[str(r[key])].append(r)
        if not groups:
            continue
        L += [f"## {label}", "", "| " + label + " | n | Ø Reichweite | Ø Watch | Sends | Saves | Ø Follows |",
              "|---|---|---|---|---|---|---|"]
        for g, rs in sorted(groups.items(), key=lambda kv: -(agg(kv[1])["reach"] or 0)):
            a = agg(rs)
            L.append(f"| {g} | {a['n']} | {fmt(a['reach'])} | {fmt(a['watch'])} | {fmt(a['sends'], True)} | "
                     f"{fmt(a['saves'], True)} | {fmt(a['follows'])} |")
        L.append("")
    ranked = sorted(rows, key=lambda r: -(r.get("reach") or 0))
    L += ["## Top 5 (Reichweite)", ""] + [f"- {r['post_id']}: {r.get('reach')} · Hook „{(r.get('hook') or '')[:60]}“ · "
                                          f"{r.get('format')}/{r.get('design')} · {r.get('permalink')}" for r in ranked[:5]]
    L += ["", "## Flop 5 (Reichweite)", ""] + [f"- {r['post_id']}: {r.get('reach')} · {r.get('format')}/{r.get('design')}"
                                              for r in ranked[-5:]]
    out = "\n".join(L) + "\n"
    (DATA / "scoreboard.md").write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
