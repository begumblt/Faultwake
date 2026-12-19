# Record schema and rendering contract

Follows the "Shared implementation agreement" on the project page.

One JSON file per incident: `content/incidents/<slug>.json`. The file name must equal `slug`.

```
slug, title, displayDate, sortDate, dateBasis, eventDate, disclosureDate, tags, actors, context, severity, summary,
lead[], relevance[], general[], uncertainty[], technical[], gaps[], research[], pathways[],
governance[], verification[], timeline[], sources[], reviewedOn, evidenceUpdatedOn, status
```

## Fields

| Field | Type | Notes |
|---|---|---|
| `slug` | string | `a-z0-9` and hyphens. URL becomes `cases/<slug>/`. Unique. |
| `title` | string | Plain text. |
| `displayDate` | string | Shown exactly as written. Label a disclosure date when that is the anchor, e.g. `"26 April 2025 (moderators' disclosure)"`. |
| `sortDate` | string | Internal sort key: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. Never displayed. |
| `dateBasis` | string | One line on why the incident is filed under this date and how it was established, e.g. `"Date r/ChangeMyView moderators disclosed the experiment; the AI-generated comments were posted earlier."` Note anything undated or uncertain here. Other key dates belong in `timeline`, not here. |
| `eventDate` | string | Optional; a warning when missing. When the incident itself happened, in the record's own words, e.g. `"2 October 2023, at night (San Francisco time)"`. If the record does not date it, say so: `"Not dated: the record does not say when the tests were run"`. Shown next to `disclosureDate` on the case page. |
| `disclosureDate` | string | Optional; a warning when missing. When and by whom it became public, e.g. `"16 July 2026 (Hugging Face, naming no company); 21 July 2026 (OpenAI)"`. Never merge it with `eventDate`. |
| `tags` | object | The record's tags, one list per group of `content/taxonomy.json`. See **Tags** below. |
| `actors` | object[] | Who was involved. See **Actors** below. |
| `context` | object | `{ "oversight": paragraph[], "exposure": paragraph[] }`, both required for review. Oversight: who was watching, and could they step in? Exposure: who could have been affected? One or two short cited sentences each. If the sources do not say, say that. Shown on the case page above the first section, as "Who was watching?" and "Who could have been affected?". |
| `severity` | object | Optional; a warning when missing. `{ "level": 1-4, "basis": "one or two sentences" }`: how worrying the incident is for catastrophic and existential risk from advanced AI, on the four-level rubric below. It does not rate the harm done to the people involved. Shown on the overview card, on the case page (with `basis`) and as the colour of the card's outline and timeline dot. While the record is a draft the rating is shown as a "draft rating"; the reviewer checks it with the rest of the record. |
| `summary` | string | One sentence for the timeline card. Shown at the top of the case page only when there is no `lead`. |
| `lead` | paragraph[] | Optional; a warning when missing. The opening under the title of the case page, usually one paragraph of 3–5 cited sentences: what the system did and to whom; the setting (real use or a controlled evaluation); what it was asked to do and how that differs from what it did; who reported it and when. Say "reportedly" or name the reporter when a claim is not independently established. |
| `relevance` | paragraph[] | Optional; a warning when missing. Shown as **Why it matters for AI safety**: what the case is evidence of for loss of control, misalignment or oversight, and its limits as evidence (e.g. a narrow system used as an analogy, misuse and not misalignment, minor harm). |
| `general` | paragraph[] | Shown as **General overview**. The events in order, one step per paragraph, each credited to whoever reported it: the setup, what the system did, how it was noticed, who was affected and how, what people did next. Keep reported claims apart from established facts and say what a source does not establish. End with a plain-language action that points to Advocacy & governance. |
| `uncertainty` | paragraph[] | What is still uncertain. Shown at the end of General overview, as "What remains uncertain". |
| `technical` | paragraph[] | System behaviour, failed assumption, consequences, limits. Expand jargon on first use. |
| `gaps` | paragraph[] | Optional; a warning when missing. Shown as **Technical gaps in safety**. |
| `research` | research item[] | Each item covers method, finding and one limit. |
| `pathways` | paragraph[] | Optional; a warning when missing. Where a newcomer can start on this problem (courses, programmes, reading, organisations). Shown under Current technical research. |
| `governance` | paragraph[] | Actor, decision, action, evidence to request. Mark a MAISSI proposal in its text. |
| `verification` | paragraph[] | Optional; a warning when missing. Shown as **Verification notes**: how the record was checked, which sources could not be opened, which claims rest on one party, which widely repeated claims are overstated. |
| `timeline` | timeline entry[] | Optional. The incident's key dates, drawn as a vertical line on the case page. Include an entry on `sortDate`; it is highlighted. Missing or empty gives a warning. |
| `sources` | source[] | With the key sources marked, and who checked each one. See **Key sources** below. |
| `reviewedOn` | `null` or `YYYY-MM-DD` | Required once `status` is `reviewed`. |
| `evidenceUpdatedOn` | `null` or `YYYY-MM-DD` | Optional. When the research evidence was last checked; shown as "Evidence updated" under Current technical research. Without it, `reviewedOn` is shown. |
| `status` | `"draft"` or `"reviewed"` | Only `reviewed` records are published. A reviewer sets it after checking claims and links. |

