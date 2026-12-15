"""Render a "Most Used Languages" card from the bytes of code across all owned repos."""
import json
import os
from collections import Counter
from pathlib import Path

import requests

USERNAME = json.loads(Path("data/contributions.json").read_text(encoding="utf-8"))["username"]
TOP = 5
INCLUDE_FORKS = False
EXCLUDE_LANGS = set()  # e.g. {"HTML", "CSS"}
EXCLUDE_REPOS = {USERNAME}  # the profile repo itself only holds generated art
COLORS = ["#22d3ee", "#2f6bff", "#2dd4bf", "#60a5fa", "#8af7ff"]
API = "https://api.github.com"


def session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"Accept": "application/vnd.github+json", "User-Agent": "profile-languages"})
    token = os.getenv("GITHUB_TOKEN")
    if token:
        s.headers["Authorization"] = f"Bearer {token}"
    return s


def fetch_totals() -> Counter:
    s, totals, page = session(), Counter(), 1
    while True:
        r = s.get(f"{API}/users/{USERNAME}/repos", params={"per_page": 100, "page": page, "type": "owner"}, timeout=30)
        r.raise_for_status()
        repos = r.json()
        if not repos:
            return totals
        for repo in repos:
            if (repo["fork"] and not INCLUDE_FORKS) or repo["name"] in EXCLUDE_REPOS:
                continue
            langs = s.get(repo["languages_url"], timeout=30)
            langs.raise_for_status()
            for name, size in langs.json().items():
                if name not in EXCLUDE_LANGS:
                    totals[name] += size
        page += 1


def main() -> None:
    totals = fetch_totals()
    private = Path("data/private-languages.json")  # made locally by private_languages_local.py
    if private.exists():
        for name, size in json.loads(private.read_text(encoding="utf-8")).items():
            if name not in EXCLUDE_LANGS:
                totals[name] += size
    grand = sum(totals.values())
    if not grand:
        raise SystemExit("No se encontró código en los repos.")
    top = totals.most_common(TOP)
    width, left, bar_w, row_h = 415, 28, 359, 44  # same size as streak-card.svg (415x298)
    height = 64 + len(top) * row_h + 14
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" rx="12" fill="#0a1020" stroke="#22d3ee" stroke-opacity=".45"/>',
        '<style>text{font-family:monospace}.t{fill:#22d3ee;font-size:16px;font-weight:bold}.n{fill:#e6f6ff;font-size:13px}.p{fill:#7f93b2;font-size:13px}'
        '.b{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow .8s ease forwards}'
        '@keyframes grow{to{transform:scaleX(1)}}</style>',
        f'<text class="t" x="{left}" y="36">&lt;/&gt; Most Used Languages</text>',
    ]
    for i, (name, size) in enumerate(top):
        pct = size / grand * 100
        y = 64 + i * row_h
        fill_w = max(6, bar_w * pct / 100)
        color = COLORS[i % len(COLORS)]
        parts.append(
            f'<text class="n" x="{left}" y="{y + 12}">{name}</text>'
            f'<text class="p" x="{left + bar_w}" y="{y + 12}" text-anchor="end">{pct:.1f}%</text>'
            f'<rect x="{left}" y="{y + 20}" width="{bar_w}" height="7" rx="3.5" fill="#1b2a45"/>'
            f'<rect class="b" style="animation-delay:{i * 0.12:.2f}s" x="{left}" y="{y + 20}" width="{fill_w:.1f}" height="7" rx="3.5" fill="{color}"/>'
        )
    parts.append("</svg>")
    Path("languages.svg").write_text("\n".join(parts), encoding="utf-8")
    print("Generado languages.svg:", ", ".join(f"{n} {s / grand * 100:.1f}%" for n, s in top))


if __name__ == "__main__":
    main()
