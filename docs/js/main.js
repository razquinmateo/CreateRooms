/* Grupos para Meet — selector de idioma y enlaces de tienda. Sin dependencias. */
(function () {
  "use strict";

  // ▼ Cuando tengas el link de Firefox (AMO), pegalo acá entre las comillas. ▼
  var FIREFOX_URL = "https://addons.mozilla.org/es-MX/firefox/addon/grupos-para-meet/";

  var root = document.documentElement;
  var KEY = "gpm-web-lang";
  var buttons = document.querySelectorAll("[data-set-lang]");

  function read() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(l) { try { localStorage.setItem(KEY, l); } catch (e) {} }

  function apply(l) {
    root.lang = l;
    var cap = l === "en" ? "En" : "Es";
    if (root.dataset["title" + cap]) document.title = root.dataset["title" + cap];
    var meta = document.querySelector('meta[name="description"]');
    if (meta && root.dataset["desc" + cap]) meta.content = root.dataset["desc" + cap];
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.setLang === l)); });
  }

  var fromUrl = new URLSearchParams(location.search).get("lang");
  var initial = fromUrl === "en" || fromUrl === "es" ? fromUrl : read();
  apply(initial === "en" ? "en" : "es"); // español por defecto

  buttons.forEach(function (b) {
    b.addEventListener("click", function () { save(b.dataset.setLang); apply(b.dataset.setLang); });
  });

  document.querySelectorAll(".js-firefox").forEach(function (a) {
    if (FIREFOX_URL) {
      a.href = FIREFOX_URL;
      a.removeAttribute("aria-disabled");
      a.classList.add("alt");
    } else {
      a.addEventListener("click", function (e) { e.preventDefault(); });
    }
  });
})();
