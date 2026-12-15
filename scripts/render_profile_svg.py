"""Render the whole profile as ONE panel (profile.svg): header, heatmap, languages and streak."""
import json
import os
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import requests

W, H, PAD = 860, 626, 28
NAME = "Franklin Peguero"
TAGLINE = "Developer · C# · Java · Building useful things"
PALETTE = ["#122038", "#0e5a7a", "#0aa4c8", "#19d3f0", "#8af7ff"]
LANG_COLORS = ["#22d3ee", "#2f6bff", "#2dd4bf", "#60a5fa", "#8af7ff"]
TOP, INCLUDE_FORKS, EXCLUDE_LANGS = 5, False, set()
API = "https://api.github.com"

# Vertical layout: where each section starts.
Y_HEAT, Y_COLS = 128, 332


def fmt(d: date) -> str:
    return f"{d.strftime('%b')} {d.day}"


def fmt_month(d: date) -> str:
    return f"{d.strftime('%b')} {d.year}"


# ---------------------------------------------------------------- data
def load_days(data: dict) -> dict:
    days = sorted(data["days"], key=lambda item: item["date"])
    if not days:
        raise SystemExit("El archivo de contribuciones no contiene días.")
    return days


def fetch_languages(username: str) -> Counter:
    s = requests.Session()
    s.headers.update({"Accept": "application/vnd.github+json", "User-Agent": "profile-languages"})
    if os.getenv("GITHUB_TOKEN"):
        s.headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    totals, page = Counter(), 1
    while True:
        r = s.get(f"{API}/users/{username}/repos", params={"per_page": 100, "page": page, "type": "owner"}, timeout=30)
        r.raise_for_status()
        repos = r.json()
        if not repos:
            break
        for repo in repos:
            if (repo["fork"] and not INCLUDE_FORKS) or repo["name"] == username:
                continue
            langs = s.get(repo["languages_url"], timeout=30)
            langs.raise_for_status()
            for name, size in langs.json().items():
                if name not in EXCLUDE_LANGS:
                    totals[name] += size
        page += 1
    private = Path("data/private-languages.json")  # made locally by private_languages_local.py
    if private.exists():
        for name, size in json.loads(private.read_text(encoding="utf-8")).items():
            if name not in EXCLUDE_LANGS:
                totals[name] += size
    return totals


# ------------------------------------------------------------ sections
def header_section() -> tuple[str, str]:
    chars = len(TAGLINE)
    text_w = chars * 8.5
    x0 = (W - text_w) / 2
    css = (
        ".name{font-size:40px;font-weight:bold;fill:url(#g);letter-spacing:1px}.tag{font-size:14px;fill:#e6f6ff}"
        f".clip{{animation:typing 8s steps({chars},end) infinite}}@keyframes typing{{0%{{width:0}}45%,90%{{width:{text_w:.1f}px}}100%{{width:0}}}}"
        f".cur{{animation:move 8s steps({chars},end) infinite,blink 1s steps(1) infinite}}"
        f"@keyframes move{{0%{{transform:translateX(0)}}45%,90%{{transform:translateX({text_w:.1f}px)}}100%{{transform:translateX(0)}}}}"
        "@keyframes blink{50%{opacity:0}}"
    )
    svg = (
        f'<clipPath id="type"><rect class="clip" x="{x0:.1f}" y="88" height="30" width="0"/></clipPath>'
        f'<text class="name" x="{W / 2}" y="64" text-anchor="middle">{NAME}</text>'
        f'<text class="tag" x="{x0:.1f}" y="108" textLength="{text_w:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#type)">{TAGLINE}</text>'
        f'<rect class="cur" x="{x0 + 3:.1f}" y="95" width="8" height="16" fill="#22d3ee"/>'
    )
    return css, svg


