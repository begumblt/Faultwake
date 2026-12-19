"""The tags a record may use (content/taxonomy.json) and the checks on the fields built around them.

The file lists the tag groups in the order the site shows them. `min` and `max` say how many
tags of a group a record has (`max` null: no limit). Danger Level is not in it: it comes from
the record's `severity`, with its rubric in case_page.py.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path

TAXONOMY_FILE = Path(__file__).resolve().parent.parent / "content" / "taxonomy.json"
ICONS_FILE = Path(__file__).resolve().parent.parent / "assets" / "tag-icons.svg"
CONTEXT_PARTS = ("oversight", "exposure")
# Who was involved (a record's `actors`), in the order shown: role -> its name on the page.
ACTOR_ROLES = {"maker": "Made the AI", "operator": "Ran it", "affected": "Affected", "discloser": "Made it public"}
CHECKED_BY = ("person", "ai", "none")
KEY_SOURCES_MIN, KEY_SOURCES_MAX = 3, 6
# Groups whose tags are shown on the overview's cards and on the case pages; all are filters.
CARD_GROUPS = ("setting", "origin", "failureMode", "riskDomain", "impactArea")
PAGE_GROUPS = ("setting", "origin", "failureMode", "riskDomain", "safetyTopic")   # above the title
IMPACT_GROUPS = ("impactArea",)   # on the case page, next to who could have been affected


def load_taxonomy(path: Path = TAXONOMY_FILE) -> list[dict]:
    """Return the tag groups; raise ValueError if the file itself is wrong."""
    try:
        icons = ICONS_FILE.read_text(encoding="utf-8")
        groups = json.loads(path.read_text(encoding="utf-8"))["groups"]
        ids: set[str] = set()
        for g in groups:
            if g["id"] in ids:
                raise ValueError(f"duplicate group {g['id']!r}")
            ids.add(g["id"])
            names = [t["name"] for t in g["tags"]]
            if not names or len(set(names)) != len(names):
                raise ValueError(f"group {g['id']!r}: no tags, or a tag listed twice")
            if not all(v.strip() for t in g["tags"] for v in (t["name"], t["description"])):
                raise ValueError(f"group {g['id']!r}: a tag has no name or description")
            for t in g["tags"]:
                if f'<symbol id="{t["icon"]}"' not in icons:
                    raise ValueError(f"tag {t['name']!r}: no icon {t['icon']!r} in assets/{ICONS_FILE.name}")
            if not isinstance(g["name"], str) or not isinstance(g["min"], int) \
                    or not (g["max"] is None or isinstance(g["max"], int)):
                raise ValueError(f"group {g['id']!r}: name, min or max is wrong")
    except (OSError, json.JSONDecodeError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f"{type(exc).__name__}: {exc}") from exc
    return groups


def shown_tags(record: dict, groups: list[dict], shown: tuple[str, ...]) -> list[str]:
    """The record's tags from the groups in `shown`, in the order of the filters and of the options in each,
    whatever order the record lists them in."""
    tags = record.get("tags")
    if not isinstance(tags, dict):  # reported by check_tags
        return []
    return [t["name"] for g in groups if g["id"] in shown
            for t in g["tags"] if t["name"] in (tags.get(g["id"]) or [])]


def _is_day(value: object) -> bool:
    try:
        return isinstance(value, str) and datetime.date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def check_tags(p, tags: object, groups: list[dict]) -> None:
    """A tag that is not on the list is an error; a missing one is unfinished work."""
    if tags is None:
        p.unfinished("tags: missing")
        return
    if not isinstance(tags, dict):
        p.errors.append("tags: must be an object with a list of tags per group")
        return
    unknown = set(tags) - {g["id"] for g in groups}
    if unknown:
        p.errors.append(f"tags: unknown group(s) {sorted(unknown)}")
    for g in groups:
        where, used = f"tags.{g['id']}", tags.get(g["id"])
        if used is None:  # written out even when empty, so "none" is a decision
            p.unfinished(f"{where}: missing" + ("" if g["min"] else " (use [] if none applies)"))
            continue
        if not isinstance(used, list) or not all(isinstance(t, str) for t in used):
            p.errors.append(f"{where}: must be a list of tags")
            continue
        allowed = {t["name"] for t in g["tags"]}
        for t in used:
            if t not in allowed:
                p.errors.append(f"{where}: {t!r} is not in content/taxonomy.json")
        if len(set(used)) != len(used):
            p.errors.append(f"{where}: a tag is listed twice")
        if len(used) < g["min"]:
            p.unfinished(f"{where}: needs at least {g['min']} tag")
        if g["max"] is not None and len(used) > g["max"]:
            p.errors.append(f"{where}: at most {g['max']} tag")


def check_context(p, context: object, check_paragraph) -> None:
    """`check_paragraph(where, paragraph)` is build.py's check for one cited paragraph."""
    if context is None:
        p.unfinished("context: missing (oversight and exposure)")
        return
    if not isinstance(context, dict):
        p.errors.append("context: must be an object with oversight and exposure")
        return
    unknown = set(context) - set(CONTEXT_PARTS)
    if unknown:
        p.errors.append(f"context: unknown part(s) {sorted(unknown)}")
    for part in CONTEXT_PARTS:
        items = context.get(part)
        if items is None or items == []:
            p.unfinished(f"context.{part}: missing")
        elif not isinstance(items, list):
            p.errors.append(f"context.{part}: must be a list of paragraphs")
        else:
            for i, para in enumerate(items):
                check_paragraph(f"context.{part}[{i}]", para)


