"use strict";

const menuToggle = document.querySelector(".menu-toggle");
const languages = document.querySelector(".languages");
const themeToggle = document.querySelector(".theme-toggle");
const choices = document.querySelectorAll(".choices button");
const examples = document.querySelectorAll(".example");

function showTheme() {
  applyTheme();
  themeToggle.setAttribute("aria-pressed", String(document.documentElement.dataset.bsTheme === "dark"));
}

/** Wissel van modus en onthoud de keuze als de browser dat toelaat. */
function toggleTheme() {
  const theme = document.documentElement.dataset.bsTheme === "dark" ? "light" : "dark";
  try {
    localStorage.setItem("podbalk.site.theme", theme);
  } catch {
    // Zonder opslag geldt de keuze alleen voor deze pagina.
  }
  document.documentElement.dataset.bsTheme = theme;
  themeToggle.setAttribute("aria-pressed", String(theme === "dark"));
}

function setMenu(open) {
  menuToggle.setAttribute("aria-expanded", String(open));
}

/** Toon het gekozen voorbeeld; zonder JavaScript staan ze allemaal onder elkaar. */
function showExample(selected) {
  choices.forEach((choice, index) => choice.setAttribute("aria-pressed", String(index === selected)));
  examples.forEach((example, index) => { example.hidden = index !== selected; });
}

menuToggle.hidden = false;
themeToggle.hidden = false;
showTheme();
themeToggle.addEventListener("click", toggleTheme);
systemDark.addEventListener("change", showTheme);
window.addEventListener("storage", showTheme);
menuToggle.addEventListener("click", () => setMenu(menuToggle.getAttribute("aria-expanded") !== "true"));
document.addEventListener("keydown", event => {
  if (event.key !== "Escape") return;
  if (languages.open) {
    languages.open = false;
    languages.querySelector("summary").focus();
    return;
  }
  if (menuToggle.getAttribute("aria-expanded") !== "true") return;
  setMenu(false);
  menuToggle.focus();
});
document.addEventListener("click", event => {
  if (!languages.contains(event.target)) languages.open = false;
});
if (choices.length) {
  document.querySelector(".choices").hidden = false;
  choices.forEach((choice, index) => choice.addEventListener("click", () => showExample(index)));
  showExample(0);
}
