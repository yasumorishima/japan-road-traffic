"""Draw the two explainer diagrams at the top of README.md, in a light and a dark version.

docs/figures/how_it_works_{light,dark}.svg: where the counts come from and where they go.
docs/figures/archive_vs_source_{light,dark}.svg: how far back the source API reaches and how far back this archive does.

The dates are passed on the command line so the drawing does not depend on the release listing:

    python scripts/explainer.py --today 2026-12-03 --hourly-since 2026-07-05 --five-min-since 2026-09-05
"""
import argparse
import datetime as dt
import pathlib
from xml.sax.saxutils import escape

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "figures"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

THEMES = {
    "light": dict(bg="#ffffff", text="#1f2328", muted="#59636e", card="#f6f8fa", line="#d1d9e0",
                  accent="#d4620b", accent_soft="#fbe3cf", grey="#8c959f", grey_soft="#e6e9ed"),
    "dark": dict(bg="#0d1117", text="#e6edf3", muted="#9198a1", card="#161b22", line="#3d444d",
                 accent="#f0883e", accent_soft="#4a2a12", grey="#7d8590", grey_soft="#262c36"),
}


def text(x, y, s, size=15, color="text", weight="normal", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{{{color}}}">{escape(s)}</text>')


def svg(width, height, body, t):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="{FONT}">'
            f'<rect width="{width}" height="{height}" rx="12" fill="{{bg}}"/>')
    return (head + body + "</svg>\n").format(**t)


def how_it_works():
    w, h = 920, 330
    cards = [
        ("1  On the road", ["About 2,000 counters on", "national highways and", "expressways count every", "passing vehicle."]),
        ("2  Government API", ["MLIT publishes the counts,", "but deletes 5-minute values", "after ~1 month and hourly", "values after ~3 months."]),
        ("3  This repository", ["Collects three times a day,", "every day, and keeps it all", "for good (GitHub Releases).", ""]),
        ("4  Kaggle dataset", ["Clean tables, English", "columns, updated daily.", "Open a notebook in the", "browser, no install."]),
    ]
    cw, ch, gap, top = 200, 150, 40, 30
    left = (w - 4 * cw - 3 * gap) // 2
    parts = []
    for i, (title, lines) in enumerate(cards):
        x = left + i * (cw + gap)
        hl = i == 2
        parts.append(f'<rect x="{x}" y="{top}" width="{cw}" height="{ch}" rx="10" '
                     f'fill="{{{"accent_soft" if hl else "card"}}}" stroke="{{{"accent" if hl else "line"}}}" stroke-width="{2 if hl else 1}"/>')
        parts.append(text(x + 16, top + 32, title, 17, "accent" if hl else "text", "bold"))
        for j, ln in enumerate(lines):
            parts.append(text(x + 16, top + 62 + j * 21, ln, 13.5, "muted"))
        if i < 3:
            ax = x + cw + 6
            ay = top + ch // 2
            parts.append(f'<path d="M{ax} {ay} h{gap - 16}" stroke="{{muted}}" stroke-width="2"/>')
            parts.append(f'<path d="M{ax + gap - 18} {ay - 6} l8 6 l-8 6" fill="none" stroke="{{muted}}" stroke-width="2"/>')
    # extra sources feeding the repository
    bx = left + 2 * (cw + gap)
    y0 = top + ch + 50
    parts.append(f'<path d="M{bx + cw // 2} {y0 - 8} v-40" stroke="{{muted}}" stroke-width="2" stroke-dasharray="4 4"/>')
    parts.append(f'<path d="M{bx + cw // 2 - 6} {y0 - 42} l6 -8 l6 8" fill="none" stroke="{{muted}}" stroke-width="2"/>')
    extra_w = 520
    ex = bx + cw // 2 - extra_w // 2
    parts.append(f'<rect x="{ex}" y="{y0}" width="{extra_w}" height="86" rx="10" fill="{{card}}" stroke="{{line}}"/>')
    parts.append(text(ex + 16, y0 + 28, "Also kept here", 15, "text", "bold"))
    parts.append(text(ex + 16, y0 + 52, "Weather: hourly rain, snow and temperature (JMA AMeDAS)", 13.5, "muted"))
    parts.append(text(ex + 16, y0 + 74, "Police detectors on ordinary roads: ~38,600 points, from 2017", 13.5, "muted"))
    return w, h, "".join(parts)


def archive_vs_source(today, hourly_since, five_since):
    w, h = 920, 320
    x0, x1 = 290, 880
    start = dt.date(today.year, hourly_since.month, 1)
    span = (today - start).days

    def px(d):
        return x0 + (x1 - x0) * (d - start).days / span

    rows = [
        ("Government API, 5-minute", today - dt.timedelta(days=30), "grey", "only the last ~1 month"),
        ("Government API, hourly", today - dt.timedelta(days=90), "grey", "only the last ~3 months"),
        ("This archive, 5-minute (Tokyo area)", five_since, "accent", f"since {five_since:%b %-d, %Y}, growing daily"),
        ("This archive, hourly (all Japan)", hourly_since, "accent", f"since {hourly_since:%b %-d, %Y}, growing daily"),
    ]
    parts = [text(24, 36, f"What is still available on {today:%b %-d, %Y}", 18, "text", "bold")]
    # month grid
    d = start
    while d <= today:
        x = px(d)
        parts.append(f'<path d="M{x:.1f} 58 V{58 + 4 * 46 + 8}" stroke="{{grey_soft}}" stroke-width="1"/>')
        parts.append(text(x + 4, 74, f"{d:%b}", 12.5, "muted"))
        d = dt.date(d.year + (d.month == 12), d.month % 12 + 1, 1)
    for i, (label, since, color, note) in enumerate(rows):
        y = 92 + i * 46
        parts.append(text(x0 - 14, y + 19, label, 13.5, "text", "normal", "end"))
        a, b = px(max(since, start)), px(today)
        parts.append(f'<rect x="{a:.1f}" y="{y}" width="{b - a:.1f}" height="28" rx="6" fill="{{{color}}}"/>')
        if a - x0 > 200:
            parts.append(text(a - 10, y + 19, note, 13, "muted", "normal", "end"))
        else:
            parts.append(text(a + 10, y + 19, note, 13, "bg", "bold"))
    parts.append(text(24, h - 22, "Anything older than the grey bars is gone from the source. Only this archive still has it.",
                      14, "muted"))
    return w, h, "".join(parts)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--today", required=True, type=dt.date.fromisoformat)
    p.add_argument("--hourly-since", required=True, type=dt.date.fromisoformat)
    p.add_argument("--five-min-since", required=True, type=dt.date.fromisoformat)
    a = p.parse_args()
    for name, (w, h, body) in {
        "how_it_works": how_it_works(),
        "archive_vs_source": archive_vs_source(a.today, a.hourly_since, a.five_min_since),
    }.items():
        for theme, t in THEMES.items():
            path = OUT / f"{name}_{theme}.svg"
            path.write_text(svg(w, h, body, t), encoding="utf-8")
            print("wrote", path.relative_to(OUT.parent.parent))


if __name__ == "__main__":
    main()
