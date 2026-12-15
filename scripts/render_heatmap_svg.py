"""Render the cached public contribution calendar as an animated SVG."""
import json
from datetime import date
from pathlib import Path

PALETTE = ["#122038", "#0e5a7a", "#0aa4c8", "#19d3f0", "#8af7ff"]


def main() -> None:
    source = Path("data/contributions.json")
    data = json.loads(source.read_text(encoding="utf-8"))
    days = data["days"]
    if not days:
        raise SystemExit("El archivo de contribuciones no contiene días.")
    # Align the rolling year to Sunday and cap the view at the latest 53 weeks.
    first = date.fromisoformat(days[0]["date"])
    start = date.fromordinal(first.toordinal() - (first.weekday() + 1) % 7)
    last = date.fromisoformat(days[-1]["date"])
    by_date = {item["date"]: item for item in days}
    cell, gap, left, top = 11, 4, 41, 48
    columns = min(53, (last - start).days // 7 + 1)
    width, height = 860, 190  # same width as header.svg so the edges line up
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><rect width="100%" height="100%" rx="12" fill="#0a1020" stroke="#22d3ee" stroke-opacity=".45"/>', '<style>text{font-family:monospace;fill:#7f93b2;font-size:11px}.day{filter:drop-shadow(0 0 2px rgba(34,211,238,.25))}.day{opacity:0;animation:reveal .3s ease forwards}@keyframes reveal{to{opacity:1}}</style>', f'<text x="{left}" y="23" fill="#e6f6ff">{data["username"]} · contributions in the last year</text>']
    seen_months = set()
    for week in range(columns):
        week_start = date.fromordinal(start.toordinal() + week * 7)
        month_key = (week_start.year, week_start.month)
        if month_key not in seen_months:
            seen_months.add(month_key)
            parts.append(f'<text x="{left + week * (cell + gap)}" y="40">{week_start.strftime("%b")}</text>')
    for weekday, label in ((0, "Sun"), (2, "Tue"), (4, "Thu")):
        parts.append(f'<text x="{left - 29}" y="{top + weekday * (cell + gap) + 9}">{label}</text>')
    for week in range(columns):
        for row in range(7):
            current = date.fromordinal(start.toordinal() + week * 7 + row)
            record = by_date.get(current.isoformat())
            if record is None:
                continue
            weekday = (current.weekday() + 1) % 7
            x, y = left + week * (cell + gap), top + weekday * (cell + gap)
            level = max(0, min(4, int(record["level"])))
            delay = (week + weekday) * 0.018
            title = f'{record["count"]} contributions on {record["date"]}'
            parts.append(f'<rect class="day" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{PALETTE[level]}" style="animation-delay:{delay:.3f}s"><title>{title}</title></rect>')
    total = sum(int(day["count"]) for day in days)
    footer_y = height - 14
    parts.append(f'<text x="{left}" y="{footer_y}" fill="#e6f6ff">{total:,} contributions</text><text x="{width - 114}" y="{footer_y}">Less</text>')
    for i, color in enumerate(PALETTE):
        parts.append(f'<rect x="{width - 79 + i * 14}" y="{height - 24}" width="10" height="10" rx="2" fill="{color}"/>')
    parts.append("</svg>")
    Path("contrib-heatmap-live.svg").write_text("\n".join(parts), encoding="utf-8")
    print("Generado contrib-heatmap-live.svg")


if __name__ == "__main__":
    main()
