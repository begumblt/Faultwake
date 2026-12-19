"""Render the overview (index.html).

    def render_overview(records: list[dict], site: dict, page, published_status) -> str

`records` are the published records, newest first; `page` is build.page, which adds the
shared header and footer. Parts, top to bottom:

- hero: the site's title and intro (content/site.json) above a full-width signal wave;
- figures: counts taken from the records;
- incidents: the incident wave (incident_wave.py), then search, order and one filter per tag group (content/taxonomy.json) plus
  Danger Level (the record's `severity`), then the incidents on a vertical timeline,
  grouped by year, each a short card outlined in its danger colour that links to the case page;
- how we check: the four verification labels, the event/disclosure rule and the
  four-level severity rubric;
- a dark band pointing readers to places to start in AI safety.

Everything is plain HTML; assets/overview.js adds filtering and the sort order,
and keeps the whole selection in the URL (`?danger=3&failure-mode=sandbagging`).
"""
from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from case_page import LABELS, SEVERITY, next_band, review_notice, severity_bars, severity_meter, tag_pill, text, wave_svg  # noqa: E402
from incident_timeline import date_key  # noqa: E402
from incident_wave import render_wave  # noqa: E402
from taxonomy import load_taxonomy  # noqa: E402

# The five views of an entry: (label, short label for phones, anchor on the case page).
VIEWS = (
    ("General overview", "General", "general"),
    ("Technical overview", "Technical", "technical"),
    ("Technical gaps in safety", "Safety gaps", "gaps"),
    ("Current technical research", "Research", "research"),
    ("Advocacy & governance", "Governance", "governance"),
)
DEFAULT_TITLE = "Real AI incidents, documented for people who want to fix them"
DEFAULT_INTRO = ("Each record follows one incident from the event to its disclosure. Every claim "
                 "is sourced and marked by how well it is established.")


def short_date(r: dict) -> tuple[str, str]:
    """The filed-under date without its note in brackets, and that note. A date that is a
    disclosure or a publication keeps that word, so it does not read as the day it happened."""
    full = r["displayDate"]
    m = re.fullmatch(r"(.+?)\s*\((.+)\)", full)
    date, note = m.groups() if m else (full, "")
    if re.search(r"\bdisclosures?\b", note):
        date = f"Disclosed {date}"
    elif re.search(r"\b(publication|posted|advisory)\b", note):
        date = f"Published {date}"
    return date, note


def card_date(r: dict) -> str:
    """The date above a card; the full wording is the tooltip."""
    full = r["displayDate"]
    date, note = short_date(r)
    shown = f'<time datetime="{escape(r["sortDate"])}">{text(date)}</time>'
    if note:
        shown = f'<button type="button" class="date-note" data-tip="{escape(full)}" data-tip-group="Date">{shown}</button>'
    return f'<p class="inc-when">{shown}</p>'


def url_name(name: str) -> str:
    """A group id or tag name as it appears in the URL: 'failureMode' -> 'failure-mode'."""
    spaced = re.sub(r"(?<=[a-z])(?=[A-Z])", "-", name)
    return re.sub(r"[^a-z0-9]+", "-", spaced.lower()).strip("-")


def filter_groups() -> list[dict]:
    """The overview's filters in order: {key, name, options: [(value, name, description)]}."""
    danger = {"key": "danger", "name": "Danger Level",
              "options": [(str(k), name, meaning) for k, (name, meaning) in sorted(SEVERITY.items(), reverse=True)]}
    return [danger] + [
        {"key": url_name(g["id"]), "name": g["name"],
         "options": [(url_name(t["name"]), t["name"], t["description"]) for t in g["tags"]]}
        for g in load_taxonomy()]


def filter_values(r: dict) -> set[str]:
    """What a record matches, as 'key:value'."""
    found = {f'danger:{r["severity"]["level"]}'} if r.get("severity") else set()
    for group, tags in (r.get("tags") or {}).items():
        found |= {f"{url_name(group)}:{url_name(t)}" for t in tags or []}
    return found


def render_filters(records: list[dict]) -> str:
    """One button per filter, opening a list of options with their descriptions. Options no
    record has are left out, and so is a filter without options."""
    matches = [filter_values(r) for r in records]
    out = ""
    for g in filter_groups():
        options = ""
        for value, name, description in g["options"]:
            n = sum(f'{g["key"]}:{value}' in m for m in matches)
            if n:
                # Danger levels show the same bars as the cards.
                bars = f'<span class="sev-{value}">{severity_bars(int(value))}</span>' if g["key"] == "danger" else ""
                options += (
                    f'<label class="fopt"><input type="checkbox" value="{escape(value)}" data-name="{escape(name)}" autocomplete="off">'
                    f'<span class="fopt-text"><span class="fopt-name">{bars}{escape(name)}</span>'
                    f'<span class="fopt-desc">{escape(description)}</span></span>'
                    f'<span class="fopt-n"><span class="visually-hidden">cases: </span><span class="n">{n}</span></span></label>')
        if options:
            out += (
                f'<div class="fgroup" data-key="{g["key"]}"><button type="button" class="fbtn" aria-expanded="false"'
                f' aria-controls="filter-{g["key"]}">{escape(g["name"])}<span class="fbtn-n" hidden></span></button>'
                f'<div class="fpanel" id="filter-{g["key"]}" role="group" aria-label="{escape(g["name"])}" hidden>{options}</div></div>')
    return out


