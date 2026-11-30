"use strict";
/* Light / dark / system theme. Loaded in <head> so the right theme is set before the page paints.
   The choice is kept in this browser (localStorage); "system" follows the operating system. */
(function () {
  const KEY = "bc-theme";
  const CHOICES = ["light", "dark", "system"];
  const media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;

  function stored() {
    try { const v = localStorage.getItem(KEY); return CHOICES.includes(v) ? v : "dark"; } catch (_) { return "dark"; }
  }
  function resolve(choice) {
    return choice === "system" ? (media && media.matches ? "light" : "dark") : choice;
  }
  function apply(choice) {
    const root = document.documentElement;
    root.dataset.theme = resolve(choice);
    root.dataset.themeChoice = choice;
    document.dispatchEvent(new CustomEvent("themechange", { detail: { choice, theme: root.dataset.theme } }));
  }
  function set(choice) {
    if (!CHOICES.includes(choice)) return;
    try { localStorage.setItem(KEY, choice); } catch (_) { /* private mode: the choice lasts for this page only */ }
    apply(choice);
  }

  window.BCTheme = {
    CHOICES,
    get: stored,
    set,
    /* the top-bar button flips between light and dark */
    toggle() { set(resolve(stored()) === "dark" ? "light" : "dark"); },
  };
  if (media) media.addEventListener("change", () => { if (stored() === "system") apply("system"); });
  apply(stored());
})();
