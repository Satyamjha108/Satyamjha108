"""Generate static TokyoNight-themed GitHub Stats & Top Languages SVGs."""

from __future__ import annotations

import json
import os
from pathlib import Path
import urllib.request

USERNAME = os.getenv("GITHUB_USERNAME", "Satyamjha108")
TOKEN = os.getenv("GITHUB_TOKEN", "")

LANG_COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Java": "#B07219",
    "Shell": "#89E051",
}


def gh_get(url: str) -> object:
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "Satyamjha108-stats-generator")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def render_stats_svg(user: dict, repos: list[dict]) -> str:
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in repos)
    public_repos = int(user.get("public_repos", len(repos)))
    followers = int(user.get("followers", 0))

    rows = [
        ("Public Repositories", str(public_repos)),
        ("Total Stars Earned", str(total_stars)),
        ("Total Forks", str(total_forks)),
        ("Followers", str(followers)),
    ]

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="420" height="165" viewBox="0 0 420 165">',
        '  <rect width="420" height="165" rx="10" fill="#1a1b27"/>',
        '  <text x="24" y="34" fill="#70a5fd" font-family="Segoe UI, Ubuntu, sans-serif" font-size="16" font-weight="700">'
        f"{USERNAME} — GitHub Stats</text>",
    ]
    y = 64
    for label, val in rows:
        lines.append(
            f'  <text x="24" y="{y}" fill="#a9b1d6" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13">{label}</text>'
        )
        lines.append(
            f'  <text x="396" y="{y}" text-anchor="end" fill="#38bdae" font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" font-weight="700">{val}</text>'
        )
        y += 26
    lines.append("</svg>")
    return "\n".join(lines)


def render_langs_svg(repos: list[dict]) -> str:
    totals: dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        langs = gh_get(r["languages_url"])
        if isinstance(langs, dict):
            for lang, byte_count in langs.items():
                totals[lang] = totals.get(lang, 0) + int(byte_count)

    grand_total = max(1, sum(totals.values()))
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:6]

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="420" height="165" viewBox="0 0 420 165">',
        '  <rect width="420" height="165" rx="10" fill="#1a1b27"/>',
        '  <text x="24" y="34" fill="#70a5fd" font-family="Segoe UI, Ubuntu, sans-serif" font-size="16" font-weight="700">Most Used Languages</text>',
    ]

    bar_x = 24.0
    bar_w = 372.0
    for lang, b in top:
        seg_w = max(2.0, (b / grand_total) * bar_w)
        color = LANG_COLORS.get(lang, "#7aa2f7")
        lines.append(
            f'  <rect x="{bar_x:.1f}" y="50" width="{seg_w:.1f}" height="10" rx="2" fill="{color}"/>'
        )
        bar_x += seg_w

    for idx, (lang, b) in enumerate(top):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 190
        y = 88 + row * 26
        pct = (b / grand_total) * 100.0
        color = LANG_COLORS.get(lang, "#7aa2f7")
        lines.append(f'  <circle cx="{x + 5}" cy="{y - 4}" r="5" fill="{color}"/>')
        lines.append(
            f'  <text x="{x + 16}" y="{y}" fill="#a9b1d6" font-family="Segoe UI, Ubuntu, sans-serif" font-size="12">{lang} ({pct:.1f}%)</text>'
        )

    lines.append("</svg>")
    return "\n".join(lines)


def main() -> None:
    out_dir = Path(os.getenv("OUT_DIR", "dist"))
    out_dir.mkdir(parents=True, exist_ok=True)
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
    assert isinstance(user, dict) and isinstance(repos, list)

    (out_dir / "stats.svg").write_text(render_stats_svg(user, repos), encoding="utf-8")
    (out_dir / "top-langs.svg").write_text(render_langs_svg(repos), encoding="utf-8")


if __name__ == "__main__":
    main()
