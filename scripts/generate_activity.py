"""Render a self-contained, theme-aware SVG from GitHub's contribution API.

Uses only the Python standard library. Run inside GitHub Actions, where
GH_TOKEN is provided automatically. --placeholder writes an honest initial
asset before the first successful workflow run.
"""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "assets" / "contributions.svg"
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date weekday contributionCount contributionLevel }
        }
      }
    }
  }
}
"""
STYLE = """
<style>
  .bg{fill:#f8fafc;stroke:#d0d7de}
  .ink{fill:#24292f}.muted{fill:#57606a}
  .l0{fill:#dfe5ec}.l1{fill:#bfdbf4}.l2{fill:#80b7e0}.l3{fill:#4587bd}.l4{fill:#1e5b91}
  .beam{stroke:#4c92bc;fill:none}.spark{fill:#fff;stroke:#367aa9}
  @media(prefers-color-scheme:dark){
    .bg{fill:#101722;stroke:#344555}
    .ink{fill:#e6edf3}.muted{fill:#9aafc5}
    .l0{fill:#263343}.l1{fill:#305877}.l2{fill:#437da8}.l3{fill:#70b1df}.l4{fill:#c4ebff}
    .beam{stroke:#b8eaff}.spark{fill:#fff;stroke:#b8eaff}
  }
  text{font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}
</style>
"""


def fetch_calendar(login, token):
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-activity-generator"},
    )
    with urlopen(request, timeout=30) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub GraphQL: " + "; ".join(
            item.get("message", "Unknown error") for item in result["errors"]))
    user = result.get("data", {}).get("user")
    if not user:
        raise RuntimeError("GitHub user not found")
    return user["contributionsCollection"]["contributionCalendar"]


def render(calendar=None):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="740" height="182" viewBox="0 0 740 182" role="img" aria-labelledby="title">',
        '<title id="title">GitHub contribution activity / Actividad de GitHub</title>',
        STYLE, '<rect class="bg" x=".5" y=".5" width="739" height="181" rx="13"/>',
        '<text class="ink" x="20" y="27" font-size="13" font-weight="650">CONTRIBUTION ACTIVITY / ACTIVIDAD</text>'
    ]
    if calendar is None:
        parts += [
            '<text class="muted" x="20" y="56" font-size="12">Waiting for the first GitHub Actions run.</text>',
            '<text class="muted" x="20" y="74" font-size="12">Esperando la primera ejecución de GitHub Actions.</text>',
            '<rect x="20" y="106" width="700" height="7" rx="3" class="l0"/>',
            '<rect x="20" y="106" width="60" height="7" rx="3" class="l2"><animate attributeName="x" values="20;660;20" dur="3s" repeatCount="indefinite"/></rect>'
        ]
    else:
        weeks = calendar["weeks"]
        days = [d for w in weeks for d in w["contributionDays"]]
        if not days or len(weeks) > 54:
            raise ValueError("Unexpected contribution calendar dimensions")
        total = int(calendar["totalContributions"])
        active = sum(int(d["contributionCount"]) > 0 for d in days)
        parts.append(f'<text class="muted" x="720" y="27" text-anchor="end" font-size="11">{total:,} contributions · {active} active days</text>')
        x0, y0, step = 40, 54, 12.5
        last_month = None
        last_label_column = -99
        for col, week in enumerate(weeks):
            for day in week["contributionDays"]:
                dt = date.fromisoformat(day["date"])
                if dt.month != last_month:
                    if col - last_label_column >= 3:
                        parts.append(f'<text class="muted" x="{x0+col*step:g}" y="47" font-size="9">{dt.strftime("%b")}</text>')
                        last_label_column = col
                    last_month = dt.month
                row = int(day["weekday"])
                if not 0 <= row <= 6:
                    raise ValueError("Invalid weekday")
                count = int(day["contributionCount"])
                level = LEVELS[day["contributionLevel"]]
                x, y = x0 + col * step, y0 + row * step
                parts.append(f'<rect class="l{level}" x="{x:g}" y="{y:g}" width="10" height="10" rx="2"><title>{escape(dt.isoformat())}: {count}</title></rect>')
        for row, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
            parts.append(f'<text class="muted" x="9" y="{y0+row*step+8:g}" font-size="8">{label}</text>')
        end_x = x0 + (len(weeks)-1)*step + 5
        # Silver energy scanner travels across the real calendar without changing data.
        parts += [
            f'<g opacity=".85"><animateTransform attributeName="transform" type="translate" values="0 0;{end_x-x0-5:g} 0;0 0" keyTimes="0;.86;1" dur="12s" repeatCount="indefinite"/>',
            f'<path class="beam" d="M{x0+5} 53V139" stroke-width=".85" stroke-dasharray="3 4"/>',
            f'<path class="spark" d="M{x0+5} 49l3.5 6-3.5 6-3.5-6Z" stroke-width=".8"/></g>',
            '<text class="muted" x="20" y="165" font-size="10">Past year · Visible activity / Último año</text>',
            '<text class="muted" x="614" y="165" font-size="9" text-anchor="end">Less</text>',
        ]
        for i in range(5):
            parts.append(f'<rect class="l{i}" x="{620+i*13}" y="156" width="10" height="10" rx="2"/>')
        parts.append('<text class="muted" x="693" y="165" font-size="9">More</text>')
    return "\n".join(parts + ["</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--placeholder", action="store_true")
    args = parser.parse_args()
    if args.placeholder:
        calendar = None
    else:
        user, token = os.getenv("GH_USER"), os.getenv("GH_TOKEN")
        if not user or not token:
            parser.error("GH_USER and GH_TOKEN are required")
        calendar = fetch_calendar(user, token)
    # Do not replace a working asset if the fetch or render fails.
    svg = render(calendar)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"Could not update contribution SVG: {error}")
