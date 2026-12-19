"""The incident wave on the overview: one smooth line through every incident, oldest to newest.

    def render_wave(points: list[dict]) -> str

Each point is {slug, title, date, sortDate, level, rating}. An incident's danger level sets the
band its point sits in; inside the band a fixed offset, made from the slug, keeps points of
one level from standing in a row. The offset never leaves the band and means nothing, which
the note under the wave says. Between incidents the line falls towards calm, further the longer
the time between them: two close together share a ridge, and a lower one is reached without a
dip of its own.
Gaps grow with the time between incidents but have a smallest and largest size, so the wave
is in date order and not to scale.

It is a plain row of links over an SVG; assets/incident-wave.js adds dragging, the arrow
buttons and keys, and the box that names a point. assets/overview.js fades the points the
filters leave out.
"""
from __future__ import annotations

import hashlib
import math
from datetime import date
from html import escape

from case_page import SEVERITY, severity_meter
from incident_timeline import date_key

MIN_POINTS = 3          # fewer incidents do not make a wave
HEIGHT = 350            # of the drawing
BASE = 292              # the calm line
BAND = 64               # height of one danger level
JITTER = 21             # how far a point may sit from the middle of its band
GAP_MIN, GAP_MAX = 104, 210
LEAD_IN, LEAD_OUT = 230, 150
CALM_DAYS = 75          # the line falls about 2/3 of the way to calm in this many days
DIP_MIN = 5             # a smaller dip than this is left out


