// The incident wave (scripts/incident_wave.py): opens with the newest incident in the middle, scrolls by
// dragging, arrow buttons and arrow keys, and names a point on hover, focus or first tap.
(() => {
  const wave = document.querySelector(".iw");
  if (!wave) return;
  const view = wave.querySelector(".iw-scroll");
  const points = Array.from(wave.querySelectorAll(".iw-point"));
  const moves = Array.from(wave.querySelectorAll(".iw-move"));
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const behavior = () => (calm.matches ? "auto" : "smooth");

  // The box that names a point. The link itself already says the same to a screen reader.
  const box = document.createElement("a");
  box.className = "tip iw-box";
  box.tabIndex = -1;
  box.hidden = true;
  const when = document.createElement("b");
  const title = document.createElement("span");
  const rating = document.createElement("span");
  title.className = "iw-title";
  box.append(when, title, rating);
  wave.append(box);
  let current = null;
  let timer;

  function hide() {
    clearTimeout(timer);
    if (current) current.classList.remove("is-current");
    current = null;
    box.hidden = true;
  }
  function place() {
    if (!current) return;
    const at = current.getBoundingClientRect();
    const size = box.getBoundingClientRect();
    const wide = document.documentElement.clientWidth;
    if (at.right < 0 || at.left > wide || at.bottom < 0 || at.top > innerHeight) { hide(); return; }
    box.style.left = `${Math.max(8, Math.min(at.left + at.width / 2 - size.width / 2, wide - size.width - 8))}px`;
    const below = at.bottom + 4;
    box.style.top = `${below + size.height <= innerHeight - 8 ? below : at.top - size.height - 4}px`;
  }
  function show(point) {
    clearTimeout(timer);
    if (current === point) return;
    hide();
    current = point;
    point.classList.add("is-current");
    when.textContent = point.dataset.date;
    title.textContent = point.textContent.split(`. ${point.dataset.date}. `)[0];
    rating.replaceChildren(point.parentElement.querySelector("template").content.cloneNode(true));
    box.href = point.href;
    box.hidden = false;
    place();
  }
  const later = () => { clearTimeout(timer); timer = setTimeout(hide, 180); };

  // One point is in the tab order; the arrow keys move between points.
  function rove(point) { points.forEach(p => { p.tabIndex = p === point ? 0 : -1; }); }
  rove(points[points.length - 1]);

  let touched = false;
  let moved = false;
  points.forEach((point, i) => {
    point.addEventListener("pointerenter", event => { if (event.pointerType !== "touch" && !drag) show(point); });
    point.addEventListener("pointerleave", event => { if (event.pointerType !== "touch") later(); });
    point.addEventListener("focus", () => { rove(point); if (point.matches(":focus-visible")) show(point); });
    point.addEventListener("blur", later);
    point.addEventListener("pointerdown", event => { touched = event.pointerType === "touch"; });
    point.addEventListener("click", event => {
      // The first tap names the point, the second opens it.
      if (touched && current !== point) { event.preventDefault(); show(point); }
      touched = false;
    });
    point.addEventListener("keydown", event => {
      const to = { ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: points.length - 1 }[event.key];
      if (to === undefined) return;
      event.preventDefault();
      const next = points[to];
      if (!next) return;
      next.focus({ preventScroll: true });
      next.scrollIntoView({ behavior: "auto", block: "nearest", inline: "center" });
      show(next);
    });
  });
  box.addEventListener("pointerenter", () => clearTimeout(timer));
  box.addEventListener("pointerleave", later);
  document.addEventListener("keydown", event => { if (event.key === "Escape") hide(); });
  document.addEventListener("pointerdown", event => {
    if (!box.contains(event.target) && !event.target.closest(".iw-point")) hide();
  });

  // Drag with a mouse; touch and trackpads scroll by themselves.
  let drag = null;
  view.addEventListener("pointerdown", event => {
    if (event.pointerType !== "mouse" || event.button !== 0) return;
    drag = { x: event.clientX, left: view.scrollLeft };
    moved = false;
  });
  addEventListener("pointermove", event => {
    if (!drag) return;
    const by = event.clientX - drag.x;
    if (!moved && Math.abs(by) < 5) return;
    moved = true;
    hide();
    view.classList.add("is-dragging");
    view.scrollLeft = drag.left - by;
  });
  const drop = () => { drag = null; view.classList.remove("is-dragging"); };
  addEventListener("pointerup", drop);
  addEventListener("pointercancel", drop);
  view.addEventListener("click", event => {
    if (moved) { event.preventDefault(); event.stopPropagation(); moved = false; }
  }, true);

  function ends() {
    const max = view.scrollWidth - view.clientWidth;
    moves.forEach(b => {
      b.hidden = max <= 1;
      b.disabled = Number(b.dataset.move) < 0 ? view.scrollLeft <= 1 : view.scrollLeft >= max - 1;
    });
  }
  moves.forEach(b => b.addEventListener("click", () => {
    view.scrollBy({ left: Number(b.dataset.move) * view.clientWidth * .7, behavior: behavior() });
  }));
  view.addEventListener("scroll", () => { place(); ends(); }, { passive: true });
  addEventListener("scroll", place, { passive: true });
  addEventListener("resize", () => { place(); ends(); });

  view.scrollLeft = view.scrollWidth;   // the newest incident in the middle
  ends();
})();
