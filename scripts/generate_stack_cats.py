#!/usr/bin/env python3
"""Generate assets/banner/silicon-stack-cats.svg from stack.json.

Features:
- Mix-and-match body-part color slices (fur, belly/muzzle, ear/tail accents)
  with a non-adjacency constraint (no two neighboring cards share a fur palette).
- Four expressive animations: biscuits (kneading dough), lick (paw-to-mouth + tongue),
  coding (typing on mini cyber keyboard), and purr (loaf + purr waves).
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

# Mix-and-match cat palettes: primary fur, secondary belly/muzzle, accent ear/tail/socks, eye glow, card border
CAT_PALETTES = [
    {"id": "tangerine", "fur": "#FF9B42", "patch": "#FFD6AD", "accent": "#D96B18", "eye": "#55DDF5", "border": "#FF9B42", "pill": "#1C1712"},
    {"id": "cyber_cyan", "fur": "#226F94", "patch": "#AEEBFF", "accent": "#55DDF5", "eye": "#FF9B42", "border": "#55DDF5", "pill": "#0E1D2B"},
    {"id": "tuxedo", "fur": "#2A3444", "patch": "#E8EDF4", "accent": "#55DDF5", "eye": "#55DDF5", "eye_bg": "#0B0F17", "border": "#8B98A8", "pill": "#131B26"},
    {"id": "siamese", "fur": "#E5C8A8", "patch": "#FFF3E6", "accent": "#5E4335", "eye": "#55DDF5", "border": "#E5C8A8", "pill": "#1F1A14"},
    {"id": "nebula", "fur": "#6D4C9E", "patch": "#E3D4FF", "accent": "#FF9B42", "eye": "#55DDF5", "border": "#A98BFF", "pill": "#191326"},
    {"id": "mint_chip", "fur": "#2B7A69", "patch": "#C9FFF0", "accent": "#FF9B42", "eye": "#FFD166", "border": "#4CE0B3", "pill": "#0E211C"},
]

POSES = ["biscuits", "coding", "lick", "purr"]


def pick_non_adjacent_palette(name: str, used_left: str | None, used_top: str | None, force_orange: bool = False) -> dict:
    """Deterministically pick a palette from name hash, avoiding left/top neighbors."""
    if force_orange and used_left != "tangerine" and used_top != "tangerine":
        return CAT_PALETTES[0]
    h = int(hashlib.sha256(name.encode("utf-8")).hexdigest(), 16)
    n = len(CAT_PALETTES)
    for offset in range(n):
        cand = CAT_PALETTES[(h + offset) % n]
        if cand["id"] != used_left and cand["id"] != used_top:
            return cand
    return CAT_PALETTES[h % n]


def render_cat(pose: str, pal: dict) -> str:
    fur = pal["fur"]
    patch = pal["patch"]
    accent = pal["accent"]
    eye = pal["eye"]

    if pose == "biscuits":
        # Cat kneading a glowing biscuit dough cushion that squishes under each paw!
        return f"""<g>
      <!-- Dough / Biscuit Cushion -->
      <ellipse class="doughL" cx="22" cy="48" rx="9" ry="4.5" fill="#FFCF8B" stroke="#FF9B42" stroke-width="0.9"/>
      <ellipse class="doughR" cx="34" cy="48" rx="9" ry="4.5" fill="#FFCF8B" stroke="#FF9B42" stroke-width="0.9"/>
      <path class="tail" d="M 39 41 C 46 40, 47 31, 42 28" fill="none" stroke="{accent}" stroke-width="3.2" stroke-linecap="round"/>
      <ellipse cx="28" cy="36" rx="10.5" ry="8.5" fill="{fur}"/>
      <ellipse cx="28" cy="38" rx="5.5" ry="4.5" fill="{patch}"/>
      <circle cx="28" cy="22" r="9" fill="{fur}"/>
      <polygon points="20,17 19,8 26,14" fill="{accent}"/>
      <polygon points="36,17 37,8 30,14" fill="{accent}"/>
      <path d="M 22.5 21.5 Q 24 19.5 25.5 21.5" fill="none" stroke="#0B0F17" stroke-width="1.5" stroke-linecap="round"/>
      <path d="M 30.5 21.5 Q 32 19.5 33.5 21.5" fill="none" stroke="#0B0F17" stroke-width="1.5" stroke-linecap="round"/>
      <polygon points="26.8,24 29.2,24 28,25.6" fill="#FF7EA5"/>
      <!-- Kneading arms + paws -->
      <ellipse class="kneadL" cx="22" cy="44" rx="3.4" ry="2.6" fill="{patch}" stroke="{accent}" stroke-width="0.7"/>
      <ellipse class="kneadR" cx="34" cy="44" rx="3.4" ry="2.6" fill="{patch}" stroke="{accent}" stroke-width="0.7"/>
    </g>"""

    if pose == "coding":
        # Cat typing fast on a mini glowing cyber keyboard with bit sparks!
        return f"""<g>
      <path class="tail" d="M 39 40 C 46 39, 47 31, 42 28" fill="none" stroke="{accent}" stroke-width="3.2" stroke-linecap="round"/>
      <ellipse cx="28" cy="35" rx="10.5" ry="8" fill="{fur}"/>
      <ellipse cx="28" cy="37" rx="5.5" ry="4" fill="{patch}"/>
      <circle cx="28" cy="21" r="9" fill="{fur}"/>
      <polygon points="20,16 19,7 26,13" fill="{accent}"/>
      <polygon points="36,16 37,7 30,13" fill="{accent}"/>
      <circle cx="24" cy="21" r="1.9" fill="#0B0F17"/><circle cx="32" cy="21" r="1.9" fill="#0B0F17"/>
      <circle cx="24.5" cy="20.5" r="0.8" fill="{eye}"/><circle cx="32.5" cy="20.5" r="0.8" fill="{eye}"/>
      <polygon points="26.8,23.5 29.2,23.5 28,25" fill="#FF7EA5"/>
      <!-- Mini Cyber Keyboard -->
      <polygon points="12,45 44,45 47,51 9,51" fill="#101C2B" stroke="#55DDF5" stroke-width="1"/>
      <line x1="14" y1="47.5" x2="42" y2="47.5" stroke="#55DDF5" stroke-width="1" stroke-dasharray="3 2"/>
      <!-- Fast typing paws -->
      <ellipse class="typeL" cx="22" cy="43.5" rx="3" ry="2.2" fill="{patch}"/>
      <ellipse class="typeR" cx="34" cy="43.5" rx="3" ry="2.2" fill="{patch}"/>
      <text class="codeBit" x="42" y="16" fill="#55DDF5" font-family="ui-monospace, monospace" font-size="7" font-weight="700">01</text>
    </g>"""

    if pose == "lick":
        # Cat visibly lifting paw to mouth while tongue extends to lick it!
        return f"""<g>
      <path d="M 39 42 C 46 41, 47 32, 42 29" fill="none" stroke="{accent}" stroke-width="3.2" stroke-linecap="round"/>
      <ellipse cx="28" cy="38" rx="10.5" ry="8.5" fill="{fur}"/>
      <ellipse cx="28" cy="40" rx="5.5" ry="4.5" fill="{patch}"/>
      <g class="headBob">
        <circle cx="28" cy="23.5" r="9" fill="{fur}"/>
        <polygon points="20,18 19,9 26,15" fill="{accent}"/>
        <polygon points="36,18 37,9 30,15" fill="{accent}"/>
        <path d="M 22.5 23 Q 24 21 25.5 23" fill="none" stroke="#0B0F17" stroke-width="1.4" stroke-linecap="round"/>
        <path d="M 30.5 23 Q 32 21 33.5 23" fill="none" stroke="#0B0F17" stroke-width="1.4" stroke-linecap="round"/>
        <polygon points="26.8,25.5 29.2,25.5 28,27" fill="#FF7EA5"/>
        <!-- Extending pink tongue -->
        <ellipse class="lickTongue" cx="29.5" cy="29.5" rx="2.1" ry="3.2" fill="#FF6B9D"/>
      </g>
      <!-- Left resting paw -->
      <ellipse cx="21" cy="45.5" rx="3.2" ry="2.2" fill="{patch}"/>
      <!-- Right arm + paw lifting all the way to mouth -->
      <g class="lickArm">
        <path d="M 33 43 Q 37 38 35 32" fill="none" stroke="{fur}" stroke-width="4.5" stroke-linecap="round"/>
        <circle cx="34.5" cy="31" r="3.4" fill="{patch}" stroke="{accent}" stroke-width="0.7"/>
      </g>
    </g>"""

    # purr
    return f"""<g class="purrBody">
      <path d="M 39 42 C 46 41, 47 32, 42 29" fill="none" stroke="{accent}" stroke-width="3.2" stroke-linecap="round"/>
      <ellipse cx="28" cy="38" rx="11" ry="8.5" fill="{fur}"/>
      <ellipse cx="28" cy="40" rx="6" ry="4.5" fill="{patch}"/>
      <circle cx="28" cy="24" r="9" fill="{fur}"/>
      <polygon points="20,18 19,9 26,15" fill="{accent}"/>
      <polygon points="36,18 37,9 30,15" fill="{accent}"/>
      <circle cx="24" cy="23.5" r="1.8" fill="#0B0F17"/><circle cx="32" cy="23.5" r="1.8" fill="#0B0F17"/>
      <circle cx="24.5" cy="23" r="0.7" fill="{eye}"/><circle cx="32.5" cy="23" r="0.7" fill="{eye}"/>
      <polygon points="26.8,26 29.2,26 28,27.6" fill="#FF7EA5"/>
      <text class="purrWave" x="38" y="13" fill="#55DDF5" font-family="ui-monospace, monospace" font-size="6.8" font-weight="700">~purr</text>
    </g>"""


def render_grid(items: list[dict]) -> str:
    cols = 3
    card_w = 266
    card_h = 80
    gap_x = 16
    gap_y = 16
    pad_x = 18
    pad_y = 18

    rows = max(1, math.ceil(len(items) / cols))
    total_w = pad_x * 2 + cols * card_w + (cols - 1) * gap_x
    total_h = pad_y * 2 + rows * card_h + (rows - 1) * gap_y

    grid_palettes: list[list[str]] = [[""] * cols for _ in range(rows)]
    cards_svg: list[str] = []

    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        left_id = grid_palettes[r][c - 1] if c > 0 else None
        top_id = grid_palettes[r - 1][c] if r > 0 else None
        force_orange = item.get("category") == "HDL" and idx == 0
        pal = pick_non_adjacent_palette(item["name"], left_id, top_id, force_orange=force_orange)
        grid_palettes[r][c] = pal["id"]

        pose = item.get("pose") or POSES[idx % len(POSES)]
        x = pad_x + c * (card_w + gap_x)
        y = pad_y + r * (card_h + gap_y)
        cat_svg = render_cat(pose, pal)
        egg = item.get("easter_egg")
        egg_svg = (
            f'<text x="{card_w - 12}" y="{card_h - 10}" text-anchor="end" fill="#2E4561" font-size="8" class="mono">{egg}</text>'
            if egg
            else ""
        )

        cards_svg.append(
            f"""  <g transform="translate({x}, {y})">
    <rect width="{card_w}" height="{card_h}" rx="12" fill="#0D1520" stroke="{pal['border']}" stroke-opacity="0.6" stroke-width="1.3"/>
    <g transform="translate(12, 10) scale(1.12)">
      {cat_svg}
    </g>
    <text x="86" y="35" fill="#E8EDF4" font-size="15.5" font-weight="700" class="sans">{item['name']}</text>
    <rect x="86" y="45" width="60" height="17" rx="4.5" fill="{pal['pill']}" stroke="{pal['border']}" stroke-opacity="0.5" stroke-width="0.9"/>
    <text x="116" y="57" text-anchor="middle" fill="{pal['border']}" font-size="9.5" font-weight="700" class="mono">{item['category']}</text>
    {egg_svg}
  </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}" role="img" aria-label="Silicon Languages animated cat grid ({len(items)} languages)">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .tail {{ transform-origin: 39px 41px; animation: wag 2.6s ease-in-out infinite; }}
      .kneadL {{ animation: kL 0.8s ease-in-out infinite; }}
      .kneadR {{ animation: kR 0.8s ease-in-out infinite; }}
      .doughL {{ transform-origin: 22px 48px; animation: dL 0.8s ease-in-out infinite; }}
      .doughR {{ transform-origin: 34px 48px; animation: dR 0.8s ease-in-out infinite; }}
      .typeL {{ animation: tL 0.36s steps(2, end) infinite; }}
      .typeR {{ animation: tR 0.36s steps(2, end) infinite; }}
      .codeBit {{ animation: bitPop 1.4s ease-out infinite; }}
      .lickArm {{ transform-origin: 34px 43px; animation: armLick 2.2s ease-in-out infinite; }}
      .lickTongue {{ transform-origin: 29.5px 27px; animation: tongueLick 2.2s ease-in-out infinite; }}
      .headBob {{ animation: headNod 2.2s ease-in-out infinite; }}
      .purrBody {{ animation: purrShake 0.25s ease-in-out infinite; }}
      .purrWave {{ animation: waveRise 2.1s ease-in-out infinite; }}
      @keyframes wag {{ 0%, 100% {{ transform: rotate(-6deg); }} 50% {{ transform: rotate(10deg); }} }}
      @keyframes kL {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(3px); }} }}
      @keyframes kR {{ 0%, 100% {{ transform: translateY(3px); }} 50% {{ transform: translateY(0px); }} }}
      @keyframes dL {{ 0%, 100% {{ transform: scaleY(1); }} 50% {{ transform: scaleY(0.72); }} }}
      @keyframes dR {{ 0%, 100% {{ transform: scaleY(0.72); }} 50% {{ transform: scaleY(1); }} }}
      @keyframes tL {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2.5px); }} }}
      @keyframes tR {{ 0%, 100% {{ transform: translateY(-2.5px); }} 50% {{ transform: translateY(0px); }} }}
      @keyframes bitPop {{ 0% {{ opacity: 0; transform: translateY(4px); }} 40% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translateY(-6px); }} }}
      @keyframes armLick {{ 0%, 100% {{ transform: translate(0px, 6px) rotate(12deg); }} 35%, 65% {{ transform: translate(-2px, -3px) rotate(-14deg); }} }}
      @keyframes tongueLick {{ 0%, 25%, 75%, 100% {{ transform: scaleY(0.1); opacity: 0; }} 40%, 60% {{ transform: scaleY(1); opacity: 1; }} }}
      @keyframes headNod {{ 0%, 100% {{ transform: translateY(0px); }} 40%, 60% {{ transform: translateY(1.5px); }} }}
      @keyframes purrShake {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(0.6px, -0.4px); }} }}
      @keyframes waveRise {{ 0% {{ opacity: 0; transform: translateY(2px); }} 50% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translateY(-4px); }} }}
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
    print(f"Generated {out} with {len(items)} mix-and-match animated cats")


if __name__ == "__main__":
    main()