def _chance(slug: str, what: str) -> float:
    """A number from 0 to 1 that is always the same for this incident."""
    return int(hashlib.sha256(f"{what}:{slug}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def _middle(level: int) -> float:
    return BASE - 10 - BAND * (level - .5)


def _days(sort_date: str) -> int:
    y, m, d = date_key(sort_date)[:3]
    return date(y, m or 1, min(d or 1, 28)).toordinal()


def _place(points: list[dict]) -> list[dict]:
    """The points oldest first, with their x and y."""
    placed, x = [], LEAD_IN
    for p in sorted(points, key=lambda p: (date_key(p["sortDate"]), p["slug"])):
        if placed:
            x += min(GAP_MAX, GAP_MIN + .7 * max(0, _days(p["sortDate"]) - _days(placed[-1]["sortDate"])))
        y = _middle(p["level"]) + JITTER * (2 * _chance(p["slug"], "height") - 1)
        placed.append({**p, "x": round(x, 1), "y": round(y, 1)})
    return placed


def _dip(a: dict, b: dict) -> tuple[float, float] | None:
    """The lowest place of the line between two incidents, or None if it goes straight from one
    to the other. The longer the time between them, the closer it comes to the calm line."""
    days = _days(b["sortDate"]) - _days(a["sortDate"])
    lower = max(a["y"], b["y"])
    y = lower + (BASE - lower) * (1 - math.exp(-days / CALM_DAYS))
    if y - lower < DIP_MIN:
        return None
    # Nearer to the lower incident, so both sides are about as steep.
    share = (y - a["y"]) / ((y - a["y"]) + (y - b["y"]))
    return a["x"] + (b["x"] - a["x"]) * min(.65, max(.35, share)), y


def _path(placed: list[dict], width: float) -> str:
    """A smooth curve through every incident and dip. It is level at each high and low and
    keeps falling or rising in between, so it has no corners and never overshoots a point."""
    stops = [(0, BASE), (LEAD_IN - 90, BASE)]
    for a, b in zip([None, *placed], placed):
        dip = _dip(a, b) if a else None
        stops += ([dip] if dip else []) + [(b["x"], b["y"])]
    stops += [(placed[-1]["x"] + 80, BASE), (width, BASE)]

    steps = [((x1 - x0), (y1 - y0) / (x1 - x0)) for (x0, y0), (x1, y1) in zip(stops, stops[1:])]
    slopes = [0.0]
    for (w0, m0), (w1, m1) in zip(steps, steps[1:]):   # monotone cubic (Fritsch and Butland)
        slopes.append(3 * (w0 + w1) / ((2 * w1 + w0) / m0 + (w1 + 2 * w0) / m1) if m0 * m1 > 0 else 0.0)
    slopes.append(0.0)
    d = f"M0 {BASE}"
    for i, (w, _) in enumerate(steps):
        (x0, y0), (x1, y1) = stops[i], stops[i + 1]
        # A level end reaches further, which rounds the crests like the logo's.
        k0, k1 = (w * (.44 if abs(m) < 1e-9 else 1 / 3) for m in slopes[i:i + 2])
        d += (f" C{x0 + k0:.1f} {y0 + k0 * slopes[i]:.1f} {x1 - k1:.1f} {y1 - k1 * slopes[i + 1]:.1f}"
              f" {x1:.1f} {y1:.1f}")
    return d


def render_wave(points: list[dict]) -> str:
    if len(points) < MIN_POINTS:
        return ""
    placed = _place(points)
    width = round(placed[-1]["x"] + LEAD_OUT)
    d = _path(placed, width)

    lines = "".join(f'<line class="iw-grid" x1="0" x2="{width}" y1="{_middle(k) + BAND / 2:.0f}" y2="{_middle(k) + BAND / 2:.0f}"/>'
                    for k in SEVERITY)
    years, seen = "", None
    for i, p in enumerate(placed):
        year = date_key(p["sortDate"])[0]
        if year != seen:
            x = (placed[i - 1]["x"] + p["x"]) / 2 if i else p["x"] - 70
            years += (f'<line class="iw-year-line" x1="{x:.0f}" x2="{x:.0f}" y1="8" y2="{BASE + 18}"/>'
                      f'<text class="iw-year" x="{x + 8:.0f}" y="22">{year}</text>')
            seen = year
    top = _middle(max(SEVERITY))
    svg = (f'<svg width="{width}" height="{HEIGHT}" viewBox="0 0 {width} {HEIGHT}" aria-hidden="true" focusable="false">'
           f'<defs><linearGradient id="iw-grad" x1="0" y1="{top:.0f}" x2="0" y2="{BASE}" gradientUnits="userSpaceOnUse">'
           '<stop offset="0" style="stop-color:var(--signal)"/><stop offset=".45" style="stop-color:var(--signal)"/>'
           '<stop offset=".8" style="stop-color:var(--text);stop-opacity:.7"/>'
           '<stop offset="1" style="stop-color:var(--text);stop-opacity:.4"/></linearGradient></defs>'
           f'{lines}{years}<path class="wave-line" d="{d}" style="stroke:url(#iw-grad)"/>'
           f'<path class="wave-pulse" d="{d}" pathLength="1000"/></svg>')
    links = "".join(
        f'<li style="left:{p["x"]}px;top:{p["y"]}px;--sev:var(--sev-{p["level"]})">'
        f'<a class="iw-point" href="cases/{escape(p["slug"])}/" draggable="false" data-slug="{escape(p["slug"])}"'
        f' data-date="{escape(p["date"])}"><span class="visually-hidden">{escape(p["title"])}. '
        f'{escape(p["date"])}. Danger Level: {escape(SEVERITY[p["level"]][0])}</span></a>'
        f'<template>{p["rating"]}</template></li>'
        for p in placed)
    levels = "".join(f'<li style="top:{_middle(k):.0f}px">{escape(name)}</li>' for k, (name, _) in SEVERITY.items())
    return (
        '<div class="iw" role="group" aria-label="Incidents over time, higher is more dangerous">'
        f'<ul class="iw-levels" aria-hidden="true">{levels}</ul>'
        '<button type="button" class="iw-move" data-move="-1" aria-label="Earlier incidents" hidden>‹</button>'
        '<button type="button" class="iw-move" data-move="1" aria-label="Later incidents" hidden>›</button>'
        f'<div class="iw-scroll"><div class="iw-track" style="width:{width}px;height:{HEIGHT}px">{svg}<ol>{links}</ol></div></div>'
        '<p class="iw-note wrap">Higher means more dangerous. Small height differences within a level have no meaning. '
        'The line falls further the longer the time between two incidents. They are in date order, with gaps not to scale. We chose which incidents to document, so the wave does not show a trend.</p></div>')
