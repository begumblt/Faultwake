// Tooltips for tags (tag_pill in scripts/case_page.py): any element with data-tip shows it on
// hover, keyboard focus and tap. One shared box, kept inside the window. Escape closes it.
(() => {
  if (!document.querySelector("[data-tip]")) return;
  const box = document.createElement("div");
  box.className = "tip";
  box.id = "tip";
  box.setAttribute("role", "tooltip");
  box.hidden = true;
  const group = document.createElement("b");
  const words = document.createElement("span");
  box.append(group, words);
  document.body.append(box);

  let owner = null;
  let timer;

  function hide() {
    clearTimeout(timer);
    if (owner) owner.removeAttribute("aria-describedby");
    owner = null;
    box.hidden = true;
  }

  function show(el) {
    clearTimeout(timer);
    if (owner === el) return;
    hide();
    owner = el;
    group.textContent = el.dataset.tipGroup || "";
    words.textContent = el.dataset.tip;
    box.hidden = false;
    el.setAttribute("aria-describedby", "tip");
    place();
  }

  function place() {
    if (!owner) return;
    const at = owner.getBoundingClientRect();
    if (at.bottom < 0 || at.top > window.innerHeight) { hide(); return; }
    const size = box.getBoundingClientRect();
    const right = document.documentElement.clientWidth - size.width - 8;
    box.style.left = `${Math.max(8, Math.min(at.left, right))}px`;
    const below = at.bottom + 6;
    const fits = below + size.height <= window.innerHeight - 8 || at.top < size.height + 14;
    box.style.top = `${fits ? below : at.top - size.height - 6}px`;
  }

  const tagAt = event => (event.target instanceof Element ? event.target.closest("[data-tip]") : null);

  // Leaving waits a moment, so the pointer can move onto the box and select its text.
  document.addEventListener("pointerover", event => {
    if (event.pointerType === "touch") return;
    const el = tagAt(event);
    if (el) show(el);
    else if (box.contains(event.target)) clearTimeout(timer);
    else if (owner) { clearTimeout(timer); timer = setTimeout(hide, 150); }
  });
  document.addEventListener("focusin", event => {
    const el = tagAt(event);
    if (el && el.matches(":focus-visible")) show(el);
  });
  document.addEventListener("focusout", event => { if (event.target === owner) hide(); });
  document.addEventListener("click", event => {
    const el = tagAt(event);
    if (el) show(el);
    else if (!box.contains(event.target)) hide();
  });
  document.addEventListener("keydown", event => { if (event.key === "Escape") hide(); });
  // Follow the tag: focusing one with the keyboard can scroll the page.
  addEventListener("scroll", place, { passive: true });
  addEventListener("resize", place);
})();