### Shapes

```json
// paragraph; label and heading are optional
{ "text": "Plain text, no HTML.", "sourceIds": ["hf"], "label": "established", "heading": "Who was affected" }

// research item
{ "text": "Method … Finding … Limit …", "sourceIds": ["metr"], "relation": "direct" }

// timeline entry: date is YYYY, YYYY-MM, YYYY-MM-DD or YYYY-MM-DDTHH:MM (UTC)
// kind is optional: event, disclosure, response, research or context
{ "date": "2026-02-11T00:33", "displayDate": "11 February 2026, 00:33 UTC", "kind": "event", "text": "Maintainer closes the pull request.", "sourceIds": ["pr"] }

// source
{ "id": "hf", "title": "Hugging Face · affected organisation's disclosure", "url": "https://…",
  "key": true, "checkedBy": "person", "checkedOn": "2026-12-19" }

// tags: every group is written out; [] means that none applies
{ "setting": ["Real Use"], "origin": ["AI Behaviour"], "failureMode": ["Unauthorised action"],
  "riskDomain": [], "impactArea": ["Software and IT"], "safetyTopic": ["Agent safety", "Access control"] }
```

### Tags

`content/taxonomy.json` is the list of tags that exist, with the description readers see and an `icon`: the name of a symbol in `assets/tag-icons.svg` (from the open-source set Lucide; its licence is in the file). A new tag needs an icon there, or the build stops. Each record says which of them it has, spelled exactly as on the list. Danger Level is not a tag: it comes from `severity`.

| Group | Per record |
|---|---|
| `setting` | exactly one |
| `origin` | exactly one: what mainly drove the case. `Unclear` when the sources do not settle it. |
| `failureMode` | any number, including none (a case of human misuse may have no AI failure) |
| `riskDomain` | any number, including none |
| `impactArea` | one or more |
| `safetyTopic` | one or more |

- Tag only what is central to the case, not everything it touches.
- The order of tags in a record does not matter: cards and case pages show them in the order of `content/taxonomy.json`, the same as the filters.
- A tag that is not on the list stops the build, in drafts too. If no tag fits, ask for a new one; only the site session changes `content/taxonomy.json`. Renaming a tag means changing the records that use it.

### Key sources

- `"key": true` marks the 3 to 6 sources that the record's main claims rest on. The content session proposes them and the reviewer confirms or changes them. A record with fewer than 3 sources marks all of them.
- `checkedBy` says who opened the source and compared it with the record: `person`, `ai` or `none`. Only set `person` when a person really did. `checkedOn` is the day of that check, and goes with `person` and `ai`.
- Reviewers are not named.

### Actors

```json
"actors": [
  { "role": "maker", "name": "Google", "aka": ["Google DeepMind"], "note": "by Trajectory's account", "sourceIds": ["traj"] }
]
```

- `role`: `maker` (made the AI; shown as "Made the AI"), `operator` (was using or testing it, attackers included; "Ran it"), `affected` (harmed or targeted; "Affected"), `discloser` (made it public; "Made it public"). Every role needs at least one entry. A party with two roles gets two entries.
- `name`: the organisation, as readers know it. Describe private people, never name them: "A pedestrian". If nobody has been identified, say so: "Anonymous operator", "Not known".
- `aka`: optional, other names the text uses for the same party. The case page sets `name` and `aka` in bold where a section first mentions them, matching capitals exactly.
- `note`: optional, a few words when it rests on one party's account or needs a limit.
- `sourceIds`: every entry needs at least one.

