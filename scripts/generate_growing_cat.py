#!/usr/bin/env python3
"""Generate assets/cats/growing-code-cat.svg from public GitHub commit count.

Metric: Total public commits authored by the GitHub user (via GitHub Search API).
This metric tracks commit volume only — not code quality or complexity.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

STAGES = [
    {
        "level": 1,
        "name": "Tiny Silicon Kitten",
        "min": 0,
        "max": 50,
        "scale": 0.62,
        "dx": 42,
        "dy": 46,
        "prop": "BREADBOARD",
        "halo": False,
    },
    {
        "level": 2,
        "name": "Growing RTL Cat",
        "min": 50,
        "max": 150,
        "scale": 0.78,
        "dx": 24,
        "dy": 26,
        "prop": "FPGA_DEV",
        "halo": False,
    },
    {
        "level": 3,
        "name": "Large Cyber Cat",
        "min": 150,
        "max": 400,
        "scale": 0.94,
        "dx": 8,
        "dy": 8,
        "prop": "RISCV_LAB",
        "halo": True,
    },
    {
        "level": 4,
        "name": "Evolved Silicon Cat",
        "min": 400,
        "max": 1000,
        "scale": 1.08,
        "dx": -8,
        "dy": -8,
        "prop": "SILICON_CORE",
        "halo": True,
    },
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
    """Return (stage_dict, progress_0_to_1, next_milestone_label)."""
    for st in STAGES:
        if commits < st["max"] or st["level"] == 4:
            span = max(1, st["max"] - st["min"])
            pct = min(1.0, max(0.0, (commits - st["min"]) / span))
            next_lbl = f"{st['max']} commits" if st["level"] < 4 else "MAX TIER"
            return st, pct, next_lbl
    return STAGES[-1], 1.0, "MAX TIER"


def render_svg(username: str, commits: int) -> str:
    stage, pct, next_lbl = pick_stage(commits)
    bar_width = int(round(360 * pct))
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    halo_svg = ""
    if stage["halo"]:
        halo_svg = (
            '<circle cx="145" cy="118" r="76" fill="none" stroke="#55DDF5" '
            'stroke-width="1.3" stroke-dasharray="6 4" opacity="0.65"/>'
        )

    # Smoothly interpolate subtle scale boost within stage so every commit nudges growth
    smooth_scale = round(stage["scale"] + pct * 0.06, 3)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 240" width="860" height="240" role="img" aria-label="Growing code cat for @{username}: Stage {stage['level']} {stage['name']} at {commits} public commits">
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
      .tail {{ transform-origin: 185px 158px; animation: wag 3.2s ease-in-out infinite; }}
      .blink {{ transform-origin: 145px 102px; animation: eyeBlink 5s infinite; }}
      @keyframes wag {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(9deg); }} }}
      @keyframes eyeBlink {{ 0%, 92%, 100% {{ transform: scaleY(1); }} 96% {{ transform: scaleY(0.1); }} }}
    </style>
  </defs>

  <rect width="860" height="240" rx="12" fill="url(#catBg)" stroke="#1E354E" stroke-width="1.5"/>

  <!-- Left: Cat Lab Chamber -->
  <rect x="18" y="18" width="256" height="204" rx="10" fill="#090D14" stroke="#1E324A" stroke-width="1.2"/>
  <text x="32" y="38" fill="#55DDF5" font-size="10" font-weight="700" letter-spacing="1.2" class="mono">BIO_SILICON // LVL {stage['level']}</text>
  {halo_svg}

  <!-- Scaling Cat Group -->
  <g transform="translate({stage['dx']}, {stage['dy']}) scale({smooth_scale})">
    <path class="tail" d="M 182 158 C 216 158, 224 128, 209 115 C 201 108, 194 116, 200 124 C 207 134, 198 148, 178 148" fill="none" stroke="#FF9B42" stroke-width="9" stroke-linecap="round"/>
    <ellipse cx="145" cy="148" rx="34" ry="27" fill="#FF9B42"/>
    <ellipse cx="145" cy="152" rx="19" ry="16" fill="#FFD3A3"/>
    <rect x="120" y="118" width="50" height="7" rx="3.5" fill="#101C2B" stroke="#55DDF5" stroke-width="1.2"/>
    <circle cx="145" cy="121.5" r="3.5" fill="#55DDF5"/>
    <circle cx="145" cy="98" r="26" fill="#FF9B42"/>
    <polygon points="122,84 118,56 138,74" fill="#FF9B42"/>
    <polygon points="168,84 172,56 152,74" fill="#FF9B42"/>
    <polygon points="123,80 121,62 135,74" fill="#FFD3A3"/>
    <polygon points="167,80 169,62 155,74" fill="#FFD3A3"/>
    <g class="blink">
      <circle cx="135" cy="98" r="4.2" fill="#0B0F17"/>
      <circle cx="155" cy="98" r="4.2" fill="#0B0F17"/>
      <circle cx="136.5" cy="96.5" r="1.6" fill="#55DDF5"/>
      <circle cx="156.5" cy="96.5" r="1.6" fill="#55DDF5"/>
    </g>
    <polygon points="142,104 148,104 145,108" fill="#C96A1B"/>
    <path d="M 140 110 Q 142.5 113 145 108 Q 147.5 113 150 110" fill="none" stroke="#0B0F17" stroke-width="1.5" stroke-linecap="round"/>
  </g>

  <!-- Right: Telemetry & Evolution Progress -->
  <g transform="translate(302, 30)">
    <text x="0" y="14" fill="#FF9B42" font-size="11.5" font-weight="700" letter-spacing="1.4" class="mono">GROWING CODE CAT  //  DATA-DRIVEN</text>
    <text x="0" y="46" fill="#E8EDF4" font-size="26" font-weight="800" class="sans">{stage['name']}</text>
    <text x="0" y="72" fill="#8B98A8" font-size="13" class="sans">
      Metric: <tspan fill="#E8EDF4" font-weight="600">{commits} public commits</tspan> authored by @{username}
    </text>

    <!-- Evolution Progress Bar -->
    <text x="0" y="104" fill="#8B98A8" font-size="11" class="mono">STAGE PROGRESS  ({int(pct * 100)}% → {next_lbl})</text>
    <rect x="0" y="114" width="360" height="12" rx="6" fill="#090D14" stroke="#1E354E" stroke-width="1"/>
    <rect x="0" y="114" width="{max(12, bar_width)}" height="12" rx="6" fill="url(#barGrad)"/>

    <!-- Stage Tiers -->
    <g transform="translate(0, 146)" class="mono" font-size="10">
      <text x="0" y="12" fill="{'#FF9B42' if stage['level'] == 1 else '#8B98A8'}">[1] 0–49 Kitten</text>
      <text x="115" y="12" fill="{'#FF9B42' if stage['level'] == 2 else '#8B98A8'}">[2] 50–149 RTL Cat</text>
      <text x="245" y="12" fill="{'#55DDF5' if stage['level'] == 3 else '#8B98A8'}">[3] 150–399 Cyber</text>
      <text x="372" y="12" fill="{'#55DDF5' if stage['level'] == 4 else '#8B98A8'}">[4] 400+ Silicon</text>
    </g>

    <text x="0" y="188" fill="#6F7D8F" font-size="10.5" class="mono">
      Note: Tracks commit count only (not code quality) · Updated {today} UTC
    </text>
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
    parser.add_argument(
        "--commits",
        type=int,
        default=None,
        help="Override commit count instead of querying GitHub API",
    )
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
