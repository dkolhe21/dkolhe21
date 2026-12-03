#!/usr/bin/env python3
"""Generate assets/cats/growing-code-cat.svg from public GitHub commit count.

Features an orange cat sitting beside a cyber cat-food bowl filled with tiny ICs.
Both the cat and the IC pile grow with public commits authored by the user.
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from pathlib import Path

STAGES = [
    {"level": 1, "name": "Tiny Silicon Kitten", "min": 0, "max": 50, "scale": 0.66, "dx": 22, "dy": 42, "halo": False},
    {"level": 2, "name": "Growing RTL Cat", "min": 50, "max": 150, "scale": 0.80, "dx": 10, "dy": 22, "halo": False},
    {"level": 3, "name": "Large Cyber Cat", "min": 150, "max": 400, "scale": 0.94, "dx": -2, "dy": 6, "halo": True},
    {"level": 4, "name": "Evolved Silicon Cat", "min": 400, "max": 1000, "scale": 1.06, "dx": -12, "dy": -8, "halo": True},
]

# Tiny IC chip positions inside the food bowl (added progressively with commits)
IC_CHIPS = [
    (222, 175, "#55DDF5", -12),
    (238, 173, "#FF9B42", 8),
    (254, 175, "#55DDF5", 16),
    (230, 166, "#FF9B42", -6),
    (246, 166, "#55DDF5", 10),
    (238, 158, "#55DDF5", -3),
    (225, 160, "#FF9B42", -18),
    (252, 161, "#FF9B42", 14),
]


def fetch_public_commits(username: str, token: str | None = None) -> int:
    """Query GitHub Search API for total public commits authored by username."""
    url = f"https://api.github.com/search/commits?q=author:{username}&per_page=1"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "dkolhe21-growing-cat-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return int(data.get("total_count", 0))


def pick_stage(commits: int) -> tuple[dict, float, str]:
    for st in STAGES:
        if commits < st["max"] or st["level"] == 4:
            span = max(1, st["max"] - st["min"])
            pct = min(1.0, max(0.0, (commits - st["min"]) / span))
            next_lbl = f"{st['max']} commits" if st["level"] < 4 else "MAX TIER"
            return st, pct, next_lbl
    return STAGES[-1], 1.0, "MAX TIER"


def render_ic_chip(cx: int, cy: int, accent: str, angle: int) -> str:
    return (
        f'<g transform="translate({cx}, {cy}) rotate({angle})">'
        f'<line x1="-8" y1="-3" x2="8" y2="-3" stroke="{accent}" stroke-width="1.2"/>'
        f'<line x1="-8" y1="3" x2="8" y2="3" stroke="{accent}" stroke-width="1.2"/>'
        f'<line x1="-3" y1="-8" x2="-3" y2="8" stroke="{accent}" stroke-width="1.2"/>'
        f'<line x1="3" y1="-8" x2="3" y2="8" stroke="{accent}" stroke-width="1.2"/>'
        f'<rect x="-6" y="-6" width="12" height="12" rx="2" fill="#0E1724" stroke="{accent}" stroke-width="1.2"/>'
        f'<circle cx="0" cy="0" r="1.6" fill="{accent}"/>'
        f"</g>"
    )


def render_svg(username: str, commits: int) -> str:
    stage, pct, next_lbl = pick_stage(commits)
    bar_width = int(round(380 * pct))
    smooth_scale = round(stage["scale"] + pct * 0.05, 3)

    # Number of IC treats in the bowl scales from 3 up to all 8
    ic_count = min(len(IC_CHIPS), max(3, 2 + stage["level"] + int(pct * 3)))
    ics_svg = "\n      ".join(render_ic_chip(*IC_CHIPS[i]) for i in range(ic_count))

    halo_svg = ""
    if stage["halo"]:
        halo_svg = (
            '<circle cx="128" cy="116" r="72" fill="none" stroke="#55DDF5" '
            'stroke-width="1.2" stroke-dasharray="6 4" opacity="0.6"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 220" width="860" height="220" role="img" aria-label="Growing silicon cat for @{username} sitting by a bowl of ICs at {commits} public commits">
  <defs>
    <linearGradient id="catBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B0F17"/>
      <stop offset="100%" stop-color="#101C2B"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF9B42"/>
      <stop offset="100%" stop-color="#55DDF5"/>
    </linearGradient>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .tail {{ transform-origin: 158px 152px; animation: wag 3.2s ease-in-out infinite; }}
      .blink {{ transform-origin: 122px 98px; animation: eyeBlink 5s infinite; }}
      @keyframes wag {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(9deg); }} }}
      @keyframes eyeBlink {{ 0%, 92%, 100% {{ transform: scaleY(1); }} 96% {{ transform: scaleY(0.1); }} }}
    </style>
  </defs>

  <rect width="860" height="220" rx="12" fill="url(#catBg)" stroke="#1E354E" stroke-width="1.5"/>

  <!-- Left: Cat + IC Food Bowl Chamber -->
  <rect x="16" y="16" width="292" height="188" rx="10" fill="#090D14" stroke="#1E324A" stroke-width="1.2"/>
  <text x="30" y="36" fill="#55DDF5" font-size="10" font-weight="700" letter-spacing="1.2" class="mono">SILICON_LAB // LVL {stage['level']}</text>
  {halo_svg}

  <!-- Sitting Orange Cat -->
  <g transform="translate({stage['dx']}, {stage['dy']}) scale({smooth_scale})">
    <path class="tail" d="M 155 152 C 184 152, 192 126, 179 114 C 172 108, 166 115, 171 122 C 177 131, 169 143, 152 143" fill="none" stroke="#FF9B42" stroke-width="8.5" stroke-linecap="round"/>
    <ellipse cx="122" cy="144" rx="31" ry="25" fill="#FF9B42"/>
    <ellipse cx="122" cy="148" rx="17" ry="15" fill="#FFD3A3"/>
    <!-- Front paws -->
    <ellipse cx="110" cy="166" rx="7" ry="4.5" fill="#FFD3A3"/>
    <ellipse cx="134" cy="166" rx="7" ry="4.5" fill="#FFD3A3"/>
    <rect x="98" y="116" width="48" height="7" rx="3.5" fill="#101C2B" stroke="#55DDF5" stroke-width="1.2"/>
    <circle cx="122" cy="119.5" r="3.4" fill="#55DDF5"/>
    <circle cx="122" cy="96" r="24.5" fill="#FF9B42"/>
    <polygon points="100,83 96,57 115,74" fill="#FF9B42"/>
    <polygon points="144,83 148,57 129,74" fill="#FF9B42"/>
    <polygon points="101,79 99,63 112,74" fill="#FFD3A3"/>
    <polygon points="143,79 145,63 132,74" fill="#FFD3A3"/>
    <g class="blink">
      <circle cx="112.5" cy="96" r="4" fill="#0B0F17"/>
      <circle cx="131.5" cy="96" r="4" fill="#0B0F17"/>
      <circle cx="114" cy="94.5" r="1.5" fill="#55DDF5"/>
      <circle cx="133" cy="94.5" r="1.5" fill="#55DDF5"/>
    </g>
    <polygon points="119,102 125,102 122,106" fill="#C96A1B"/>
    <path d="M 117 108 Q 119.5 111 122 106 Q 124.5 111 127 108" fill="none" stroke="#0B0F17" stroke-width="1.4" stroke-linecap="round"/>
  </g>

  <!-- Cat Food Bowl Filled with ICs -->
  <g>
    <!-- Glowing ICs inside bowl -->
    {ics_svg}
    <!-- Bowl body -->
    <path d="M 204 176 L 272 176 L 264 195 L 212 195 Z" fill="#101C2B" stroke="#55DDF5" stroke-width="1.4" stroke-linejoin="round"/>
    <ellipse cx="238" cy="176" rx="34" ry="5" fill="#162A42" stroke="#55DDF5" stroke-width="1.2"/>
    <text x="238" y="189" text-anchor="middle" fill="#FF9B42" font-size="7.5" font-weight="700" letter-spacing="0.8" class="mono">IC CHOW</text>
  </g>

  <!-- Right: Clean Progress Readout -->
  <g transform="translate(338, 42)">
    <text x="0" y="12" fill="#FF9B42" font-size="11.5" font-weight="700" letter-spacing="1.4" class="mono">SILICON LAB CAT  //  FED WITH ICs</text>
    <text x="0" y="48" fill="#E8EDF4" font-size="28" font-weight="800" class="sans">{stage['name']}</text>
    <text x="0" y="76" fill="#8B98A8" font-size="14" class="sans">
      <tspan fill="#E8EDF4" font-weight="700">{commits} public commits</tspan> · fueled by silicon treats
    </text>

    <text x="0" y="112" fill="#8B98A8" font-size="11" class="mono">NEXT EVOLUTION  ({int(pct * 100)}% → {next_lbl})</text>
    <rect x="0" y="122" width="380" height="12" rx="6" fill="#090D14" stroke="#1E354E" stroke-width="1"/>
    <rect x="0" y="122" width="{max(14, bar_width)}" height="12" rx="6" fill="url(#barGrad)"/>
  </g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate growing-code-cat.svg")
    parser.add_argument("--username", default="dkolhe21")
    parser.add_argument(
        "--output",
        default=str(
            Path(__file__).resolve().parents[1]
            / "assets"
            / "cats"
            / "growing-code-cat.svg"
        ),
    )
    parser.add_argument("--commits", type=int, default=None)
    args = parser.parse_args()

    commits = (
        args.commits
        if args.commits is not None
        else fetch_public_commits(args.username, os.environ.get("GITHUB_TOKEN"))
    )
    svg = render_svg(args.username, commits)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path} for @{args.username} ({commits} public commits)")


if __name__ == "__main__":
    main()