def check_actors(p, actors: object, source_ids: set[str], check_text) -> None:
    """`check_text(where, value)` is build.py's check for one line of text."""
    if actors is None:
        # A warning for reviewed records too, until every record has the field.
        p.warnings.append("actors: missing (who was involved)")
        return
    if not isinstance(actors, list):
        p.errors.append("actors: must be a list")
        return
    roles = set()
    for i, a in enumerate(actors):
        where = f"actors[{i}]"
        if not isinstance(a, dict):
            p.errors.append(f"{where}: must be an object")
            continue
        extra = set(a) - {"role", "name", "aka", "note", "sourceIds"}
        if extra:
            p.errors.append(f"{where}: unknown field(s) {sorted(extra)}")
        if a.get("role") in ACTOR_ROLES:
            roles.add(a["role"])
        else:
            p.errors.append(f"{where}.role: must be one of {list(ACTOR_ROLES)}")
        check_text(f"{where}.name", a.get("name"))
        if a.get("note") is not None:
            check_text(f"{where}.note", a["note"])
        aka = a.get("aka", [])
        if not isinstance(aka, list) or not all(isinstance(n, str) and n.strip() for n in aka):
            p.errors.append(f"{where}.aka: must be a list of names")
        ids = a.get("sourceIds")
        if not isinstance(ids, list) or not all(isinstance(s, str) for s in ids):
            p.errors.append(f"{where}.sourceIds: must be a list of strings")
        elif not ids:
            p.unfinished(f"{where}.sourceIds: needs a source")
        else:
            p.errors += [f"{where}.sourceIds: unknown source id {s!r}" for s in ids if s not in source_ids]
    for role in ACTOR_ROLES:
        if role not in roles:
            p.unfinished(f"actors: nobody with role {role!r} (if the sources do not say, name it \"Not known\")")


def check_key_sources(p, sources: list) -> None:
    sources = [s for s in sources if isinstance(s, dict)]
    keys = unmarked = 0
    for s in sources:
        where = f"source {s.get('id')!r}"
        key, by, on = s.get("key", False), s.get("checkedBy"), s.get("checkedOn")
        if not isinstance(key, bool):
            p.errors.append(f"{where}: key must be true or false")
        if by is None:
            unmarked += 1
        elif by not in CHECKED_BY:
            p.errors.append(f"{where}: checkedBy must be one of {CHECKED_BY}")
        if on is not None and not _is_day(on):
            p.errors.append(f"{where}: checkedOn must be null or YYYY-MM-DD")
        elif by in ("person", "ai") and on is None:
            p.unfinished(f"{where}: checkedOn is missing")
        elif by in (None, "none") and on is not None:
            p.errors.append(f"{where}: has checkedOn, but checkedBy does not say who checked it")
        if key is True:
            keys += 1
            if by != "person":
                p.unfinished(f"{where}: key source not checked by a person")
    least = min(KEY_SOURCES_MIN, len(sources))  # a record with fewer sources marks them all
    if not least <= keys <= KEY_SOURCES_MAX:
        p.unfinished(f"sources: {keys} key source(s), needs {least} to {KEY_SOURCES_MAX} with \"key\": true")
    if unmarked:
        p.warnings.append(f"sources: {unmarked} of {len(sources)} do not say who checked them (checkedBy)")