### What stops a build

| Found | Draft | Reviewed |
|---|---|---|
| Tag or group that is not in `content/taxonomy.json`, or two tags where one is allowed | error | error |
| `tags`, a tag group, or a part of `context` missing | warning | error |
| `actors` missing (until all records have it) | warning | warning |
| An actor without a source, or a role without an actor | warning | error |
| Fewer than 3 (or than all, if there are fewer) or more than 6 key sources | warning | error |
| Key source that no person has checked, or `checkedOn` missing | warning | error |
| A source that is not key has no `checkedBy` | warning | warning |

The cards show the tags of every group except Safety Topic. Case pages show all of them: Impact Area in the box "Who could have been affected?", the rest above the title.

- Timeline `displayDate` is optional; without it the date is shown as e.g. `18 July 2025` or `11 February 2026, 00:33 UTC`. Entries should be in date order; they are shown sorted.
- Paragraph `label` is the verification label, shown as a small mark before the text. Use it when the evidence supports a grade and leave it out otherwise:
  `established` (a primary source we opened states it, or two independent parties confirm it), `reported` (rests on one party's account), `inferred` (our own reading or proposal), `unverified` (the source could not be opened or the claim could not be confirmed). Do not mix grades in one labelled paragraph.
- Paragraph `heading` is a one-line subheading shown above the paragraph.
- Timeline `kind` says what a dated entry is: `event` (it happened in the incident itself), `disclosure` (someone made it public), `response` (an action taken because of it), `research` (a study or replication), `context` (wider law, policy or events not caused by the incident). The event and its disclosure are always separate entries. The overview draws each kind with its own mark; the case page folds `research` and `context` under the incident's own dates. An entry without `kind` is drawn as a plain date.
- Severity levels (shown as "How worrying is it?" under How we check, with the count of cases at each level):
  1 **Low**: a narrow failure or a person's misuse of a tool; little direct bearing on catastrophic risk, useful mainly as an analogy.
  2 **Moderate**: an AI system acted against its developers' or users' intent, or misreported what it did, through a mechanism (such as specification gaming) that could matter far more in more capable systems; harm was limited or contained.
  3 **High**: a capable AI system acted autonomously against instructions or oversight, or did most of the work in a harmful operation, in a way that maps directly onto loss-of-control or catastrophic-misuse scenarios.
  4 **Critical**: an AI system caused, or came close to causing, large-scale or irreversible harm, or showed loss-of-control behaviour that safeguards did not contain.
  The rubric text lives in `SEVERITY` in `case_page.py`; change it there and here together.
- `relation` must be `direct` (direct follow-up) or `related` (related research).
- Every `sourceIds` entry must match a `sources[].id` in the same record. An empty list is allowed for editorial text, such as a MAISSI proposal.
- All text is plain text. The renderer escapes it.
- `TODO` marks unfinished work, in a `url` or inside text. Drafts may contain it; a `reviewed` record that still contains it fails the build.

## Rendering contract (Begüm, `scripts/case_page.py`)

```python
def render_case(record: dict) -> str:  # complete HTML document
```

- The generator calls it once for each published record and writes the result to `docs/cases/<slug>/index.html`.
- Escape all record text (`html.escape`).
- Use **relative links only**, because the site is served from a GitHub Pages project subpath (`/Faultwake/`):
  home `../../`, assets `../../assets/…`, Impressum `../../impressum/`.
- Layout (since December 2026): the database is a project run by three organisers of the Munich AI Safety Student Initiative (MAISSI), for readers from all backgrounds anywhere. Its look follows the Faultwake logo. The header (the site's name from `siteTitle`, links to the incidents, how we check and the About page, and a "Get involved" button to the band below); a hero band with breadcrumbs, the draft note and fields as tags, the title, the `lead` (or `summary`), an at-a-glance row of dates, counts, severity and status, the verification-label counts and "Why this date" (`dateBasis`), (no wave drawing on case pages). On the right, tabs (`GROUPS` in `case_page.py`): **General** (General overview, Why it matters, Advocacy & governance), and **Technical** (Technical overview, Technical gaps in safety, Current technical research with where to start); then **Timeline**, **Verification** and **Sources**, which concern both, as tabs of their own. With JavaScript (`case.js`) one section shows at a time, with a "Next" link to the following section of its tab; links into the page (`#general`, `#ref-3`, `#pathways`) open the section that holds them, footnotes open Sources with a link back, and Back returns to the previous section. On narrow screens the tabs sit in a bar under the header, with the active tab's sections in a second row. Without JavaScript the tabs are links and every section is in one long page. The sections are written in this order, each with its subtitle:
  `relevance` "Why it matters for AI safety", `general` "General overview" (with `uncertainty` at its end), `technical` "Technical overview", `gaps` "Technical gaps in safety", `research` "Current technical research" (with `pathways` at its end), `governance` "Advocacy & governance", `verification` "Verification notes", then **Sources**; then the dark band "Work on problems like this" (`#get-involved`: courses and fellowships, communities, free advising, from AISafety.com's worldwide listings) and the footer (the database's pages, places to start in AI safety, reporting an error on GitHub, Impressum). The five views are the user's standard names; a section without content is left out.
- Citations: each paragraph cites its sources as footnote numbers (superscript links to `#ref-N`), numbered in reading order; Sources lists every source once, with its domain. Timeline entries link their text to their first source and show each source's domain.
- Timeline: oldest first, a date column, a dot per entry in the colour of its `kind`, the kind as a small-capitals label, and "N months later" between far-apart dates. The first entry on `sortDate` gets the ringed dot. `research` and `context` entries fold under "Later research and wider context". A `displayDate` that adds to the date is shown as "Dated in the record as: …". Times are UTC. `build.py` has already validated the entries (`scripts/incident_timeline.py`).
- A record that is not `reviewed` (drafts appear only in preview builds) gets a "Soon to be human reviewed" bar and the same label in place of a review date under the header; the overview shows the same bar when any record is a draft. A `reviewed` record instead gets a green check badge, "Human reviewed `reviewedOn`" (`reviewed_badge` in `case_page.py`), under the header and as its Status; its overview card shows the severity's "reviewed" label in green instead.
- The hero holds only what the record states: filed-under date, `eventDate`, `disclosureDate`, fields, counts of sources and dated entries, counts of each verification label, status and `evidenceUpdatedOn`.
- Paragraph `heading`s become subheadings. Mark `TODO` notes in drafts.
- The page must contain the anchor IDs `general`, `technical`, `research` and `governance`, plus a footer link to the Impressum.
- Begüm's assets are `assets/case.css` (also holds the marks shared with the overview: labels, kinds, the dated timeline) and `assets/case.js`. The build copies `assets/` to `docs/assets/`.
- Use the Faultwake design tokens from `assets/tokens.css`, taken from the logo. The site is light by default, a calm reading page: navy (`--ink`) and blue (`--accent`) carry text, links and buttons; red (`--signal`) is the logo's signal and is used sparingly (the logo, the hero wave's peak and pulse). Incidents are coloured only by `severity`, in four shades of red (`--sev-1` to `--sev-4`), never by anything else. The one other status colour is green (`--reviewed`), used only for the check badge on human-reviewed records, always with its words. A dark mode overrides the same tokens under `html[data-mode="dark"]`; `assets/mode.js` (loaded in the head of every page) applies the reader's saved choice before the page draws and drives the header's mode toggle, which stays hidden without JavaScript. Fonts: Inter for text and headings (close to the logo's wordmark) and JetBrains Mono for dates and small labels, self-hosted in `assets/fonts/` under the SIL Open Font License, so no page loads anything from Google. `timeline.css` is the site base (header, footer, buttons, bands, mode toggle); `case.css` imports it, so case pages match the overview. The build adds a content hash to each CSS `@import` so browsers drop stale styles. The shared header, footer and band come from `site_header`, `site_footer` and `next_band` in `case_page.py`; their outside links are in its `LINKS` dict, and every page that has the header also has the band. The logo mark (a flat line, a small bump with a dot, a tall peak) is drawn by `logo_svg`; the tab icon is the same mark on a navy square (`assets/faultwake-icon.svg`, with PNG copies `favicon-32.png` and `apple-touch-icon.png`, linked with a content hash so browsers drop an old icon); the full-width hero wave that grows out of it is drawn by `wave_svg`. Its slow pulse stops under `prefers-reduced-motion`.
- Everything on the case page is `case_page.py`'s job, with `case.css` and `case.js`. `build.py` loads and validates the records, decides what is published, and writes the files; it stops with an error if `case_page.py` is missing.

## Overview (`scripts/overview_page.py`)

```python
def render_overview(records: list[dict], site: dict, page, published_status) -> str
```

- `build.py` calls it for `index.html`. Assets: `assets/overview.css` (imports `case.css`) and `assets/overview.js`.
- Parts: a hero (title and intro, editable with `heroTitle` and `heroIntro` in `site.json`, buttons to the incidents and the method, the full-width signal wave); figures (incidents, sources, dated entries, years covered); the incidents as cards on a vertical timeline grouped by year, each a short card outlined in its danger colour, with its severity meter, title, summary, tags, source count and "Read it as" links to the views the record has; the rest of the card links to the case page, and the date above it leaves out the note in brackets (kept in a tooltip) but says "Disclosed" or "Published" when the note does; "How we check" (the four verification labels and how dates and sources are handled, then the severity rubric "How worrying is it?" at `#severity`); the dark band; the footer.
- Everything is in the HTML, so without JavaScript every card is shown. With JavaScript there is search, order and one filter per group of `content/taxonomy.json`, with Danger Level (`severity`) first. Each filter lists its tags with their descriptions and the number of cases they stand for with the other filters as they are; tags no record has are left out. Tags of one filter widen the list, different filters narrow it. The whole selection is kept in the URL: `?danger=3&failure-mode=sandbagging,sycophancy&q=monitor&sort=old`. Renaming a tag or group breaks links that use it. Old `#i=<slug>` links are sent to the case page.
- The incident wave (`scripts/incident_wave.py`, `assets/incident-wave.js`) stands above the filters: one line through every rated incident, oldest to newest, scrolling sideways. `severity.level` sets a point's band; a small fixed offset made from the slug moves it inside the band and means nothing, as the note under it says. Between two incidents the line falls towards calm, further the longer the time between them. Incidents the filters leave out are faded. It needs at least three incidents.
- Tags on the cards and case pages (`tag_pill` in `case_page.py`) show their description as a tooltip on hover, keyboard focus and tap (`assets/tips.js`).
- Verification labels, kind marks and citations are rendered by the helpers in `case_page.py`, so both pages mark claims the same way.
- Case-page anchors used by the overview's links: `timeline`, `relevance`, `general`, `technical`, `gaps`, `research`, `pathways`, `governance`, `verification`, `sources`.

## About page (`build.py`, `render_about`)

- `about/index.html` says what the database is (for readers from all backgrounds, anywhere), who runs it (three MAISSI organisers), why it exists, and how to send corrections (GitHub issues). The names come from `team` in `content/site.json` (a list of `{"name": …, "role": …}`, role optional).

## Branches

- `main`: the release. `content` and `timeline-build` are merged into it; it is checked out only temporarily, for a merge or a release build.
- `content`: records, research notes and reports (content session).
- `timeline-build`: generator, record format, case-page renderer and styles, timeline page, checks and previews (site session). Case pages use the site style.
- `theme`: `main` with Begüm's case-page theme in `case.css` (teal palette, Georgia headings, her layout), for previewing the whole site in it.
- `case-pages`: Begüm's original branch, merged into `main`; kept on GitHub as history.
- Only regenerate and commit `docs/` on `main`, to avoid conflicts in generated files.

## Commands

```sh
python3 scripts/preview.py                # local preview, reviewed only -> preview/published/; serve, watch, live reload
python3 scripts/draft_preview.py          # local preview with drafts -> preview/drafts/; serve, watch, live reload
python3 scripts/draft_build.py            # build with drafts -> preview/drafts/ and check, once (no server)
                                          # previews: --no-watch, --no-serve, --port N (default: first free from 8000)
python3 scripts/check_record.py content/incidents/<slug>.json  # validate records without building
python3 scripts/build.py                  # release: reviewed records only -> docs/
python3 scripts/check_site.py --expect 10 # links, anchors, count (docs/)
python3 scripts/serve.py                  # serve docs/ at http://localhost:8000/Faultwake/
```
