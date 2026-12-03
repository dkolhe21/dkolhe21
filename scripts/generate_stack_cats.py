#!/usr/bin/env python3
"""Generate assets/banner/silicon-stack-cats.svg from stack.json.

Keeps a clean, spacious 3-column layout of language cats that expands
automatically as new languages are added to stack.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

THEMES = {
    "orange": {"border": "#FF9B42", "fur": "#FF9B42", "belly": "#FFD3A3", "eye": "#55DDF5", "pill_bg": "#1C1712", "text": "#FF9B42"},
    "cyan": {"border": "#55DDF5", "fur": "#1C3D5A", "belly": "#29567D", "eye": "#55DDF5", "pill_bg": "#0E1D2B", "text": "#55DDF5"},
    "steel": {"border": "#8B98A8", "fur": "#253447", "belly": "#364961", "eye": "#E8EDF4", "pill_bg": "#131B26", "text": "#E8EDF4"},
}


def render_cat_pose(pose: str, theme: dict) -> str:
    fur = theme["fur"]
    belly = theme["belly"]
    eye = theme["eye"]
    stroke = theme["border"]

    extra_anim = ""
    eyes = (
        f'<circle cx="24" cy="24" r="1.8" fill="#0B0F17"/>'
        f'<circle cx="32" cy="24" r="1.8" fill="#0B0F17"/>'
        f'<circle cx="24.5" cy="23.5" r="0.7" fill="{eye}"/>'
        f'<circle cx="32.5" cy="23.5" r="0.7" fill="{eye}"/>'
    )
    paws = ""
    body_class = ""

    if pose == "biscuits":
        eyes = (
            '<path d="M 22.5 24 Q 24 22 25.5 24" fill="none" stroke="#0B0F17" stroke-width="1.4" stroke-linecap="round"/>'
            '<path d="M 30.5 24 Q 32 22 33.5 24" fill="none" stroke="#0B0F17" stroke-width="1.4" stroke-linecap="round"/>'
        )
        paws = (
            f'<ellipse class="pawL" cx="23" cy="45" rx="3.2" ry="2.2" fill="{belly}"/>'
            f'<ellipse class="pawR" cx="33" cy="45" rx="3.2" ry="2.2" fill="{belly}"/>'
        )
    elif pose == "lick":
        extra_anim = '<ellipse class="tongue" cx="28" cy="29.5" rx="1.8" ry="2.1" fill="#FF7EA5"/>'
        paws = f'<g class="pawLick"><ellipse cx="33" cy="44" rx="3" ry="2.2" fill="{stroke}"/></g>'
    elif pose == "purr":
        body_class = ' class="purrBody"'
        extra_anim = '<text class="purrWave" x="39" y="13" fill="#55DDF5" font-family="ui-monospace, monospace" font-size="6.5">~purr</text>'
    else:  # twitch
        paws = f'<path class="tail" d="M 39 42 C 45 41, 46 33, 42 30" fill="none" stroke="{fur}" stroke-width="3.2" stroke-linecap="round"/>'

    return f"""<g{body_class}>
      {paws}
      <ellipse cx="28" cy="38" rx="10.5" ry="8.5" fill="{fur}" stroke="{stroke}" stroke-width="0.9"/>
      <ellipse cx="28" cy="40" rx="5.5" ry="4.5" fill="{belly}"/>
      <circle cx="28" cy="24.5" r="9" fill="{fur}" stroke="{stroke}" stroke-width="0.9"/>
      <polygon points="20,19 19,10 26,16" fill="{fur}" stroke="{stroke}" stroke-width="0.8"/>
      <polygon class="{'earR' if pose == 'twitch' else ''}" points="36,19 37,10 30,16" fill="{fur}" stroke="{stroke}" stroke-width="0.8"/>
      {eyes}
      <polygon points="26.8,26.8 29.2,26.8 28,28.4" fill="#FF9B42"/>
      {extra_anim}
    </g>"""


def render_grid(items: list[dict]) -> str:
    cols = 3
    card_w = 266
    card_h = 76
    gap_x = 16
    gap_y = 16
    pad_x = 18
    pad_y = 18

    rows = max(1, math.ceil(len(items) / cols))
    total_w = pad_x * 2 + cols * card_w + (cols - 1) * gap_x
    total_h = pad_y * 2 + rows * card_h + (rows - 1) * gap_y

    cards_svg: list[str] = []
    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        x = pad_x + c * (card_w + gap_x)
        y = pad_y + r * (card_h + gap_y)
        theme = THEMES.get(item.get("theme", "cyan"), THEMES["cyan"])
        pose = item.get("pose", "twitch")
        cat_svg = render_cat_pose(pose, theme)
        egg = item.get("easter_egg")
        egg_svg = (
            f'<text x="{card_w - 12}" y="{card_h - 10}" text-anchor="end" fill="#2A4059" font-size="8" class="mono">{egg}</text>'
            if egg
            else ""
        )

        cards_svg.append(
            f"""  <g transform="translate({x}, {y})">
    <rect width="{card_w}" height="{card_h}" rx="12" fill="#0D1520" stroke="{theme['border']}" stroke-opacity="0.55" stroke-width="1.3"/>
    <g transform="translate(12, 10) scale(1.12)">
      {cat_svg}
    </g>
    <text x="84" y="34" fill="#E8EDF4" font-size="15.5" font-weight="700" class="sans">{item['name']}</text>
    <rect x="84" y="43" width="60" height="17" rx="4.5" fill="{theme['pill_bg']}" stroke="{theme['border']}" stroke-opacity="0.45" stroke-width="0.9"/>
    <text x="114" y="55" text-anchor="middle" fill="{theme['text']}" font-size="9.5" font-weight="700" class="mono">{item['category']}</text>
    {egg_svg}
  </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}" role="img" aria-label="Silicon Languages animated cat grid ({len(items)} languages)">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .pawL {{ animation: kneadL 0.9s ease-in-out infinite; }}
      .pawR {{ animation: kneadR 0.9s ease-in-out infinite; }}
      .pawLick {{ transform-origin: 33px 40px; animation: lick 2.2s ease-in-out infinite; }}
      .tongue {{ animation: blep 2.2s ease-in-out infinite; }}
      .purrBody {{ animation: purrShake 0.28s ease-in-out infinite; }}
      .purrWave {{ animation: waveRise 2.2s ease-in-out infinite; }}
      .tail {{ transform-origin: 39px 42px; animation: wag 2.8s ease-in-out infinite; }}
      .earR {{ transform-origin: 33px 16px; animation: twitch 3.5s ease-in-out infinite; }}
      @keyframes kneadL {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2.5px); }} }}
      @keyframes kneadR {{ 0%, 100% {{ transform: translateY(-2.5px); }} 50% {{ transform: translateY(0px); }} }}
      @keyframes lick {{ 0%, 100% {{ transform: translate(0, 0); }} 45%, 65% {{ transform: translate(-4px, -10px); }} }}
      @keyframes blep {{ 0%, 30%, 80%, 100% {{ opacity: 0; }} 45%, 65% {{ opacity: 1; }} }}
      @keyframes purrShake {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(0.5px, -0.4px); }} }}
      @keyframes waveRise {{ 0% {{ opacity: 0; transform: translateY(2px); }} 50% {{ opacity: 0.95; }} 100% {{ opacity: 0; transform: translateY(-3px); }} }}
      @keyframes wag {{ 0%, 100% {{ transform: rotate(-5deg); }} 50% {{ transform: rotate(9deg); }} }}
      @keyframes twitch {{ 0%, 85%, 100% {{ transform: rotate(0deg); }} 90% {{ transform: rotate(12deg); }} }}
    </style>
  </defs>
  <rect width="{total_w}" height="{total_h}" rx="12" fill="#0B0F17" stroke="#1E354E" stroke-width="1.2"/>
{chr(10).join(cards_svg)}
</svg>
"""


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    items = json.loads((root / "stack.json").read_text(encoding="utf-8"))
    svg = render_grid(items)
    out = root / "assets" / "banner" / "silicon-stack-cats.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"Generated {out} with {len(items)} animated language cats")


if __name__ == "__main__":
    main()
