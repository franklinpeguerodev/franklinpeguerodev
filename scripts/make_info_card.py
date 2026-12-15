"""Generate Franklin's terminal/neofetch-style profile card."""
from pathlib import Path
import os


def main() -> None:
    animated = os.getenv("STATIC") != "1"
    rows = [
        ("user", "franklinpeguerodev", "#22d3ee"),
        ("role", "Developer", "#60a5fa"),
        ("focus", "Building useful things", "#67e8f9"),
        ("stack", "C# · Java", "#2dd4bf"),
        ("status", "Open to collaboration", "#8af7ff"),
    ]
    svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="490" height="275" viewBox="0 0 490 275">
<rect width="490" height="275" rx="12" fill="#0a1020" stroke="#22d3ee" stroke-opacity=".5"/>
<rect width="490" height="42" rx="12" fill="#0f1a33"/><path d="M0 30h490v12H0z" fill="#0f1a33"/>
<circle cx="22" cy="21" r="6" fill="#0aa4c8"/><circle cx="42" cy="21" r="6" fill="#22d3ee"/><circle cx="62" cy="21" r="6" fill="#8af7ff"/>
<text x="245" y="26" text-anchor="middle" fill="#7f93b2" font-family="monospace" font-size="13">franklinpeguerodev — neofetch</text>
<style>text{font-family:monospace}.line{opacity:1;transform:translateY(0)}''']
    if animated:
        svg.append('.line{opacity:0;transform:translateY(5px);animation:show .45s ease forwards}@keyframes show{to{opacity:1;transform:translateY(0)}}')
    svg.append('</style><text x="24" y="82" fill="#2dd4bf" font-size="18">franklinpeguerodev@github</text><text x="24" y="101" fill="#7f93b2" font-size="13">────────────────────────────</text>')
    for i, (key, value, color) in enumerate(rows):
        y = 137 + i * 30
        delay = f' style="animation-delay:{i * 0.13:.2f}s"' if animated else ""
        svg.append(f'<text class="line"{delay} x="28" y="{y}" fill="{color}" font-size="14">{key}</text><text class="line"{delay} x="112" y="{y}" fill="#e6f6ff" font-size="14">{value}</text>')
    svg.append('</svg>')
    Path("info-card.svg").write_text("\n".join(svg), encoding="utf-8")
    print("Generado info-card.svg")


if __name__ == "__main__":
    main()