def heatmap_section(days: list, username: str) -> str:
    by_date = {item["date"]: item for item in days}
    first, last = date.fromisoformat(days[0]["date"]), date.fromisoformat(days[-1]["date"])
    start = date.fromordinal(first.toordinal() - (first.weekday() + 1) % 7)
    columns = min(53, (last - start).days // 7 + 1)
    left, right = PAD + 34, 24
    pitch = (W - left - right) / columns
    cell = pitch - 4
    top = Y_HEAT + 56
    parts = [f'<text class="h" x="{PAD}" y="{Y_HEAT + 32}">&lt;/&gt; Contributions</text>',
             f'<text class="sm" x="{PAD + 184}" y="{Y_HEAT + 32}">{username} · contributions in the last year</text>']
    seen = set()
    for week in range(columns):
        wk = date.fromordinal(start.toordinal() + week * 7)
        if (wk.year, wk.month) not in seen:
            seen.add((wk.year, wk.month))
            parts.append(f'<text class="sm" x="{left + week * pitch:.1f}" y="{Y_HEAT + 52}">{wk.strftime("%b")}</text>')
    for weekday, label in ((0, "Sun"), (2, "Tue"), (4, "Thu")):
        parts.append(f'<text class="sm" x="{PAD}" y="{top + weekday * pitch + cell - 1:.1f}">{label}</text>')
    for week in range(columns):
        for row in range(7):
            cur = date.fromordinal(start.toordinal() + week * 7 + row)
            rec = by_date.get(cur.isoformat())
            if rec is None:
                continue
            wd = (cur.weekday() + 1) % 7
            level = max(0, min(4, int(rec["level"])))
            delay = (week + wd) * 0.018
            parts.append(
                f'<rect class="day" x="{left + week * pitch:.1f}" y="{top + wd * pitch:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" '
                f'fill="{PALETTE[level]}" style="animation-delay:{delay:.3f}s"><title>{rec["count"]} contributions on {rec["date"]}</title></rect>')
    foot = top + 7 * pitch + 14
    parts.append(f'<text class="sm" x="{PAD}" y="{foot:.1f}">Less</text>')
    for i, color in enumerate(PALETTE):
        parts.append(f'<rect x="{PAD + 30 + i * 14}" y="{foot - 9:.1f}" width="10" height="10" rx="2" fill="{color}"/>')
    parts.append(f'<text class="sm" x="{PAD + 30 + 5 * 14 + 4}" y="{foot:.1f}">More</text>')
    return "".join(parts)


def languages_section(totals: Counter) -> str:
    grand = sum(totals.values())
    if not grand:
        raise SystemExit("No se encontró código en los repos.")
    col_w, bar_w, row_h = W / 2, W / 2 - PAD * 2, 44
    parts = [f'<text class="h" x="{PAD}" y="{Y_COLS + 36}">&lt;/&gt; Most Used Languages</text>']
    for i, (name, size) in enumerate(totals.most_common(TOP)):
        pct, y = size / grand * 100, Y_COLS + 64 + i * row_h
        parts.append(
            f'<text class="lab" x="{PAD}" y="{y + 12}">{name}</text>'
            f'<text class="sm end" x="{PAD + bar_w:.1f}" y="{y + 12}" style="font-size:13px">{pct:.1f}%</text>'
            f'<rect x="{PAD}" y="{y + 20}" width="{bar_w:.1f}" height="7" rx="3.5" fill="#1b2a45"/>'
            f'<rect class="bar" style="animation-delay:{i * 0.12:.2f}s" x="{PAD}" y="{y + 20}" width="{max(6, bar_w * pct / 100):.1f}" height="7" rx="3.5" fill="{LANG_COLORS[i % 5]}"/>')
    return "".join(parts)


def streak_section(days: list) -> tuple[str, str]:
    counts = {date.fromisoformat(d["date"]): int(d["count"]) for d in days}
    first, last, total = min(counts), max(counts), sum(counts.values())
    best_len, best_start, best_end, run, run_start = 0, None, None, 0, None
    day = first
    while day <= last:
        if counts.get(day, 0) > 0:
            run += 1
            run_start = day if run == 1 else run_start
            if run > best_len:
                best_len, best_start, best_end = run, run_start, day
        else:
            run = 0
        day += timedelta(days=1)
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
    top_month, top_count = months.most_common(1)[0]

    x0, col = W / 2, W / 2
    c1, c2, c3 = x0 + col * 0.17, x0 + col * 0.5, x0 + col * 0.83
    cy = Y_COLS + 114
    circ = 2 * 3.14159265 * 34
    cur_range = f"{fmt(cur_start)} - {fmt(cur_end)}" if cur_len else "—"
    best_range = f"{fmt(best_start)} - {fmt(best_end)}" if best_len else "—"
    css = (f".ring{{stroke-dasharray:{circ:.1f};stroke-dashoffset:{circ:.1f};animation:draw 1.2s ease forwards;"
           f"transform:rotate(-90deg);transform-origin:{c2:.1f}px {cy}px}}@keyframes draw{{to{{stroke-dashoffset:0}}}}")
    svg = (
        f'<text class="h" x="{x0 + PAD}" y="{Y_COLS + 36}">&lt;/&gt; Contribution Streak</text>'
        f'<line x1="{x0 + col / 3:.1f}" y1="{Y_COLS + 72}" x2="{x0 + col / 3:.1f}" y2="{Y_COLS + 208}" stroke="#1e3a5f"/>'
        f'<line x1="{x0 + col * 2 / 3:.1f}" y1="{Y_COLS + 72}" x2="{x0 + col * 2 / 3:.1f}" y2="{Y_COLS + 208}" stroke="#1e3a5f"/>'
        f'<text class="big mid" x="{c1:.1f}" y="{Y_COLS + 122}">{total:,}</text>'
        f'<text class="lab mid" x="{c1:.1f}" y="{Y_COLS + 176}">Last 12 months</text>'
        f'<text class="sm mid" x="{c1:.1f}" y="{Y_COLS + 196}">{fmt_month(first)} - {fmt_month(last)}</text>'
        f'<circle cx="{c2:.1f}" cy="{cy}" r="34" fill="none" stroke="#12203a" stroke-width="5"/>'
        f'<circle class="ring" cx="{c2:.1f}" cy="{cy}" r="34" fill="none" stroke="#22d3ee" stroke-width="5" stroke-linecap="round"/>'
        f'<rect x="{c2 - 12:.1f}" y="{cy - 46}" width="24" height="18" fill="#0a1020"/>'
        f'<path d="M{c2:.1f} {cy - 46} C{c2 + 4:.1f} {cy - 40} {c2 + 9:.1f} {cy - 38} {c2 + 9:.1f} {cy - 31} A9 9 0 0 1 {c2 - 9:.1f} {cy - 31} C{c2 - 9:.1f} {cy - 38} {c2 - 4:.1f} {cy - 40} {c2:.1f} {cy - 46} Z" fill="#8af7ff"/>'
        f'<text class="num mid" x="{c2:.1f}" y="{cy + 11}">{cur_len}</text>'
        f'<text class="curlab mid" x="{c2:.1f}" y="{Y_COLS + 176}">Current Streak</text>'
        f'<text class="sm mid" x="{c2:.1f}" y="{Y_COLS + 196}">{cur_range}</text>'
        f'<text class="big mid" x="{c3:.1f}" y="{Y_COLS + 122}">{best_len}</text>'
        f'<text class="lab mid" x="{c3:.1f}" y="{Y_COLS + 176}">Longest Streak</text>'
        f'<text class="sm mid" x="{c3:.1f}" y="{Y_COLS + 196}">{best_range}</text>'
        f'<line x1="{x0 + PAD}" y1="{Y_COLS + 232}" x2="{W - PAD}" y2="{Y_COLS + 232}" stroke="#1e3a5f"/>'
        f'<text class="lab mid" x="{x0 + col * 0.27:.1f}" y="{Y_COLS + 258}">Best day</text>'
        f'<text class="sm mid" x="{x0 + col * 0.27:.1f}" y="{Y_COLS + 278}">{counts[best_day]} contributions · {fmt(best_day)}</text>'
        f'<text class="lab mid" x="{x0 + col * 0.73:.1f}" y="{Y_COLS + 258}">Top month</text>'
        f'<text class="sm mid" x="{x0 + col * 0.73:.1f}" y="{Y_COLS + 278}">{top_month} · {top_count:,} contributions</text>'
    )
    return css, svg


def main() -> None:
    data = json.loads(Path("data/contributions.json").read_text(encoding="utf-8"))
    days, username = load_days(data), data["username"]
    head_css, head_svg = header_section()
    streak_css, streak_svg = streak_section(days)
    css = (
        "text{font-family:monospace}.mid{text-anchor:middle}.end{text-anchor:end}"
        ".h{fill:#22d3ee;font-size:16px;font-weight:bold}.sm{fill:#7f93b2;font-size:11px}.lab{fill:#e6f6ff;font-size:12px}"
        ".big{fill:#22d3ee;font-size:28px;font-weight:bold}.num{fill:#fff;font-size:32px;font-weight:bold}"
        ".curlab{fill:#8af7ff;font-size:12px;font-weight:bold}"
        ".day{opacity:0;animation:reveal .3s ease forwards}@keyframes reveal{to{opacity:1}}"
        ".bar{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow .8s ease forwards}@keyframes grow{to{transform:scaleX(1)}}"
        + head_css + streak_css
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        '<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#60a5fa"/></linearGradient>'
        '<linearGradient id="d" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity="0"/><stop offset=".5" stop-color="#22d3ee"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="glow" cx=".5" cy="0" r=".6"><stop offset="0" stop-color="#22d3ee" stop-opacity=".16"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient></defs>'
        f'<style>{css}</style>'
        f'<rect width="{W}" height="{H}" rx="14" fill="#0a1020" stroke="#22d3ee" stroke-opacity=".45"/>'
        f'<rect width="{W}" height="{H}" rx="14" fill="url(#glow)"/>'
        + head_svg
        + f'<rect x="{PAD}" y="{Y_HEAT - 1}" width="{W - PAD * 2}" height="2" rx="1" fill="url(#d)"/>'
        + heatmap_section(days, username)
        + f'<rect x="{PAD}" y="{Y_COLS - 1}" width="{W - PAD * 2}" height="2" rx="1" fill="url(#d)"/>'
        + f'<line x1="{W / 2}" y1="{Y_COLS + 20}" x2="{W / 2}" y2="{H - 20}" stroke="#1e3a5f"/>'
        + languages_section(fetch_languages(username))
        + streak_svg
        + "</svg>"
    )
    Path("profile.svg").write_text(svg, encoding="utf-8")
    print("Generado profile.svg")


if __name__ == "__main__":
    main()