def render_card(r: dict, published_status: str) -> str:
    case = f'cases/{escape(r["slug"])}/'
    draft = "" if r["status"] == published_status else '<span class="draft-note">Soon to be human reviewed</span>'
    tags = "".join(tag_pill(f) for f in r["cardTags"])
    views = "".join(f'<a href="{case}#{anchor}"><span class="long">{escape(label)}</span>'
                    f'<span class="short">{escape(short)}</span></a>'
                    for label, short, anchor in VIEWS if r.get(anchor))
    n = len(r["sources"])
    # The title's link covers the whole card (overview.css); the tags and views stay above it.
    return (
        f'<li class="inc" data-slug="{escape(r["slug"])}" data-sort="{escape(r["sortDate"])}"'
        + (f' style="--sev: var(--sev-{r["severity"]["level"]})"' if r.get("severity") else "")
        + f' data-match="{escape(" ".join(sorted(filter_values(r))))}">'
        f'{card_date(r)}'
        '<article class="inc-card">'
        f'<div class="inc-marks">{severity_meter(r)}{draft}</div>'
        f'<h3><a href="{case}">{text(r["title"])}</a></h3>'
        f'<p class="inc-summary">{text(r["summary"])}</p>'
        f'<div class="inc-foot"><div class="inc-tags">{tags}</div>'
        f'<span class="inc-sources">{n} {"source" if n == 1 else "sources"}</span></div>'
        + (f'<nav class="inc-views" aria-label="Views of this incident"><span>Read it as</span>{views}</nav>' if views else "") +
        '</article></li>')


def severity_rubric(records: list[dict], published_status: str) -> str:
    """The written scale behind each incident's severity rating, with how many cases sit
    at each level."""
    counts = {k: 0 for k in SEVERITY}
    for r in records:
        if r.get("severity"):
            counts[r["severity"]["level"]] += 1
    rows = "".join(
        f'<li><div class="rubric-head">{severity_meter({"severity": {"level": k}}, with_state=False)}'
        f'<span class="rubric-count">{counts[k]} {"case" if counts[k] == 1 else "cases"}</span></div>'
        f'<p>{escape(meaning)}</p></li>'
        for k, (name, meaning) in SEVERITY.items())
    drafted = any(r["status"] != published_status for r in records if r.get("severity"))
    return ('<div class="rubric" id="severity"><h3>How worrying is it?</h3>'
            '<p class="rubric-intro">Each incident is rated from 1 to 4 for what it tells us about '
            'catastrophic and existential risk from advanced AI. The rating is not a measure of the '
            'harm done to the people involved, which can be serious at any level. Each case states the '
            'reason for its rating.'
            + (' The ratings shown now are drafts by the team, and are checked when each case is reviewed.'
               if drafted else "")
            + f'</p><ol class="rubric-list">{rows}</ol></div>')


