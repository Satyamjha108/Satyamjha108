#!/usr/bin/env python3
"""Fetch real daily contribution counts from GitHub's public contributions HTML
using only the Python standard library (zero auth, zero pip dependencies).

Writes data/contributions.json with raw days plus derived stats (total, active
days, current streak, longest streak, best day, and last-12-month totals).
"""
import datetime
import html as html_mod
import json
import os
import re
import sys
import urllib.request

USERNAME = os.environ.get("GH_PROFILE_USER", "Satyamjha108")
URL = f"https://github.com/users/{USERNAME}/contributions"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT, "data", "contributions.json")


def fetch_html():
    req = urllib.request.Request(
        URL,
        headers={"User-Agent": "Satyamjha108-profile-cards/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_days(page_html):
    # Map tool-tip id -> tooltip text
    tooltips = {}
    for m in re.finditer(
        r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>(.*?)</tool-tip>',
        page_html,
        re.S | re.I,
    ):
        raw_txt = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        tooltips[m.group(1)] = html_mod.unescape(raw_txt)

    days = []
    for m in re.finditer(r"<td\b([^>]*ContributionCalendar-day[^>]*)>", page_html):
        attrs = m.group(1)
        dm = re.search(r'data-date="([^"]+)"', attrs)
        if not dm:
            continue
        date = dm.group(1)
        lm = re.search(r'data-level="(\d+)"', attrs)
        level = int(lm.group(1)) if lm else 0
        im = re.search(r'id="([^"]+)"', attrs)
        text = tooltips.get(im.group(1), "") if im else ""
        if re.search(r"no contributions", text, re.I):
            count = 0
        else:
            cm = re.match(r"(\d+)", text)
            count = int(cm.group(1)) if cm else 0
        days.append({"date": date, "count": count, "level": level})

    days.sort(key=lambda d: d["date"])
    return days


def compute_current_streak(days):
    if not days:
        return 0, None, None
    idx = len(days) - 1
    if days[idx]["count"] == 0 and idx > 0:
        idx -= 1  # today may not be finished yet
    streak = 0
    end_idx = idx
    while idx >= 0 and days[idx]["count"] > 0:
        streak += 1
        idx -= 1
    if streak == 0:
        return 0, None, None
    return streak, days[idx + 1]["date"], days[end_idx]["date"]


def compute_longest_streak(days):
    longest = run = 0
    longest_start = longest_end = None
    run_start = None
    for i, d in enumerate(days):
        if d["count"] > 0:
            if run == 0:
                run_start = i
            run += 1
            if run > longest:
                longest = run
                longest_start = days[run_start]["date"]
                longest_end = days[i]["date"]
        else:
            run = 0
    return longest, longest_start, longest_end


def build_monthly(days):
    totals = {}
    for d in days:
        ym = d["date"][:7]
        totals[ym] = totals.get(ym, 0) + d["count"]
    months = sorted(totals.keys())[-12:]
    out = []
    for ym in months:
        dt = datetime.date.fromisoformat(f"{ym}-01")
        out.append({"month": ym, "label": dt.strftime("%b"), "count": totals[ym]})
    return out


def main():
    page_html = fetch_html()
    days = parse_days(page_html)
    if not days:
        print("No contribution calendar cells found.", file=sys.stderr)
        sys.exit(1)

    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    best = max(days, key=lambda d: d["count"])
    cur_len, cur_start, cur_end = compute_current_streak(days)
    long_len, long_start, long_end = compute_longest_streak(days)

    payload = {
        "username": USERNAME,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
        "total": total,
        "active_days": active_days,
        "current_streak": {
            "length": cur_len,
            "start": cur_start,
            "end": cur_end,
        },
        "longest_streak": {
            "length": long_len,
            "start": long_start,
            "end": long_end,
        },
        "best_day": {"date": best["date"], "count": best["count"]},
        "monthly": build_monthly(days),
        "days": days,
    }

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print(
        f"Saved {len(days)} days -> total={total}, active={active_days}, "
        f"streak={cur_len}d, longest={long_len}d, best={best['count']} ({best['date']})"
    )


if __name__ == "__main__":
    main()
