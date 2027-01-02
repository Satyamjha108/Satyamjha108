#!/usr/bin/env python3
"""Render dual-theme (dark + light) Apple Liquid Glass animated SVG Bento cards
into cards/ for Satyamjha108's GitHub profile README.

Zero third-party dependencies (100% Python stdlib). Every SVG uses only
GitHub-sandbox-safe primitives: inline CSS @keyframes, SMIL animations,
radial/linear gradients, clipPaths, and prefers-reduced-motion guards.
"""
import datetime
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA_PATH = os.path.join(ROOT, "data", "contributions.json")
PORTRAIT_PATH = os.path.join(ROOT, "assets", "portrait-ascii.txt")
OUT_DIR = os.path.join(ROOT, "cards")

W = 880
GAP = 12
BOTTOM = 12
COL3 = W / 3.0
COL2 = W / 2.0

SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Monaco, Consolas, monospace"

THEMES = {
    "dark": {
        "card_bg": "#080c14",
        "card_top": "#111827",
        "card_bot": "#070b12",
        "border": "rgba(255,255,255,0.14)",
        "specular": "rgba(255,255,255,0.28)",
        "text": "#f8fafc",
        "sub": "#94a3b8",
        "muted": "#64748b",
        "chip_bg": "rgba(255,255,255,0.06)",
        "chip_border": "rgba(255,255,255,0.13)",
        "chip_text": "#e2e8f0",
        "emerald": "#10b981",
        "emerald_soft": "#6ee7b7",
        "cyan": "#38bdf8",
        "cyan_soft": "#7dd3fc",
        "violet": "#8b5cf6",
        "violet_soft": "#c4b5fd",
        "amber": "#f59e0b",
        "amber_soft": "#fde68a",
        "dot_grid": "rgba(255,255,255,0.08)",
        "sheen": "rgba(255,255,255,0.09)",
        "ascii": "#6ee7b7",
        "ascii_bg": "rgba(16,185,129,0.06)",
        "ascii_border": "rgba(110,231,183,0.18)",
        "hm_levels": ["#111827", "#064e3b", "#059669", "#10b981", "#38bdf8"],
        "hm_stroke": "rgba(255,255,255,0.06)",
        "bar_muted": "rgba(148,163,184,0.24)",
        "aura1": "rgba(16,185,129,0.26)",
        "aura2": "rgba(56,189,248,0.22)",
        "aura3": "rgba(139,92,246,0.20)",
    },
    "light": {
        "card_bg": "#f8fafc",
        "card_top": "#ffffff",
        "card_bot": "#eef2f6",
        "border": "rgba(15,23,42,0.12)",
        "specular": "rgba(255,255,255,0.95)",
        "text": "#0f172a",
        "sub": "#475569",
        "muted": "#64748b",
        "chip_bg": "rgba(15,23,42,0.045)",
        "chip_border": "rgba(15,23,42,0.10)",
        "chip_text": "#1e293b",
        "emerald": "#059669",
        "emerald_soft": "#047857",
        "cyan": "#0284c7",
        "cyan_soft": "#0369a1",
        "violet": "#7c3aed",
        "violet_soft": "#6d28d9",
        "amber": "#d97706",
        "amber_soft": "#b45309",
        "dot_grid": "rgba(15,23,42,0.07)",
        "sheen": "rgba(255,255,255,0.55)",
        "ascii": "#0f172a",
        "ascii_bg": "rgba(2,132,199,0.05)",
        "ascii_border": "rgba(15,23,42,0.10)",
        "hm_levels": ["#e2e8f0", "#a7f3d0", "#34d399", "#059669", "#0284c7"],
        "hm_stroke": "rgba(15,23,42,0.05)",
        "bar_muted": "rgba(15,23,42,0.12)",
        "aura1": "rgba(16,185,129,0.16)",
        "aura2": "rgba(56,189,248,0.18)",
        "aura3": "rgba(139,92,246,0.12)",
    },
}

