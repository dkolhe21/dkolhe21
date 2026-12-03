#!/usr/bin/env python3
"""Generate assets/cats/growing-code-cat.svg from real GitHub data.

Combines:
1. Real 52-week daily contribution grid rendered as IC chips (cyan/orange).
2. An animated Rocket-Cat that flies across the grid eating the committed ICs.
3. A sitting Growing Cat beside an IC CHOW bowl that scales with public commits.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path

STAGES = [
    {"level": 1, "name": "Tiny Silicon Kitten", "min": 0, "max": 50, "scale": 0.64, "dx": 14, "dy": 48},
    {"level": 2, "name": "Growing RTL Cat", "min": 50, "max": 150, "scale": 0.78, "dx": 4, "dy": 28},
    {"level": 3, "name": "Large Cyber Cat", "min": 150, "max": 400, "scale": 0.90, "dx": -4, "dy": 14},
    {"level": 4, "name": "Evolved Silicon Cat", "min": 400, "max": 1000, "scale": 1.00, "dx": -10, "dy": 4},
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


def fetch_contribution_days(username: str) -> list[tuple[str, int]]:
    """Fetch (YYYY-MM-DD, level 0..4) from GitHub's public contributions calendar."""
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "dkolhe21-growing-cat-generator"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode("utf-8", "ignore")
    pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    pairs.sort(key=lambda x: x[0])
    return [(d, int(lvl)) for d, lvl in pairs]


def pick_stage(commits: int) -> tuple[dict, float, str]:
    for st in STAGES:
        if commits < st["max"] or st["level"] == 4:
            span = max(1, st["max"] - st["min"])
            pct = min(1.0, max(0.0, (commits - st["min"]) / span))
            next_lbl = f"{st['max']} commits" if st["level"] < 4 else "MAX TIER"
            return st, pct, next_lbl
    return STAGES[-1], 1.0, "MAX TIER"


def build_grid_and_hunter(days: list[tuple[str, int]]) -> tuple[str, str, int]:
    """Render 53x7 IC chip grid and synchronized Rocket-Cat flight path."""
    ox, oy = 210, 78
    step = 11.8
    loop_dur = 12.0  # seconds per full hunt loop

    # Map dates into (col, row) matching GitHub's Sunday-start calendar
    if not days:
        # Fallback empty 52x7 grid if offline
        days = [(f"2026-01-01", 0)] * 364

    first_date = dt.date.fromisoformat(days[0][0])
    # Python weekday(): Mon=0..Sun=6 -> Sunday=0..Saturday=6
    start_row = (first_date.weekday() + 1) % 7

    cells_svg: list[str] = []
    targets: list[tuple[float, float, int]] = []

    for idx, (_date_str, lvl) in enumerate(days):
        pos = start_row + idx
        col = pos // 7
        row = pos % 7
        if col >= 53:
            continue
        cx = round(ox + col * step, 1)
        cy = round(oy + row * step, 1)

        if lvl == 0:
            cells_svg.append(
                f'<rect x="{cx - 4:.1f}" y="{cy - 4:.1f}" width="8" height="8" rx="1.5" '
                f'fill="#0D1520" stroke="#18283B" stroke-width="0.7"/>'
            )
        else:
            targets.append((cx, cy, lvl))

    # Build rocket-cat path through all active IC chips (or a sweep if 0 active)
    if targets:
        path_pts = [(ox - 10, oy + 36)] + [(x, y) for x, y, _ in targets] + [(ox + 53 * step + 10, oy + 36)]
    else:
        path_pts = [(ox - 10, oy + 36), (ox + 53 * step + 10, oy + 36)]

    path_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in path_pts)

    # Render active IC chips with synchronized "chomped" opacity animation
    n_targets = len(targets)
    for i, (cx, cy, lvl) in enumerate(targets):
        color = "#55DDF5" if lvl <= 2 else "#FF9B42"
        # Approximate arrival fraction along the path
        t_eat = (i + 1) / (n_targets + 1)
        t_pre = max(0.01, round(t_eat - 0.015, 3))
        t_hit = min(0.97, round(t_eat + 0.005, 3))
        t_rst = 0.985

        cells_svg.append(
            f'<g>'
            f'<line x1="{cx - 5.2:.1f}" y1="{cy - 1.5:.1f}" x2="{cx + 5.2:.1f}" y2="{cy - 1.5:.1f}" stroke="{color}" stroke-width="0.8"/>'
            f'<line x1="{cx - 5.2:.1f}" y1="{cy + 1.5:.1f}" x2="{cx + 5.2:.1f}" y2="{cy + 1.5:.1f}" stroke="{color}" stroke-width="0.8"/>'
            f'<rect x="{cx - 4:.1f}" y="{cy - 4:.1f}" width="8" height="8" rx="1.6" fill="#0B131E" stroke="{color}" stroke-width="1.1"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.4" fill="{color}"/>'
            f'<animate attributeName="opacity" values="1;1;0.12;0.12;1" '
            f'keyTimes="0;{t_pre};{t_hit};{t_rst};1" dur="{loop_dur}s" repeatCount="indefinite"/>'
            f'</g>'
        )

    # Rocket-Cat sprite following path_d
    rocket_cat_svg = f"""
  <g>
    <animateMotion dur="{loop_dur}s" repeatCount="indefinite" rotate="auto" path="{path_d}"/>
    <!-- Thruster flame -->
    <polygon points="-18,-3 -29,0 -18,3" fill="#FF9B42">
      <animate attributeName="points" values="-18,-3 -31,0 -18,3;-18,-2 -24,0 -18,2;-18,-3 -31,0 -18,3" dur="0.22s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="-18,-1.5 -24,0 -18,1.5" fill="#55DDF5"/>
    <!-- Cyan Jetpack -->
    <rect x="-18" y="-5" width="9" height="10" rx="2" fill="#101C2B" stroke="#55DDF5" stroke-width="1.1"/>
    <!-- Rocket-Cat Body & Head -->
    <ellipse cx="-3" cy="0" rx="9" ry="6.5" fill="#FF9B42"/>
    <circle cx="7" cy="0" r="6.5" fill="#FF9B42"/>
    <polygon points="4,-5 2,-11 9,-5" fill="#FF9B42"/>
    <polygon points="4,5 2,11 9,5" fill="#FF9B42"/>
    <!-- Cyan Visor & Chomp Mouth -->
    <rect x="8" y="-3.5" width="3.5" height="7" rx="1.5" fill="#0B0F17" stroke="#55DDF5" stroke-width="0.9"/>
  </g>"""

    return "\n  ".join(cells_svg), rocket_cat_svg, len(targets)


