"""The incident wave on the overview: one smooth line through every incident, oldest to newest.

    def render_wave(points: list[dict]) -> str

Each point is {slug, title, date, sortDate, level, rating}. An incident's danger level sets the
band its point sits in; inside the band a fixed offset, made from the slug, keeps points of
one level from standing in a row. The offset never leaves the band and means nothing, which
the note under the wave says. Every incident is its own crest: between two, the line falls
towards calm, further the longer the time between them.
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
LEAD_IN, LEAD_OUT = 230, 115
FADE = 260              # the line fades out after the newest incident: what follows is not known
ROOM = 2400             # drawn after the newest incident; the page shows half its width of it
DIP_MIN = .2            # how far the line falls towards calm between incidents of the same day
CALM_DAYS = 90          # and how fast it falls further: a larger number keeps it high for longer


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


def _dip(a: dict, b: dict) -> tuple[float, float]:
    """The lowest place of the line between two incidents: always a clear dip, and closer to
    the calm line the longer the time between them."""
    days = _days(b["sortDate"]) - _days(a["sortDate"])
    lower = max(a["y"], b["y"])
    y = lower + (BASE - lower) * (1 - (1 - DIP_MIN) * math.exp(-days / CALM_DAYS))
    # A little nearer to the lower incident, so both sides are about as steep.
    share = (y - a["y"]) / ((y - a["y"]) + (y - b["y"]))
    return a["x"] + (b["x"] - a["x"]) * min(.6, max(.4, share)), y


def _path(placed: list[dict], width: float) -> str:
    """A curve that is level at every crest and dip, so it has no corners and never rises
    above a point."""
    stops = [(LEAD_IN - 100, BASE)]
    for a, b in zip([None, *placed], placed):
        stops += ([_dip(a, b)] if a else []) + [(b["x"], b["y"])]
    stops.append((placed[-1]["x"] + 105, BASE))
    d = f"M0 {BASE} L{stops[0][0]:.1f} {BASE}"
    for (x0, y0), (x1, y1) in zip(stops, stops[1:]):
        k = (x1 - x0) * .39   # close to a sine wave; more is flatter on top and steeper between
        d += f" C{x0 + k:.1f} {y0:.1f} {x1 - k:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
    return d + f" L{width:.0f} {BASE}"


def render_wave(points: list[dict]) -> str:
    if len(points) < MIN_POINTS:
        return ""
    placed = _place(points)
    last = placed[-1]["x"]
    end = round(last + LEAD_OUT)
    width = round(last + ROOM)
    d = _path(placed, end)

    lines = "".join(f'<line class="iw-grid" x1="0" x2="{width}" y1="{_middle(k) + BAND / 2:.0f}" y2="{_middle(k) + BAND / 2:.0f}"/>'
                    for k in SEVERITY)
    years, seen = "", None
    for i, p in enumerate(placed):
        year = date_key(p["sortDate"])[0]
        if year != seen:
            x = (placed[i - 1]["x"] + p["x"]) / 2 if i else p["x"] - 85
            years += (f'<line class="iw-year-line" x1="{x:.0f}" x2="{x:.0f}" y1="8" y2="{BASE + 18}"/>'
                      f'<text class="iw-year" x="{x + 8:.0f}" y="22">{year}</text>')
            seen = year
    top = _middle(max(SEVERITY))
    svg = (f'<svg width="{width}" height="{HEIGHT}" viewBox="0 0 {width} {HEIGHT}" aria-hidden="true" focusable="false">'
           f'<defs><linearGradient id="iw-grad" x1="0" y1="{top:.0f}" x2="0" y2="{BASE}" gradientUnits="userSpaceOnUse">'
           '<stop offset="0" style="stop-color:var(--signal)"/><stop offset=".45" style="stop-color:var(--signal)"/>'
           '<stop offset=".8" style="stop-color:var(--text);stop-opacity:.7"/>'
           '<stop offset="1" style="stop-color:var(--text);stop-opacity:.4"/></linearGradient>'
           f'<linearGradient id="iw-fade" x1="{end}" y1="0" x2="{end + FADE}" y2="0" gradientUnits="userSpaceOnUse">'
           '<stop offset="0" style="stop-color:var(--text);stop-opacity:.4"/>'
           '<stop offset="1" style="stop-color:var(--text);stop-opacity:0"/></linearGradient></defs>'
           f'{lines}{years}<path class="wave-line" d="{d}" style="stroke:url(#iw-grad);stroke-linecap:butt"/>'
           f'<path class="wave-line" d="M{end} {BASE} L{end + FADE} {BASE + .01}" style="stroke:url(#iw-fade);stroke-linecap:butt"/>'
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
        f'<div class="iw-scroll"><div class="iw-track" style="width:calc({last}px + 50%);height:{HEIGHT}px">{svg}<ol>{links}</ol></div></div>'
        '<p class="iw-note wrap">Higher means more dangerous. Small height differences within a level have no meaning. '
        'The line falls further the longer the time between two incidents. They are in date order, with gaps not to scale. We chose which incidents to document, so the wave does not show a trend.</p></div>')