BASE_CSS = """
@keyframes fadeUp{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes pulseDot{0%,100%{opacity:1}50%{opacity:.45}}
@keyframes ringOut{0%{opacity:.75;transform:scale(.5)}100%{opacity:0;transform:scale(2.6)}}
@keyframes sheen{0%{transform:translateX(-340px) skewX(-20deg)}28%,100%{transform:translateX(1180px) skewX(-20deg)}}
@keyframes barGrow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes barSlide{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes waveDraw{0%{stroke-dashoffset:240}100%{stroke-dashoffset:0}}
@keyframes scanY{0%{transform:translateY(0)}50%{transform:translateY(34px)}100%{transform:translateY(0)}}
@keyframes beamFlow{0%{stroke-dashoffset:24}100%{stroke-dashoffset:0}}
.fu{opacity:0;animation:fadeUp .65s cubic-bezier(.22,1,.36,1) both}
.fi{opacity:0;animation:fadeIn .45s ease both}
.pd{animation:pulseDot 2s ease-in-out infinite}
.rg{transform-box:fill-box;transform-origin:center;animation:ringOut 2.2s ease-out infinite}
.sh{animation:sheen 7.5s ease-in-out infinite}
.bg{transform-box:fill-box;transform-origin:50% 100%;animation:barGrow .85s cubic-bezier(.22,1,.36,1) both}
.bs{transform-box:fill-box;transform-origin:0% 50%;animation:barSlide .9s cubic-bezier(.22,1,.36,1) both}
.wd{stroke-dasharray:240;animation:waveDraw 2.2s ease-in-out infinite alternate}
.sc{animation:scanY 2.8s ease-in-out infinite}
.bf{stroke-dasharray:5 4;animation:beamFlow 1.1s linear infinite}
@media (prefers-reduced-motion: reduce){
  .fu,.fi,.pd,.rg,.sh,.bg,.bs,.wd,.sc,.bf{animation:none!important;opacity:1!important;transform:none!important}
  .sh,.rg{display:none}
}
"""


def write_svg(name, content):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def wrap_canvas(w, h, body, label, left=0.0, right=0.0, bottom=BOTTOM):
    tw = w + left + right
    th = h + bottom
    inner = f'<g transform="translate({left:.2f} 0)">{body}</g>' if left else body
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw:.2f}" height="{th}" '
        f'viewBox="0 0 {tw:.2f} {th}" role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title>"
        f"<style>{BASE_CSS}</style>{inner}</svg>"
    )


def glass_shell(gid, w, h, t, rx=18, accent=None, dot_grid=False, sheen_delay=0.0):
    acc = accent or t["emerald"]
    dots = ""
    if dot_grid:
        dots = (
            f'<pattern id="{gid}_dots" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="2" cy="2" r="1" fill="{t["dot_grid"]}"/></pattern>'
            f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#{gid}_dots)"/>'
        )
    return f"""
<defs>
  <linearGradient id="{gid}_bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['card_top']}"/>
    <stop offset="100%" stop-color="{t['card_bot']}"/>
  </linearGradient>
  <linearGradient id="{gid}_rim" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['specular']}" stop-opacity="0.7"/>
    <stop offset="35%" stop-color="{t['border']}" stop-opacity="0.3"/>
    <stop offset="100%" stop-color="{t['border']}" stop-opacity="0.1"/>
  </linearGradient>
  <radialGradient id="{gid}_glow" cx="12%" cy="0%" r="72%">
    <stop offset="0%" stop-color="{acc}" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="{acc}" stop-opacity="0"/>
  </radialGradient>
  <clipPath id="{gid}_clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>
</defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="url(#{gid}_bg)" stroke="{t['border']}" stroke-width="1"/>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="url(#{gid}_glow)"/>
{dots}
<g clip-path="url(#{gid}_clip)">
  <rect class="sh" style="animation-delay:{sheen_delay:.1f}s" x="0" y="0" width="90" height="{h}" fill="{t['sheen']}"/>
</g>
<line x1="{rx}" y1="1.2" x2="{w - rx}" y2="1.2" stroke="{t['specular']}" stroke-opacity="0.48" stroke-width="1"/>
"""


def pill(x, y, w, text, t, accent=None, bg=None):
    fg = accent or t["chip_text"]
    fill = bg or t["chip_bg"]
    border = accent if accent else t["chip_border"]
    b_op = 'stroke-opacity="0.42"' if accent else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{fill}" stroke="{border}" stroke-width="1" {b_op}/>'
        f'<text x="{x + w / 2:.1f}" y="{y + 15.8}" text-anchor="middle" fill="{fg}" font-family="{MONO}" font-size="10.8" font-weight="600">{escape(text)}</text>'
    )


