"""Generate header.svg (animated title) and divider.svg (cyan gradient line)."""
from pathlib import Path

NAME = "Franklin Peguero"
TAGLINE = "Developer · C# · Java · Building useful things"
W, H = 860, 150


def main() -> None:
    chars = len(TAGLINE)
    text_w = chars * 8.5  # monospace 14px
    x0 = (W - text_w) / 2
    header = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#60a5fa"/></linearGradient>
<radialGradient id="glow" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#22d3ee" stop-opacity=".18"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<clipPath id="type"><rect class="clip" x="{x0:.1f}" y="88" height="30" width="0"/></clipPath>
</defs>
<rect width="{W}" height="{H}" rx="12" fill="#0a1020" stroke="#22d3ee" stroke-opacity=".45"/>
<rect width="{W}" height="{H}" rx="12" fill="url(#glow)"/>
<style>text{{font-family:monospace}}.name{{font-size:40px;font-weight:bold;fill:url(#g);letter-spacing:1px}}.tag{{font-size:14px;fill:#e6f6ff}}
.clip{{animation:typing 8s steps({chars}, end) infinite}}@keyframes typing{{0%{{width:0}}45%,90%{{width:{text_w:.1f}px}}100%{{width:0}}}}
.cur{{animation:move 8s steps({chars}, end) infinite,blink 1s steps(1) infinite}}@keyframes move{{0%{{transform:translateX(0)}}45%,90%{{transform:translateX({text_w:.1f}px)}}100%{{transform:translateX(0)}}}}@keyframes blink{{50%{{opacity:0}}}}</style>
<text class="name" x="{W / 2}" y="68" text-anchor="middle">{NAME}</text>
<text class="tag" x="{x0:.1f}" y="108" textLength="{text_w:.1f}" lengthAdjust="spacingAndGlyphs" clip-path="url(#type)">{TAGLINE}</text>
<rect class="cur" x="{x0 + 3:.1f}" y="95" width="8" height="16" fill="#22d3ee"/>
</svg>'''
    divider = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="4" viewBox="0 0 {W} 4">
<defs><linearGradient id="d" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity="0"/><stop offset=".5" stop-color="#22d3ee"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient></defs>
<rect y="1" width="{W}" height="2" rx="1" fill="url(#d)"/></svg>'''
    Path("header.svg").write_text(header, encoding="utf-8")
    Path("divider.svg").write_text(divider, encoding="utf-8")
    print("Generados header.svg y divider.svg")


if __name__ == "__main__":
    main()