def render_svg(username: str, commits: int, days: list[tuple[str, int]]) -> str:
    stage, pct, next_lbl = pick_stage(commits)
    bar_width = int(round(260 * pct))
    smooth_scale = round(stage["scale"] + pct * 0.04, 3)
    grid_svg, rocket_cat_svg, active_days = build_grid_and_hunter(days)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 225" width="860" height="225" role="img" aria-label="Rocket-Cat hunting committed IC chips for @{username}: {commits} public commits, {active_days} active days">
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
      .tail {{ transform-origin: 120px 144px; animation: wag 3s ease-in-out infinite; }}
      .blink {{ transform-origin: 90px 96px; animation: eyeBlink 5s infinite; }}
      @keyframes wag {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(9deg); }} }}
      @keyframes eyeBlink {{ 0%, 92%, 100% {{ transform: scaleY(1); }} 96% {{ transform: scaleY(0.1); }} }}
    </style>
  </defs>

  <rect width="860" height="225" rx="12" fill="url(#catBg)" stroke="#1E354E" stroke-width="1.5"/>

  <!-- Left Panel: Sitting Cat + IC Chow Bowl -->
  <rect x="14" y="14" width="176" height="197" rx="10" fill="#090D14" stroke="#1E324A" stroke-width="1.2"/>
  <text x="26" y="34" fill="#55DDF5" font-size="9.5" font-weight="700" letter-spacing="1.1" class="mono">SILICON_LAB // LVL {stage['level']}</text>

  <g transform="translate({stage['dx']}, {stage['dy']}) scale({smooth_scale})">
    <path class="tail" d="M 118 144 C 142 144, 148 122, 137 112 C 131 107, 126 113, 130 119 C 135 127, 129 136, 115 136" fill="none" stroke="#FF9B42" stroke-width="7.5" stroke-linecap="round"/>
    <ellipse cx="90" cy="138" rx="26" ry="21" fill="#FF9B42"/>
    <ellipse cx="90" cy="141" rx="14" ry="12" fill="#FFD3A3"/>
    <rect x="70" y="114" width="40" height="6" rx="3" fill="#101C2B" stroke="#55DDF5" stroke-width="1.1"/>
    <circle cx="90" cy="117" r="3" fill="#55DDF5"/>
    <circle cx="90" cy="96" r="21" fill="#FF9B42"/>
    <polygon points="71,85 68,62 84,77" fill="#FF9B42"/>
    <polygon points="109,85 112,62 96,77" fill="#FF9B42"/>
    <polygon points="72,82 70,67 82,77" fill="#FFD3A3"/>
    <polygon points="108,82 110,67 98,77" fill="#FFD3A3"/>
    <g class="blink">
      <circle cx="82" cy="96" r="3.5" fill="#0B0F17"/>
      <circle cx="98" cy="96" r="3.5" fill="#0B0F17"/>
      <circle cx="83" cy="94.8" r="1.3" fill="#55DDF5"/>
      <circle cx="99" cy="94.8" r="1.3" fill="#55DDF5"/>
    </g>
    <polygon points="87.5,101 92.5,101 90,104.5" fill="#C96A1B"/>
    <path d="M 86 106 Q 88 108.5 90 104.5 Q 92 108.5 94 106" fill="none" stroke="#0B0F17" stroke-width="1.3" stroke-linecap="round"/>
  </g>

  <!-- Mini IC Chow Bowl -->
  <g transform="translate(128, 176)">
    <rect x="-8" y="-9" width="8" height="8" rx="1.5" fill="#0E1724" stroke="#55DDF5" stroke-width="1"/>
    <rect x="2" y="-10" width="8" height="8" rx="1.5" fill="#0E1724" stroke="#FF9B42" stroke-width="1"/>
    <path d="M -18 0 L 24 0 L 18 15 L -12 15 Z" fill="#101C2B" stroke="#55DDF5" stroke-width="1.2"/>
    <text x="3" y="10.5" text-anchor="middle" fill="#FF9B42" font-size="6.2" font-weight="700" class="mono">IC CHOW</text>
  </g>

  <!-- Right Top: Header & Progress -->
  <g transform="translate(208, 26)">
    <text x="0" y="10" fill="#FF9B42" font-size="11" font-weight="700" letter-spacing="1.2" class="mono">ROCKET-CAT // HUNTING COMMITTED ICs</text>
    <text x="0" y="34" fill="#E8EDF4" font-size="20" font-weight="800" class="sans">{stage['name']}  ·  <tspan fill="#55DDF5" font-size="14" class="mono">{commits} commits / {active_days} IC days</tspan></text>

    <!-- Compact Progress Bar -->
    <g transform="translate(370, 22)">
      <text x="0" y="-6" fill="#8B98A8" font-size="9.5" class="mono">{int(pct * 100)}% → {next_lbl}</text>
      <rect x="0" y="0" width="260" height="8" rx="4" fill="#090D14" stroke="#1E354E" stroke-width="1"/>
      <rect x="0" y="0" width="{max(10, bar_width)}" height="8" rx="4" fill="url(#barGrad)"/>
    </g>
  </g>

  <!-- Right Main: 53x7 IC Contribution Grid + Rocket-Cat -->
  <rect x="202" y="68" width="640" height="106" rx="8" fill="#090D14" stroke="#1E324A" stroke-width="1.1"/>
  {grid_svg}
  {rocket_cat_svg}

  <!-- Legend -->
  <g transform="translate(208, 194)" class="mono" font-size="9.5" fill="#8B98A8">
    <rect x="0" y="-7" width="8" height="8" rx="1.5" fill="#0D1520" stroke="#18283B" stroke-width="0.8"/>
    <text x="13" y="0">Idle Pad</text>
    <rect x="82" y="-7" width="8" height="8" rx="1.5" fill="#0B131E" stroke="#55DDF5" stroke-width="1"/>
    <text x="95" y="0" fill="#55DDF5">IC (1–2)</text>
    <rect x="165" y="-7" width="8" height="8" rx="1.5" fill="#0B131E" stroke="#FF9B42" stroke-width="1"/>
    <text x="178" y="0" fill="#FF9B42">Hot IC (3–4)</text>
    <text x="632" y="0" text-anchor="end" fill="#55DDF5">Rocket-Cat feeds on every active day</text>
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
    days = fetch_contribution_days(args.username)
    svg = render_svg(args.username, commits, days)
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Generated {out_path} for @{args.username} ({commits} commits, {sum(1 for _, l in days if l > 0)} active IC days)")


if __name__ == "__main__":
    main()