def render_hero(theme_name, t, portrait_lines):
    h = 316
    gid = f"hero_{theme_name}"
    ascii_svg = []
    for i, line in enumerate(portrait_lines):
        y = 48 + i * 7.8
        delay = 0.2 + i * 0.022
        ascii_svg.append(
            f'<text class="fi" style="animation-delay:{delay:.3f}s" xml:space="preserve" '
            f'x="608" y="{y:.1f}" fill="{t["ascii"]}" fill-opacity="0.88" '
            f'font-family="{MONO}" font-size="6.4" textLength="224" lengthAdjust="spacing">{escape(line)}</text>'
        )

    body = f"""
<defs>
  <linearGradient id="{gid}_name" gradientUnits="userSpaceOnUse" x1="40" y1="0" x2="460" y2="0">
    <stop offset="0%" stop-color="{t['text']}"/>
    <stop offset="40%" stop-color="{t['emerald_soft']}"/>
    <stop offset="68%" stop-color="{t['cyan_soft']}"/>
    <stop offset="100%" stop-color="{t['text']}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-280 0;320 0;-280 0" dur="9s" repeatCount="indefinite"/>
  </linearGradient>
  <radialGradient id="{gid}_a2" cx="88%" cy="18%" r="48%">
    <stop offset="0%" stop-color="{t['aura2']}"/>
    <stop offset="100%" stop-color="{t['aura2']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{gid}_a3" cx="55%" cy="100%" r="46%">
    <stop offset="0%" stop-color="{t['aura3']}"/>
    <stop offset="100%" stop-color="{t['aura3']}" stop-opacity="0"/>
  </radialGradient>
</defs>
{glass_shell(gid, W, h, t, rx=22, accent=t['emerald'], dot_grid=True, sheen_delay=0.8)}
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="22" fill="url(#{gid}_a2)"/>
<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="22" fill="url(#{gid}_a3)"/>

<!-- Live status badge -->
<g class="fu" style="animation-delay:0.05s">
  <rect x="38" y="34" width="296" height="28" rx="14" fill="{t['chip_bg']}" stroke="{t['emerald']}" stroke-opacity="0.45"/>
  <circle class="rg" cx="56" cy="48" r="4" fill="{t['emerald']}"/>
  <circle class="pd" cx="56" cy="48" r="3.6" fill="{t['emerald']}"/>
  <text x="69" y="51.8" fill="{t['emerald_soft']}" font-family="{MONO}" font-size="10.4" font-weight="600" letter-spacing="0.4">OPEN TO INTERNSHIPS &amp; HACKATHONS</text>
</g>

<!-- Editorial sweeping gradient name -->
<g class="fu" style="animation-delay:0.14s">
  <text x="38" y="124" fill="url(#{gid}_name)" font-family="{SANS}" font-size="52" font-weight="800" letter-spacing="-1.6">Satyam Kumar</text>
  <text x="40" y="156" fill="{t['sub']}" font-family="{SANS}" font-size="14.2" font-weight="500">AI-First Developer · B.Tech AI &amp; ML @ Sandip University (2026–2030)</text>
</g>

<!-- Crisp summary lines -->
<g class="fu" style="animation-delay:0.24s">
  <text x="40" y="192" fill="{t['text']}" fill-opacity="0.88" font-family="{SANS}" font-size="14">Using AI and technology to better myself and the people around me.</text>
  <text x="40" y="213" fill="{t['text']}" fill-opacity="0.88" font-family="{SANS}" font-size="14">Creator of Phone Link for Mac, Tare Suite, and MacLink Hotspot.</text>
</g>

<!-- Focus chips -->
<g class="fu" style="animation-delay:0.32s">
  {pill(40, 236, 134, "SwiftUI · Kotlin", t, accent=t['cyan_soft'])}
  {pill(184, 236, 128, "Local-First AI", t, accent=t['emerald_soft'])}
  {pill(322, 236, 114, "Edge MLOps", t, accent=t['violet_soft'])}
  {pill(446, 236, 116, "Homebrew Tap", t, accent=t['amber_soft'])}
</g>

<!-- Terminal signature footer -->
<g class="fu" style="animation-delay:0.4s">
  <text x="40" y="290" fill="{t['muted']}" font-family="{MONO}" font-size="11">❯ satyam@m5-air:~/systems  ·  Nashik, IN  ·  satyamkumar.me</text>
</g>

<!-- Glowing ASCII portrait panel -->
<rect x="590" y="26" width="258" height="264" rx="18" fill="{t['ascii_bg']}" stroke="{t['ascii_border']}" stroke-width="1"/>
<line x1="606" y1="27" x2="832" y2="27" stroke="{t['specular']}" stroke-opacity="0.35"/>
{''.join(ascii_svg)}
<text x="719" y="282" text-anchor="middle" fill="{t['muted']}" font-family="{MONO}" font-size="9.5" letter-spacing="0.8">SYS.PORTRAIT // SATYAM.PNG</text>
"""
    write_svg(f"hero-{theme_name}.svg", wrap_canvas(W, h, body, "Satyam Kumar — Local-First AI & Native Systems"))


