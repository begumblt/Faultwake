// Overview (scripts/overview_page.py). The page is complete without this script.
// With it: search, change the order and filter by danger level and tags. Options of one
// filter widen the list (any of them), different filters narrow it (all of them). The whole
// selection is kept in the URL (?danger=3&failure-mode=sandbagging,sycophancy&q=…&sort=old),
// so a link shows the same list. Old links to #i=<slug> open that incident.
(() => {
  const old = /^#i[=-]([a-z0-9-]+)$/.exec(location.hash);
  if (old) { location.replace(`cases/${old[1]}/`); return; }

  const items = Array.from(document.querySelectorAll(".inc"));
  if (!items.length) return;
  document.documentElement.classList.add("js");

  const spine = document.querySelector(".spine");
  const years = Array.from(document.querySelectorAll(".year"));
  const bar = document.querySelector(".filters");
  const toggle = document.getElementById("filters-toggle");
  const search = document.getElementById("q");
  const sort = document.getElementById("sort");
  const chosen = document.getElementById("chosen");
  const shown = document.getElementById("shown-count");
  const noMatch = document.getElementById("no-match");

  const groups = Array.from(document.querySelectorAll(".fgroup")).map(el => ({
    el, key: el.dataset.key, button: el.querySelector(".fbtn"), panel: el.querySelector(".fpanel"),
    boxes: Array.from(el.querySelectorAll("input")),
  }));
  const cases = items.map(li => ({
    li, match: new Set(li.dataset.match.split(" ")), words: "",
  }));
  // Search also finds tags that the card does not show.
  const names = new Map();
  groups.forEach(g => g.boxes.forEach(b => names.set(`${g.key}:${b.value}`, b.dataset.name)));
  const onWave = new Map(Array.from(document.querySelectorAll(".iw-point"), p => [p.dataset.slug, p]));
  cases.forEach(c => {
    c.point = onWave.get(c.li.dataset.slug);
    c.words = (c.li.textContent + " " + Array.from(c.match, m => names.get(m) || "").join(" ")).toLowerCase();
  });

  // Selection from the URL; names it does not know are ignored.
  const params = new URLSearchParams(location.search);
  groups.forEach(g => {
    const wanted = (params.get(g.key) || "").split(",");
    g.boxes.forEach(b => { b.checked = wanted.includes(b.value); });
  });
  search.value = params.get("q") || "";
  sort.value = params.get("sort") === "old" ? "old" : "new";

  const picked = g => g.boxes.filter(b => b.checked);

  function writeUrl() {
    const parts = groups.filter(g => picked(g).length)
      .map(g => `${g.key}=${picked(g).map(b => b.value).join(",")}`);
    if (search.value.trim()) parts.push("q=" + encodeURIComponent(search.value.trim()));
    if (sort.value === "old") parts.push("sort=old");
    history.replaceState(null, "", location.pathname + (parts.length ? "?" + parts.join("&") : "") + location.hash);
  }

  function count(el, n) { el.textContent = n; el.hidden = !n; }

  function apply() {
    const needle = search.value.trim().toLowerCase();
    // For each case: which filters it fails. An option's number ignores its own filter,
    // so it says how many cases that option stands for with the other filters as they are.
    const wants = groups.map(g => picked(g).map(b => `${g.key}:${b.value}`));
    cases.forEach(c => {
      c.found = !needle || c.words.includes(needle);
      c.fails = groups.filter((g, i) => wants[i].length && !wants[i].some(w => c.match.has(w)));
      c.li.hidden = !c.found || c.fails.length > 0;
      if (c.point) c.point.classList.toggle("is-out", c.li.hidden);
    });
    years.forEach(y => { y.hidden = !y.querySelector(".inc:not([hidden])"); });

    let total = 0;
    chosen.replaceChildren();
    groups.forEach(g => {
      g.boxes.forEach(b => {
        const n = cases.filter(c => c.found && c.match.has(`${g.key}:${b.value}`)
          && c.fails.every(f => f === g)).length;
        const option = b.closest(".fopt");
        option.querySelector(".n").textContent = n;
        option.classList.toggle("is-zero", n === 0);
      });
      const on = picked(g);
      total += on.length;
      count(g.button.querySelector(".fbtn-n"), on.length);
      g.button.classList.toggle("is-on", on.length > 0);
      on.forEach(b => {
        const pick = document.createElement("button");
        pick.type = "button";
        pick.className = "pick";
        // Danger levels are plain words ("High"), so the chip names the filter too.
        const label = (g.key === "danger" ? "Danger: " : "") + b.dataset.name;
        pick.textContent = label;
        const icon = b.closest(".fopt").querySelector(".tag-icon");
        if (icon) pick.prepend(icon.cloneNode(true));
        const x = document.createElement("span");
        x.setAttribute("aria-hidden", "true");
        x.textContent = "✕";
        pick.append(x);
        pick.setAttribute("aria-label", `Remove ${label}`);
        pick.addEventListener("click", () => {
          const at = Array.from(chosen.children).indexOf(pick);
          b.checked = false;
          apply();
          (chosen.children[Math.min(at, chosen.children.length - 1)] || search).focus();
        });
        chosen.append(pick);
      });
    });
    if (total) {
      const clear = document.createElement("button");
      clear.type = "button";
      clear.className = "clear";
      clear.textContent = "Clear all";
      clear.addEventListener("click", () => {
        groups.forEach(g => g.boxes.forEach(b => { b.checked = false; }));
        apply();
        search.focus();
      });
      chosen.append(clear);
    }
    count(toggle.querySelector(".fbtn-n"), total);
    const visible = cases.filter(c => !c.li.hidden).length;
    if (shown.textContent !== String(visible)) shown.textContent = visible;
    noMatch.hidden = visible > 0;
  }

  // Order: the years, and the incidents inside each year.
  function order() {
    const dir = sort.value === "old" ? 1 : -1;
    years.slice().sort((a, b) => dir * (a.dataset.year - b.dataset.year)).forEach(y => {
      const list = y.querySelector(".incs");
      Array.from(list.children).sort((a, b) => dir * a.dataset.sort.localeCompare(b.dataset.sort)
        || a.dataset.slug.localeCompare(b.dataset.slug)).forEach(li => list.append(li));
      spine.append(y);
    });
  }

  // One filter is open at a time. A panel that would leave the page opens to the left.
  function open(group) {
    groups.forEach(g => {
      const on = g === group;
      g.button.setAttribute("aria-expanded", String(on));
      g.panel.hidden = !on;
      g.panel.classList.remove("is-right");
      if (on && g.panel.getBoundingClientRect().right > document.documentElement.clientWidth - 8) {
        g.panel.classList.add("is-right");
      }
    });
  }
  const narrow = matchMedia("(max-width: 760px)");
  groups.forEach(g => {
    g.button.addEventListener("click", () => open(g.panel.hidden ? g : null));
    g.boxes.forEach(b => b.addEventListener("change", () => { apply(); writeUrl(); }));
    g.el.addEventListener("keydown", event => {
      if (event.key === "Escape" && !g.panel.hidden) { open(null); g.button.focus(); }
    });
    g.el.addEventListener("focusout", event => {
      if (!narrow.matches && event.relatedTarget && !g.el.contains(event.relatedTarget)) open(null);
    });
  });
  document.addEventListener("click", event => {
    if (!narrow.matches && !event.target.closest(".fgroup")) open(null);
  });
  toggle.addEventListener("click", () => {
    const on = bar.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(on));
  });

  let typing;
  search.addEventListener("input", () => {
    apply();
    clearTimeout(typing);  // browsers limit how often the address may change
    typing = setTimeout(writeUrl, 300);
  });
  sort.addEventListener("change", () => { order(); writeUrl(); });
  chosen.addEventListener("click", writeUrl);

  if (sort.value === "old") order();
  apply();
})();