def render_overview(records: list[dict], site: dict, page, published_status: str = "reviewed") -> str:
    title = site.get("siteTitle", "Faultwake")
    hero_title = site.get("heroTitle", DEFAULT_TITLE)
    hero_intro = site.get("heroIntro", DEFAULT_INTRO)
    n = len(records)
    drafts = sum(r["status"] != published_status for r in records)

    hero = (
        '<section class="hero"><div class="wrap hero-grid"><div class="hero-copy">'
        f'<p class="hero-kicker"><a href="about/index.html">About the project</a></p><h1>{escape(hero_title)}</h1>'
        f'<p class="intro">{escape(hero_intro)}</p>'
        '<p class="hero-actions"><a class="btn btn-primary" href="#incidents">Browse the incidents</a>'
        '<a class="btn btn-secondary" href="#method">How we check</a></p>'
        f'</div></div><div class="hero-wave is-tall">{wave_svg(tall=True)}</div></section>')

    if not records:
        body = hero + ('<main id="main" class="wrap band-tight"><p class="muted">No cases are published yet. They are soon to be human reviewed: our team checks each case&#x27;s claims and links before it appears here.'
                       '</p></main>')
        return page(title, body, "", ["overview.css"], [])

    sources = sum(len(r["sources"]) for r in records)
    dated = sum(len(r.get("timeline") or []) for r in records)
    years = sorted({date_key(r["sortDate"])[0] for r in records})
    span = f"{years[0]}–{years[-1]}" if len(years) > 1 else str(years[0])
    figures = (("incident" if n == 1 else "incidents", n, "documented, newest first"),
               ("sources", sources, "linked from the claims they support"),
               ("dated entries", dated, "events, disclosures and responses"),
               ("years", span, "covered so far"))
    stats = ('<section class="figures" aria-label="The database in numbers"><div class="wrap"><dl class="stats">'
             + "".join(f'<div><dt class="stat">{escape(str(v))}</dt><dd><b>{escape(k)}</b> {escape(note)}</dd></div>'
                       for k, v, note in figures)
             + "</dl>"
             + (f'<p class="draft-line">{"All" if drafts == n else f"{drafts} of"} {n} cases are soon to be human reviewed.</p>' if drafts else "")
             + "</div></section>")

    groups: list[tuple[int, list[dict]]] = []
    for r in records:
        year = date_key(r["sortDate"])[0]
        if not groups or groups[-1][0] != year:
            groups.append((year, []))
        groups[-1][1].append(r)
    years_html = "".join(
        f'<section class="year" data-year="{year}" aria-labelledby="y{year}">'
        f'<h3 class="year-h" id="y{year}">{year}</h3>'
        f'<ol class="incs">{"".join(render_card(r, published_status) for r in items)}</ol></section>'
        for year, items in groups)

    wave = render_wave([
        {"slug": r["slug"], "title": r["title"], "date": short_date(r)[0], "sortDate": r["sortDate"],
         "level": r["severity"]["level"], "rating": severity_meter(r)}
        for r in records if r.get("severity")])

    incidents = (
        '<section class="band" id="incidents" aria-labelledby="inc-h"><div class="wrap">'
        '<div class="sec-head"><h2 id="inc-h">Incidents</h2>'
        '<p class="intro">On a timeline, newest first.</p></div></div>'
        f'{wave}<div class="wrap">'
        '<div class="filters" role="search">'
        '<label class="search"><span>Search</span><input type="search" id="q" placeholder="Title, summary or tag" autocomplete="off"></label>'
        '<label class="sort"><span>Order</span><select id="sort" autocomplete="off"><option value="new">Newest first</option>'
        '<option value="old">Oldest first</option></select></label>'
        '<button type="button" class="filters-toggle" id="filters-toggle" aria-expanded="false"'
        ' aria-controls="filter-groups">Filters<span class="fbtn-n" hidden></span></button>'
        f'<div class="fgroups" id="filter-groups" role="group" aria-label="Filters">{render_filters(records)}</div>'
        f'<div class="result"><p class="shown" aria-live="polite"><span id="shown-count">{n}</span> of {n} shown</p>'
        '<div class="chosen" id="chosen"></div></div></div>'
        f'<div class="spine">{years_html}</div>'
        '<p class="empty" id="no-match" hidden>No incident matches these filters.</p>'
        '</div></section>')

    label_cards = "".join(
        f'<div class="method-card"><span class="vlabel vlabel-{k}">{escape(name)}</span>'
        f'<p>{escape(meaning)}</p></div>' for k, (name, meaning) in LABELS.items())
    method = (
        '<section class="band method" id="method" aria-labelledby="method-h"><div class="wrap">'
        '<div class="sec-head"><h2 id="method-h">How we check</h2>'
        '<p class="intro">Credibility comes first. Every claim links to its source, and a claim '
        'is marked when the evidence supports a grade.</p></div>'
        f'<div class="method-grid">{label_cards}</div>'
        '<div class="method-notes">'
        '<p><b>Event and disclosure stay apart.</b> An incident often becomes public days or months '
        'after it happened, and often through someone other than the developer. Each record names '
        'both dates, and says so when the event itself is not dated.</p>'
        '<p><b>Five views of every incident.</b> General overview, Technical overview, Technical gaps '
        'in safety, Current technical research, and Advocacy &amp; governance.</p>'
        '<p><b>Reviewed before publishing.</b> A record is drafted from verified notes and published '
        'only after a person has checked its claims and links. What could not be verified is listed '
        'in its verification notes.</p></div>'
        f'{severity_rubric(records, published_status)}</div></section>')

    band = next_band()
    notice = (review_notice((f"All {n} cases here were" if drafts == n else
                             f"{drafts} of the {n} cases here {'were' if drafts != 1 else 'was'}")
                            + " written from checked sources. Our team will go over each one's "
                            "claims and links soon.")
              .replace("#method-link", "#method") if drafts else "")
    body = f'<main id="main">{notice}{hero}{stats}{incidents}{method}{band}</main>'
    return page(title, body, "", ["overview.css"], ["overview.js", "tips.js", "incident-wave.js"])