def render_kpi_tiles(theme_name, t):
    h = 116
    w = COL3 - (GAP * 2 / 3.0)

    # Tile 1: OSS PRs
    b1 = f"""
{glass_shell(f'k1_{theme_name}', w, h, t, rx=18, accent=t['emerald'], sheen_delay=1.2)}
<circle class="rg" cx="28" cy="28" r="4" fill="{t['emerald']}"/>
<circle class="pd" cx="28" cy="28" r="3.6" fill="{t['emerald']}"/>
<text x="40" y="31.5" fill="{t['muted']}" font-family="{MONO}" font-size="10.2" font-weight="600" letter-spacing="0.8">UPSTREAM OSS PRS</text>
<text x="22" y="71" fill="{t['emerald_soft']}" font-family="{SANS}" font-size="34" font-weight="800" letter-spacing="-1">8 Open</text>
<text x="22" y="95" fill="{t['sub']}" font-family="{MONO}" font-size="10.4">litellm · openllmetry ×3 · lists ×4</text>
"""
    write_svg(f"kpi-oss-{theme_name}.svg", wrap_canvas(w, h, b1, "8 open upstream pull requests", right=GAP * 2 / 3.0))

    # Tile 2: #1 Google SEO
    b2 = f"""
{glass_shell(f'k2_{theme_name}', w, h, t, rx=18, accent=t['cyan'], sheen_delay=2.4)}
<rect x="20" y="23" width="8" height="8" rx="2" fill="{t['cyan']}"/>
<text x="35" y="31.5" fill="{t['muted']}" font-family="{MONO}" font-size="10.2" font-weight="600" letter-spacing="0.8">PHONE LINK FOR MAC</text>
<text x="22" y="71" fill="{t['cyan_soft']}" font-family="{SANS}" font-size="34" font-weight="800" letter-spacing="-1">#1 SEO</text>
<text x="22" y="95" fill="{t['sub']}" font-family="{MONO}" font-size="10.4">brew cask · v2.0.0 releases · ★4</text>
"""
    write_svg(
        f"kpi-seo-{theme_name}.svg",
        wrap_canvas(w, h, b2, "Phone Link for Mac #1 on Google for phone link mac satyam kumar and satyam", left=GAP / 3.0, right=GAP / 3.0),
    )

    # Tile 3: Local Lab Benchmarks
    b3 = f"""
{glass_shell(f'k3_{theme_name}', w, h, t, rx=18, accent=t['violet'], sheen_delay=3.6)}
<rect x="20" y="23" width="8" height="8" rx="4" fill="{t['violet']}"/>
<text x="35" y="31.5" fill="{t['muted']}" font-family="{MONO}" font-size="10.2" font-weight="600" letter-spacing="0.8">LOCAL AI LAB (16GB)</text>
<text x="22" y="71" fill="{t['violet_soft']}" font-family="{SANS}" font-size="34" font-weight="800" letter-spacing="-1">14.2ms</text>
<rect x="166" y="48" width="96" height="6" rx="3" fill="{t['bar_muted']}"/>
<rect class="bs" style="animation-delay:.2s" x="166" y="48" width="78" height="6" rx="3" fill="{t['emerald']}"/>
<rect x="166" y="61" width="96" height="6" rx="3" fill="{t['bar_muted']}"/>
<rect class="bs" style="animation-delay:.35s" x="166" y="61" width="90" height="6" rx="3" fill="{t['cyan']}"/>
<rect x="166" y="74" width="96" height="6" rx="3" fill="{t['bar_muted']}"/>
<rect class="bs" style="animation-delay:.5s" x="166" y="74" width="64" height="6" rx="3" fill="{t['violet']}"/>
<text x="22" y="95" fill="{t['sub']}" font-family="{MONO}" font-size="10.4">INT8 p50 · 94.8% RRF · 175ms boot</text>
"""
    write_svg(f"kpi-lab-{theme_name}.svg", wrap_canvas(w, h, b3, "Local AI Lab 14.2ms INT8 p50", left=GAP * 2 / 3.0))


def render_heatmap(theme_name, t, data):
    h = 188
    gid = f"hm_{theme_name}"
    days = data["days"]
    # Group into columns of 7 aligned by weekday (Sunday=0..Saturday=6)
    first_dt = datetime.date.fromisoformat(days[0]["date"])
    pad = (first_dt.weekday() + 1) % 7  # GitHub uses Sun=0
    padded = [None] * pad + days
    weeks = [padded[i : i + 7] for i in range(0, len(padded), 7)]
    weeks = weeks[-53:]

    cell = 12.2
    gap = 3.2
    step = cell + gap
    grid_w = len(weeks) * step - gap
    start_x = (W - grid_w) / 2.0
    start_y = 62

    cells_svg = []
    month_labels = []
    seen_months = set()
    for wi, week in enumerate(weeks):
        x = start_x + wi * step
        for d in week:
            if d:
                ym = d["date"][:7]
                if ym not in seen_months and d["date"][8:10] <= "07":
                    seen_months.add(ym)
                    lbl = datetime.date.fromisoformat(d["date"]).strftime("%b")
                    month_labels.append(
                        f'<text x="{x:.1f}" y="53" fill="{t["muted"]}" font-family="{MONO}" font-size="9.5">{lbl}</text>'
                    )
                break
        for di, d in enumerate(week):
            if not d:
                continue
            y = start_y + di * step
            lvl = max(0, min(4, d["level"]))
            color = t["hm_levels"][lvl]
            delay = min(1.8, wi * 0.018 + di * 0.008)
            cells_svg.append(
                f'<rect class="fi" style="animation-delay:{delay:.3f}s" x="{x:.1f}" y="{y:.1f}" '
                f'width="{cell:.1f}" height="{cell:.1f}" rx="3.2" fill="{color}" stroke="{t["hm_stroke"]}" stroke-width="0.6"/>'
            )

    legend_x = W - 134
    legend = []
    for lvl in range(5):
        legend.append(
            f'<rect x="{legend_x + lvl * 15}" y="22" width="11" height="11" rx="2.5" fill="{t["hm_levels"][lvl]}"/>'
        )

    body = f"""
{glass_shell(gid, W, h, t, rx=18, accent=t['emerald'], sheen_delay=2.0)}
<text x="32" y="32" fill="{t['text']}" font-family="{SANS}" font-size="14" font-weight="700">Contribution Telemetry</text>
<text x="192" y="32" fill="{t['muted']}" font-family="{MONO}" font-size="10.5">· {data['total']} contributions in last 12 months · refreshed daily</text>
<text x="{legend_x - 32}" y="31" fill="{t['muted']}" font-family="{MONO}" font-size="9.5">Less</text>
{''.join(legend)}
<text x="{legend_x + 78}" y="31" fill="{t['muted']}" font-family="{MONO}" font-size="9.5">More</text>
{''.join(month_labels)}
{''.join(cells_svg)}
"""
    write_svg(f"heatmap-{theme_name}.svg", wrap_canvas(W, h, body, f"GitHub contributions heatmap: {data['total']} contributions"))


