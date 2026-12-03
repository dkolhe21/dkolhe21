#!/usr/bin/env python3
"""Generate assets/cats/growing-code-cat.svg from real GitHub data.

Features:
- Real 52-week daily contribution grid rendered as IC chips.
- 2D physics-driven Rocket-Cat (velocity, wall bounces, randomized steering seeded
  by commit data) that physically collides with and eats each active IC chip at its
  exact collision timestamp.
- Sitting Growing Cat + IC Chow bowl scaled by public commits.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import random
import re
import urllib.request
from pathlib import Path

STAGES = [
    {"level": 1, "name": "Tiny Silicon Kitten", "min": 0, "max": 50, "scale": 0.70, "dx": 14, "dy": 66},
    {"level": 2, "name": "Growing RTL Cat", "min": 50, "max": 150, "scale": 0.84, "dx": 4, "dy": 46},
    {"level": 3, "name": "Large Cyber Cat", "min": 150, "max": 400, "scale": 0.96, "dx": -4, "dy": 30},
    {"level": 4, "name": "Evolved Silicon Cat", "min": 400, "max": 1000, "scale": 1.06, "dx": -10, "dy": 18},
]


def fetch_public_commits(username: str, token: str | None = None) -> int:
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


def simulate_physics_hunt(
    targets: list[tuple[float, float, int]],
    bounds: tuple[float, float, float, float],
    seed_key: str,
) -> tuple[list[tuple[float, float, float]], dict[int, int], int]:
    """Simulate a 2D physics Rocket-Cat bouncing & steering into each IC chip."""
    xmin, ymin, xmax, ymax = bounds
    rng = random.Random(seed_key)

    # Start near center of arena with random initial velocity
    px = (xmin + xmax) * 0.5
    py = (ymin + ymax) * 0.5
    angle = rng.uniform(0, 2 * math.pi)
    speed = 7.2
    vx = math.cos(angle) * speed
    vy = math.sin(angle) * speed

    remaining = list(range(len(targets)))
    rng.shuffle(remaining)  # Randomized hunt order seeded by real commit data

    trajectory: list[tuple[float, float, float]] = []
    eat_frames: dict[int, int] = {}

    max_frames = 900
    current_target = remaining.pop(0) if remaining else None

    for frame in range(max_frames):
        trajectory.append((px, py, math.degrees(math.atan2(vy, vx))))

        if current_target is not None:
            tx, ty, _ = targets[current_target]
            dx = tx - px
            dy = ty - py
            dist = math.hypot(dx, dy)

            if dist <= 10.0:
                # Snap to exact chip center on collision so SVG arc-length matches 1:1
                px, py = tx, ty
                trajectory.append((px, py, math.degrees(math.atan2(vy, vx))))
                eat_frames[current_target] = len(trajectory) - 1
                current_target = remaining.pop(0) if remaining else None
                if current_target is None:
                    for _ in range(14):
                        px = max(xmin, min(xmax, px + vx))
                        py = max(ymin, min(ymax, py + vy))
                        if px <= xmin or px >= xmax:
                            vx = -vx
                        if py <= ymin or py >= ymax:
                            vy = -vy
                        trajectory.append((px, py, math.degrees(math.atan2(vy, vx))))
                    break
            else:
                steer = 3.2
                ax = (dx / dist) * steer + rng.uniform(-0.25, 0.25)
                ay = (dy / dist) * steer + rng.uniform(-0.25, 0.25)
                vx += ax
                vy += ay
                spd = math.hypot(vx, vy)
                target_spd = 7.5 if dist > 28 else 5.5
                if spd > 0:
                    vx = (vx / spd) * target_spd
                    vy = (vy / spd) * target_spd
        else:
            vx += rng.uniform(-0.3, 0.3)
            vy += rng.uniform(-0.3, 0.3)

        px += vx
        py += vy

        # Arena wall bounce
        if px < xmin:
            px = xmin
            vx = abs(vx)
        elif px > xmax:
            px = xmax
            vx = -abs(vx)
        if py < ymin:
            py = ymin
            vy = abs(vy)
        elif py > ymax:
            py = ymax
            vy = -abs(vy)

    return trajectory, eat_frames, max(1, len(trajectory) - 1)


def build_grid_and_hunter(
    days: list[tuple[str, int]], commits: int
) -> tuple[str, str, int]:
    """Render taller 53x7 IC chip grid and 2D physics Rocket-Cat."""
    ox, oy = 216, 98
    step_x = 11.7
    step_y = 19.0

    if not days:
        days = [("2026-01-01", 0)] * 364

    first_date = dt.date.fromisoformat(days[0][0])
    start_row = (first_date.weekday() + 1) % 7

    cells_svg: list[str] = []
    targets: list[tuple[float, float, int]] = []
    last_active_date = "none"

    for idx, (date_str, lvl) in enumerate(days):
        pos = start_row + idx
        col = pos // 7
        row = pos % 7
        if col >= 53:
            continue
        cx = round(ox + col * step_x, 1)
        cy = round(oy + row * step_y, 1)

        if lvl == 0:
            cells_svg.append(
                f'<rect x="{cx - 4.2:.1f}" y="{cy - 4.2:.1f}" width="8.4" height="8.4" rx="1.6" '
                f'fill="#0D1520" stroke="#18283B" stroke-width="0.7"/>'
            )
        else:
            targets.append((cx, cy, lvl))
            last_active_date = date_str

    bounds = (ox - 4, oy - 4, ox + 52 * step_x + 4, oy + 6 * step_y + 4)
    seed_key = f"{commits}:{len(targets)}:{last_active_date}"
    trajectory, eat_frames, _ = simulate_physics_hunt(targets, bounds, seed_key)
    assert len(eat_frames) == len(targets), f"Missed chips: {len(targets) - len(eat_frames)}"

    # Compute cumulative arc-length so chip eat keyTimes match SVG animateMotion 1:1
    cum_arc = [0.0]
    for k in range(1, len(trajectory)):
        cum_arc.append(cum_arc[-1] + math.hypot(trajectory[k][0] - trajectory[k - 1][0], trajectory[k][1] - trajectory[k - 1][1]))
    total_arc = max(1.0, cum_arc[-1])
    loop_dur = round(max(8.0, total_arc / 145.0), 1)

    # Render active IC chips with exact arc-length collision timing
    for i, (cx, cy, lvl) in enumerate(targets):
        color = "#55DDF5" if lvl <= 2 else "#FF9B42"
        f_eat = eat_frames.get(i)
        if f_eat is not None:
            t_hit = min(0.985, max(0.005, round(cum_arc[f_eat] / total_arc, 4)))
            t_pre = max(0.001, round(t_hit - 0.004, 4))
            t_rst = 0.992
            anim_op = (
                f'<animate attributeName="opacity" values="1;1;0.1;0.1;1" '
                f'keyTimes="0;{t_pre};{t_hit};{t_rst};1" dur="{loop_dur}s" repeatCount="indefinite"/>'
            )
            burst = (
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2" fill="none" stroke="#FFFFFF" stroke-width="1.5" opacity="0">'
                f'<animate attributeName="r" values="2;2;12;12;2" keyTimes="0;{t_pre};{t_hit};{t_rst};1" dur="{loop_dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;0;0.95;0;0" keyTimes="0;{t_pre};{t_hit};{t_rst};1" dur="{loop_dur}s" repeatCount="indefinite"/>'
                f'</circle>'
            )
        else:
            anim_op = ""
            burst = ""

        cells_svg.append(
            f'<g>'
            f'<line x1="{cx - 5.6:.1f}" y1="{cy - 1.8:.1f}" x2="{cx + 5.6:.1f}" y2="{cy - 1.8:.1f}" stroke="{color}" stroke-width="0.9"/>'
            f'<line x1="{cx - 5.6:.1f}" y1="{cy + 1.8:.1f}" x2="{cx + 5.6:.1f}" y2="{cy + 1.8:.1f}" stroke="{color}" stroke-width="0.9"/>'
            f'<rect x="{cx - 4.4:.1f}" y="{cy - 4.4:.1f}" width="8.8" height="8.8" rx="1.8" fill="#0B131E" stroke="{color}" stroke-width="1.2"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.6" fill="{color}"/>'
            f'{anim_op}'
            f'</g>{burst}'
        )

    path_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y, _ in trajectory)

    rocket_cat_svg = f"""
  <g>
    <animateMotion dur="{loop_dur}s" repeatCount="indefinite" rotate="auto" path="{path_d}"/>
    <polygon points="-18,-3.5 -32,0 -18,3.5" fill="#FF9B42">
      <animate attributeName="points" values="-18,-3.5 -34,0 -18,3.5;-18,-2 -25,0 -18,2;-18,-3.5 -34,0 -18,3.5" dur="0.2s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="-18,-1.6 -25,0 -18,1.6" fill="#55DDF5"/>
    <rect x="-18" y="-5.5" width="9" height="11" rx="2" fill="#101C2B" stroke="#55DDF5" stroke-width="1.1"/>
    <ellipse cx="-2" cy="0" rx="10" ry="7" fill="#FF9B42"/>
    <circle cx="8" cy="0" r="7" fill="#FF9B42"/>
    <polygon points="5,-5.5 3,-12 10.5,-5.5" fill="#FF9B42"/>
    <polygon points="5,5.5 3,12 10.5,5.5" fill="#FF9B42"/>
    <rect x="9" y="-3.8" width="3.8" height="7.6" rx="1.5" fill="#0B0F17" stroke="#55DDF5" stroke-width="1"/>
  </g>"""

    return "\n  ".join(cells_svg), rocket_cat_svg, len(targets)


def render_svg(username: str, commits: int, days: list[tuple[str, int]]) -> str:
    stage, pct, next_lbl = pick_stage(commits)
    bar_width = int(round(260 * pct))
    smooth_scale = round(stage["scale"] + pct * 0.04, 3)
    grid_svg, rocket_cat_svg, active_days = build_grid_and_hunter(days, commits)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 295" width="860" height="295" role="img" aria-label="2D physics Rocket-Cat hunting committed IC chips for @{username}: {commits} public commits, {active_days} active days">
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

  <rect width="860" height="295" rx="12" fill="url(#catBg)" stroke="#1E354E" stroke-width="1.5"/>

  <!-- Left Panel: Sitting Cat + IC Chow Bowl -->
  <rect x="14" y="14" width="176" height="267" rx="10" fill="#090D14" stroke="#1E324A" stroke-width="1.2"/>
  <text x="26" y="36" fill="#55DDF5" font-size="9.5" font-weight="700" letter-spacing="1.1" class="mono">SILICON_LAB // LVL {stage['level']}</text>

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
  <g transform="translate(126, 240)">
    <rect x="-9" y="-10" width="9" height="9" rx="1.5" fill="#0E1724" stroke="#55DDF5" stroke-width="1"/>
    <rect x="2" y="-11" width="9" height="9" rx="1.5" fill="#0E1724" stroke="#FF9B42" stroke-width="1"/>
    <path d="M -20 0 L 26 0 L 20 16 L -14 16 Z" fill="#101C2B" stroke="#55DDF5" stroke-width="1.2"/>
    <text x="3" y="11" text-anchor="middle" fill="#FF9B42" font-size="6.5" font-weight="700" class="mono">IC CHOW</text>
  </g>

  <!-- Right Top: Header & Progress -->
  <g transform="translate(208, 28)">
    <text x="0" y="10" fill="#FF9B42" font-size="11" font-weight="700" letter-spacing="1.2" class="mono">PHYSICS ROCKET-CAT // REAL COMMIT COLLISIONS</text>
    <text x="0" y="36" fill="#E8EDF4" font-size="21" font-weight="800" class="sans">{stage['name']}  ·  <tspan fill="#55DDF5" font-size="14" class="mono">{commits} commits / {active_days} IC days</tspan></text>

    <g transform="translate(370, 24)">
      <text x="0" y="-6" fill="#8B98A8" font-size="9.5" class="mono">{int(pct * 100)}% → {next_lbl}</text>
      <rect x="0" y="0" width="260" height="8" rx="4" fill="#090D14" stroke="#1E354E" stroke-width="1"/>
      <rect x="0" y="0" width="{max(10, bar_width)}" height="8" rx="4" fill="url(#barGrad)"/>
    </g>
  </g>

  <!-- Right Main: Taller 53x7 IC Contribution Arena + 2D Physics Rocket-Cat -->
  <rect x="202" y="78" width="640" height="162" rx="8" fill="#090D14" stroke="#1E324A" stroke-width="1.2"/>
  {grid_svg}
  {rocket_cat_svg}

  <!-- Legend -->
  <g transform="translate(208, 265)" class="mono" font-size="10" fill="#8B98A8">
    <rect x="0" y="-7.5" width="8.5" height="8.5" rx="1.5" fill="#0D1520" stroke="#18283B" stroke-width="0.8"/>
    <text x="14" y="0">Idle Pad</text>
    <rect x="86" y="-7.5" width="8.5" height="8.5" rx="1.5" fill="#0B131E" stroke="#55DDF5" stroke-width="1"/>
    <text x="100" y="0" fill="#55DDF5">IC (1–2)</text>
    <rect x="172" y="-7.5" width="8.5" height="8.5" rx="1.5" fill="#0B131E" stroke="#FF9B42" stroke-width="1"/>
    <text x="186" y="0" fill="#FF9B42">Hot IC (3–4)</text>
    <text x="632" y="0" text-anchor="end" fill="#55DDF5">Physics path updates with every new commit</text>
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
