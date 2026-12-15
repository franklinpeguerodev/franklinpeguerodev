"""Render a streak/stats card from the cached public contribution calendar (no external service)."""
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path


def fmt(d: date) -> str:
    return f"{d.strftime('%b')} {d.day}"


def fmt_month(d: date) -> str:
    return f"{d.strftime('%b')} {d.year}"


def main() -> None:
    data = json.loads(Path("data/contributions.json").read_text(encoding="utf-8"))
    days = sorted(data["days"], key=lambda item: item["date"])
    if not days:
        raise SystemExit("El archivo de contribuciones no contiene días.")
    counts = {date.fromisoformat(d["date"]): int(d["count"]) for d in days}
    first, last = min(counts), max(counts)
    total = sum(counts.values())

    # Longest streak of consecutive days with contributions.
    best_len, best_end, run, run_start = 0, None, 0, None
    day = first
    while day <= last:
        if counts.get(day, 0) > 0:
            run = run + 1 if run else 1
            run_start = run_start if run > 1 else day
            if run > best_len:
                best_len, best_end, best_start = run, day, run_start
        else:
            run = 0
        day += timedelta(days=1)

    # Current streak: today may still be empty, so start from yesterday in that case.
    cursor = last if counts.get(last, 0) > 0 else last - timedelta(days=1)
    cur_len, cur_end = 0, cursor
    while counts.get(cursor, 0) > 0:
        cur_len += 1
        cursor -= timedelta(days=1)
    cur_start = cursor + timedelta(days=1)

    best_day = max(counts, key=lambda d: counts[d])
    months = Counter()
    for d, c in counts.items():
        months[d.strftime("%b")] += c
    top_month, top_month_count = months.most_common(1)[0]

    cur_range = f"{fmt(cur_start)} - {fmt(cur_end)}" if cur_len else "—"
    best_range = f"{fmt(best_start)} - {fmt(best_end)}" if best_len else "—"
    w, h = 415, 298
    circ = 2 * 3.14159265 * 34
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="{w}" height="{h}" rx="12" fill="#0a1020" stroke="#22d3ee" stroke-opacity=".45"/>
<style>text{{font-family:monospace;text-anchor:middle}}.title{{fill:#22d3ee;font-size:16px;font-weight:bold;text-anchor:start}}
.big{{fill:#22d3ee;font-size:28px;font-weight:bold}}.lab{{fill:#e6f6ff;font-size:12px}}.dt{{fill:#7f93b2;font-size:11px}}
.cur{{fill:#ffffff;font-size:32px;font-weight:bold}}.curlab{{fill:#8af7ff;font-size:12px;font-weight:bold}}
.ring{{stroke-dasharray:{circ:.1f};stroke-dashoffset:{circ:.1f};animation:draw 1.2s ease forwards;transform:rotate(-90deg);transform-origin:207px 108px}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}</style>
<text class="title" x="28" y="36">&lt;/&gt; Contribution Streak</text>
<line x1="138" y1="68" x2="138" y2="204" stroke="#1e3a5f"/><line x1="277" y1="68" x2="277" y2="204" stroke="#1e3a5f"/>
<text class="big" x="69" y="116">{total:,}</text><text class="lab" x="69" y="170">Last 12 months</text><text class="dt" x="69" y="190">{fmt_month(first)} - {fmt_month(last)}</text>
<circle cx="207" cy="108" r="34" fill="none" stroke="#12203a" stroke-width="5"/>
<circle class="ring" cx="207" cy="108" r="34" fill="none" stroke="#22d3ee" stroke-width="5" stroke-linecap="round"/>
<rect x="195" y="62" width="24" height="18" fill="#0a1020"/>
<path d="M207 62 C211 68 216 70 216 77 A9 9 0 0 1 198 77 C198 70 203 68 207 62 Z" fill="#8af7ff"/>
<text class="cur" x="207" y="119">{cur_len}</text><text class="curlab" x="207" y="170">Current Streak</text><text class="dt" x="207" y="190">{cur_range}</text>
<text class="big" x="346" y="116">{best_len}</text><text class="lab" x="346" y="170">Longest Streak</text><text class="dt" x="346" y="190">{best_range}</text>
<line x1="28" y1="224" x2="{w - 28}" y2="224" stroke="#1e3a5f"/>
<text class="lab" x="118" y="252">Best day</text><text class="dt" x="118" y="272">{counts[best_day]} contributions · {fmt(best_day)}</text>
<text class="lab" x="297" y="252">Top month</text><text class="dt" x="297" y="272">{top_month} · {top_month_count:,} contributions</text>
</svg>'''
    Path("streak-card.svg").write_text(svg, encoding="utf-8")
    print(f"Generado streak-card.svg: total {total}, actual {cur_len}, mayor {best_len}")


if __name__ == "__main__":
    main()