def render_activity(theme_name, t, data):
    h = 190
    gid = f"act_{theme_name}"
    monthly = data["monthly"]
    max_c = max((m["count"] for m in monthly), default=1) or 1

    chart_x = 34
    chart_w = 500
    base_y = 148
    max_bh = 82
    slot = chart_w / max(len(monthly), 1)
    bar_w = slot * 0.58

    bars = []
    for i, m in enumerate(monthly):
        x = chart_x + i * slot + (slot - bar_w) / 2
        bh = max(4, (m["count"] / max_c) * max_bh) if m["count"] > 0 else 3
        y = base_y - bh
        is_peak = m["count"] == max_c and max_c > 0
        fill = f"url(#{gid}_peak)" if is_peak else (t["cyan"] if m["count"] > 0 else t["bar_muted"])
        bars.append(
            f'<rect class="bg" style="animation-delay:{0.08 + i * 0.045:.2f}s" x="{x:.1f}" y="{y:.1f}" '
            f'width="{bar_w:.1f}" height="{bh:.1f}" rx="4" fill="{fill}"/>'
        )
        if m["count"] > 0:
            bars.append(
                f'<text class="fi" style="animation-delay:{0.2 + i * 0.045:.2f}s" x="{x + bar_w / 2:.1f}" '
                f'y="{y - 6:.1f}" text-anchor="middle" fill="{t["text"]}" font-family="{MONO}" font-size="9.2" font-weight="600">{m["count"]}</text>'
            )
        bars.append(
            f'<text x="{x + bar_w / 2:.1f}" y="{base_y + 18}" text-anchor="middle" fill="{t["muted"]}" font-family="{MONO}" font-size="9.5">{m["label"]}</text>'
        )

    best = data["best_day"]
    stats = [
        ("TOTAL", f"{data['total']}", t["emerald_soft"]),
        ("BEST DAY", f"{best['count']}", t["cyan_soft"]),
        ("STREAK", f"{data['current_streak']['length']}d", t["violet_soft"]),
        ("LONGEST", f"{data['longest_streak']['length']}d", t["amber_soft"]),
    ]
    stat_svg = []
    for i, (lbl, val, col) in enumerate(stats):
        sx = 568 + (i % 2) * 144
        sy = 42 + (i // 2) * 68
        stat_svg.append(
            f'<rect x="{sx}" y="{sy}" width="132" height="58" rx="12" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}"/>'
            f'<text x="{sx + 14}" y="{sy + 21}" fill="{t["muted"]}" font-family="{MONO}" font-size="9.4" font-weight="600" letter-spacing="0.6">{lbl}</text>'
            f'<text x="{sx + 14}" y="{sy + 46}" fill="{col}" font-family="{SANS}" font-size="22" font-weight="800">{val}</text>'
        )

    body = f"""
<defs>
  <linearGradient id="{gid}_peak" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['emerald_soft']}"/>
    <stop offset="100%" stop-color="{t['emerald']}"/>
  </linearGradient>
</defs>
{glass_shell(gid, W, h, t, rx=18, accent=t['cyan'], sheen_delay=4.0)}
<text x="34" y="34" fill="{t['text']}" font-family="{SANS}" font-size="14" font-weight="700">12-Month Velocity</text>
<line x1="34" y1="{base_y}" x2="{chart_x + chart_w}" y2="{base_y}" stroke="{t['border']}" stroke-width="1"/>
{''.join(bars)}
{''.join(stat_svg)}
"""
    write_svg(f"activity-{theme_name}.svg", wrap_canvas(W, h, body, f"12-month activity velocity and streaks"))


def render_section_title(name, theme_name, t, title, subtitle):
    h = 46
    body = f"""
<rect x="4" y="13" width="4" height="20" rx="2" fill="{t['emerald']}"/>
<text x="18" y="29" fill="{t['text']}" font-family="{SANS}" font-size="18" font-weight="750" letter-spacing="-0.4">{escape(title)}</text>
<text x="{W - 4}" y="28" text-anchor="end" fill="{t['muted']}" font-family="{MONO}" font-size="10.8">{escape(subtitle)}</text>
"""
    write_svg(f"{name}-{theme_name}.svg", wrap_canvas(W, h, body, title, bottom=4))


def repo_visual(kind, t):
    if kind == "portage":
        return f"""
<g fill="none" stroke="#4DB6AC" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
<rect x="359" y="35" width="40" height="22" rx="8" stroke="#429990"/>
<path d="M369 35V24h20v11M375 29h8M379 57v8q0 10 10 10h15l-5-5m5 5-5 5"/>
<path d="M389 46h-20l5-5m-5 5 5 5" stroke="{t['text']}"/>
</g>
"""
    if kind == "wellbeing":
        return f"""
<circle cx="380" cy="52" r="27" fill="none" stroke="{t['border']}" stroke-width="5"/>
<path d="M380 25a27 27 0 1 1-27 27" fill="none" stroke="{t['amber_soft']}" stroke-width="5" stroke-linecap="round"/>
<path d="M380 36v16l12 6" fill="none" stroke="{t['text']}" stroke-width="3" stroke-linecap="round"/>
"""
    if kind == "tare":
        return f"""
<g transform="translate(4 0)">
<circle cx="378" cy="52" r="24" fill="none" stroke="{t['border']}" stroke-width="6"/>
<path d="M378 28 A24 24 0 1 1 356 62" fill="none" stroke="{t['emerald_soft']}" stroke-width="6" stroke-linecap="round"/>
<rect x="369" y="49" width="18" height="5" rx="2.5" fill="{t['text']}"/>
</g>
"""
    if kind == "phone":
        return f"""
<g transform="translate(4 0)">
<rect x="336" y="26" width="32" height="52" rx="7" fill="none" stroke="{t['cyan_soft']}" stroke-width="1.6"/>
<rect x="342" y="33" width="20" height="34" rx="2" fill="{t['cyan']}" fill-opacity="0.18"/>
<line class="bf" x1="368" y1="52" x2="394" y2="52" stroke="{t['emerald_soft']}" stroke-width="2"/>
<rect x="394" y="34" width="22" height="36" rx="4" fill="none" stroke="{t['emerald_soft']}" stroke-width="1.6"/>
<circle class="pd" cx="405" cy="64" r="1.5" fill="{t['emerald_soft']}"/>
</g>
"""
    if kind == "awdl":
        return f"""
<g transform="translate(4 0)">
<rect x="336" y="34" width="24" height="36" rx="4" fill="none" stroke="{t['amber_soft']}" stroke-width="1.6"/>
<line class="bf" x1="360" y1="52" x2="394" y2="52" stroke="{t['emerald_soft']}" stroke-width="2"/>
<rect x="394" y="28" width="24" height="48" rx="4" fill="none" stroke="{t['amber_soft']}" stroke-width="1.6"/>
<circle class="pd" cx="377" cy="52" r="2.2" fill="{t['amber_soft']}"/>
</g>
"""
    if kind == "rag":
        return f"""
<g transform="translate(4 0)">
<rect x="336" y="64" width="12" height="14" rx="2" fill="{t['violet']}" fill-opacity="0.45"/>
<rect class="bg" style="animation-delay:.1s" x="354" y="48" width="12" height="30" rx="2" fill="{t['cyan']}"/>
<rect class="bg" style="animation-delay:.25s" x="372" y="30" width="12" height="48" rx="2" fill="{t['emerald']}"/>
<rect class="bg" style="animation-delay:.4s" x="390" y="40" width="12" height="38" rx="2" fill="{t['violet_soft']}"/>
<rect x="408" y="56" width="12" height="22" rx="2" fill="{t['cyan']}" fill-opacity="0.5"/>
</g>
"""
    if kind == "shield":
        return f"""
<g transform="translate(4 0)">
<path d="M376 26 L406 36 V54 C406 67 394 76 376 82 C358 76 346 67 346 54 V36 Z" fill="{t['amber']}" fill-opacity="0.12" stroke="{t['amber_soft']}" stroke-width="1.6"/>
<line class="sc" x1="352" y1="36" x2="400" y2="36" stroke="{t['emerald_soft']}" stroke-width="2" stroke-linecap="round"/>
</g>
"""
    return f"""
<g transform="translate(4 0)">
<rect x="336" y="28" width="84" height="50" rx="8" fill="{t['chip_bg']}" stroke="{t['chip_border']}"/>
<polyline class="wd" points="342,64 354,54 364,60 376,38 388,52 398,42 414,48" fill="none" stroke="{t['emerald_soft']}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</g>
"""


def render_repo_cards(theme_name, t):
    h = 166
    w = COL2 - GAP / 2.0
    repos = [
        {
            "file": "repo-portage", "title": "Portage",
            "tag": "MACOS + ANDROID · v0.1.0 · MIT",
            "l1": "Browse Android photos over USB, preview",
            "l2": "videos and copy files from the app or CLI.",
            "chips": [("Swift 6", 68), ("C11", 48), ("libusb", 62), ("Homebrew", 76)],
            "accent": "#429990", "accent_soft": "#4DB6AC" if theme_name == "dark" else "#257169",
            "kind": "portage", "side": "left", "delay": 0.6,
        },
        {
            "file": "repo-wellbeing", "title": "Mac Digital Wellbeing",
            "tag": "MACOS · v0.3.0 · MENU BAR",
            "l1": "Track screen time and battery use by app.",
            "l2": "See how much energy remains unattributed.",
            "chips": [("Swift 6", 68), ("Blood", 56), ("WASM32", 68), ("CLI", 48)],
            "accent": t["amber"], "accent_soft": t["amber_soft"],
            "kind": "wellbeing", "side": "right", "delay": 0.8,
        },
        {
            "file": "repo-tare",
            "title": "Tare Suite — Offline Cleaner",
            "tag": "MACOS + IOS + ANDROID · v1.1.0 · MIT",
            "l1": "Reclaimed ~70 GiB on Apple Silicon: Ollama",
            "l2": "duplicate auditor, Space Lens & mobile apps.",
            "chips": [("SwiftUI", 68), ("Kotlin M3", 78), ("Homebrew", 76), ("0 Telemetry", 88)],
            "accent": t["emerald"],
            "accent_soft": t["emerald_soft"],
            "kind": "tare",
            "side": "left",
            "delay": 0.6,
        },
        {
            "file": "repo-maclink",
            "title": "MacLink Hotspot",
            "tag": "MACOS + ANDROID · v1.3.0 · RAM-ONLY",
            "l1": "5-mode wireless & USB internet bridge: 5 GHz",
            "l2": "AWDL (awdl0 ↔ owl0), C proxy & tmpfs safety.",
            "chips": [("C Proxy", 68), ("KernelSU", 72), ("AWDL", 54), ("Homebrew", 76)],
            "accent": t["amber"],
            "accent_soft": t["amber_soft"],
            "kind": "awdl",
            "side": "right",
            "delay": 0.8,
        },
        {
            "file": "repo-phone-link",
            "title": "Phone Link for Mac",
            "tag": "MACOS + ANDROID · v2.0.0 · #1 SEO · ★4",
            "l1": "Zero-cloud continuity: notifications & 22 FPS",
            "l2": "screen cast + touch, call audio & PeerGuard.",
            "chips": [("SwiftUI", 68), ("Kotlin", 60), ("Homebrew", 76), ("TCP 48721–24", 104)],
            "accent": t["cyan"],
            "accent_soft": t["cyan_soft"],
            "kind": "phone",
            "side": "left",
            "delay": 1.0,
        },
        {
            "file": "repo-campus-os",
            "title": "CampusOS",
            "tag": "AI CAMPUS PLATFORM · HYBRID RAG",
            "l1": "Student ERP, 75% attendance, print queue,",
            "l2": "hostel gate-pass & Hybrid BM25 + RRF RAG.",
            "chips": [("React 19", 72), ("FastAPI", 66), ("Ollama", 60), ("Docker", 60)],
            "accent": t["violet"],
            "accent_soft": t["violet_soft"],
            "kind": "rag",
            "side": "right",
            "delay": 2.2,
        },
        {
            "file": "repo-sentinel",
            "title": "Sentinel DevOps Agent",
            "tag": "AUTONOMOUS PR REVIEWER · SANDBOX",
            "l1": "LangGraph reviewer: secret redaction, prompt",
            "l2": "firewall & isolated Docker sandboxes.",
            "chips": [("LangGraph", 78), ("Docker SDK", 84), ("FastAPI", 66), ("OTel", 50)],
            "accent": t["amber"],
            "accent_soft": t["amber_soft"],
            "kind": "shield",
            "side": "left",
            "delay": 3.4,
        },
        {
            "file": "repo-edge-vision",
            "title": "Edge Vision MLOps",
            "tag": "INT8 ONNX · DRIFT TELEMETRY",
            "l1": "Real-time CV: FP32 vs INT8 (-75% memory),",
            "l2": "ADWIN/PSI drift alerts & auto LoRA retrain.",
            "chips": [("ONNX INT8", 78), ("OpenCV", 64), ("PyTorch", 68), ("WebSockets", 86)],
            "accent": t["emerald"],
            "accent_soft": t["emerald_soft"],
            "kind": "wave",
            "side": "right",
            "delay": 4.6,
        },
    ]

    for r in repos:
        is_full = r["side"] == "full"
        cw_card = W if is_full else w
        chips = []
        cx = 24
        for txt, cw in r["chips"]:
            chips.append(pill(cx, 122, cw, txt, t))
            cx += cw + 7
        vis = repo_visual(r["kind"], t)
        if is_full:
            vis = f'<g transform="translate(420 14) scale(1.06)">{vis}</g>'
        body = f"""
{glass_shell(f"{r['file']}_{theme_name}", cw_card, h, t, rx=18, accent=r['accent'], sheen_delay=r['delay'])}
<text x="24" y="34" fill="{r['accent_soft']}" font-family="{MONO}" font-size="9.8" font-weight="600" letter-spacing="0.7">{escape(r['tag'])}</text>
<text x="24" y="61" fill="{t['text']}" font-family="{SANS}" font-size="21" font-weight="750" letter-spacing="-0.4">{escape(r['title'])}</text>
<text x="24" y="86" fill="{t['sub']}" font-family="{SANS}" font-size="12.2">{escape(r['l1'])}</text>
<text x="24" y="104" fill="{t['sub']}" font-family="{SANS}" font-size="12.2">{escape(r['l2'])}</text>
{vis}
{''.join(chips)}
"""
        pad_l = 0.0 if is_full else (GAP / 2.0 if r["side"] == "right" else 0.0)
        pad_r = 0.0 if is_full else (GAP / 2.0 if r["side"] == "left" else 0.0)
        write_svg(f"{r['file']}-{theme_name}.svg", wrap_canvas(cw_card, h, body, r["title"], left=pad_l, right=pad_r))


def render_pr_cards(theme_name, t):
    h = 92
    w = COL2 - GAP / 2.0
    prs = [
        ("pr-litellm-58464", "BerriAI/litellm #58464", "APPROVED", "Honor top-level require_approval in MCP chat handler", t["emerald"], t["emerald_soft"], "left", 0.6),
        ("pr-openllmetry-4957", "traceloop/openllmetry #4957", "OPEN · NEW", "Propagate trace context for MCP requests with params=None", t["cyan"], t["cyan_soft"], "right", 1.8),
        ("pr-openllmetry-4855", "traceloop/openllmetry #4855", "OPEN", "Record token usage & duration in OpenAI Agents hooks", t["violet"], t["violet_soft"], "left", 3.0),
        ("pr-openllmetry-4856", "traceloop/openllmetry #4856", "OPEN", "Handle tool-only null-content chunks in Ollama streams", t["amber"], t["amber_soft"], "right", 4.2),
    ]
    for fn, title, badge, desc, acc, acc_soft, side, delay in prs:
        bw = 86 if len(badge) > 6 else 64
        bx = w - bw - 20
        body = f"""
{glass_shell(f"{fn}_{theme_name}", w, h, t, rx=16, accent=acc, sheen_delay=delay)}
<circle class="pd" cx="26" cy="31" r="4" fill="{acc}"/>
<text x="38" y="35" fill="{t['text']}" font-family="{MONO}" font-size="12.6" font-weight="700">{escape(title)}</text>
<rect x="{bx}" y="19" width="{bw}" height="22" rx="11" fill="{acc}" fill-opacity="0.16" stroke="{acc}" stroke-opacity="0.45"/>
<text x="{bx + bw / 2:.1f}" y="33.5" text-anchor="middle" fill="{acc_soft}" font-family="{MONO}" font-size="9.4" font-weight="700">{badge}</text>
<text x="22" y="65" fill="{t['sub']}" font-family="{SANS}" font-size="12.4">{escape(desc)}</text>
"""
        pad_l = GAP / 2.0 if side == "right" else 0.0
        pad_r = GAP / 2.0 if side == "left" else 0.0
        write_svg(f"{fn}-{theme_name}.svg", wrap_canvas(w, h, body, f"{title}: {desc}", left=pad_l, right=pad_r))


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    with open(PORTRAIT_PATH, encoding="utf-8") as f:
        portrait_lines = [line.rstrip("\n") for line in f]

    for theme_name, t in THEMES.items():
        render_hero(theme_name, t, portrait_lines)
        render_kpi_tiles(theme_name, t)
        render_heatmap(theme_name, t, data)
        render_activity(theme_name, t, data)
        render_section_title("title-systems", theme_name, t, "Flagship Systems", "Click any card to explore ↗")
        render_repo_cards(theme_name, t)
        render_section_title("title-oss", theme_name, t, "Open-Source Pull Requests", "BerriAI · traceloop · awesome-lists")
        render_pr_cards(theme_name, t)

    count = len([f for f in os.listdir(OUT_DIR) if f.endswith(".svg")])
    print(f"Rendered {count} animated Liquid Glass SVGs into cards/")


if __name__ == "__main__":
    main()
