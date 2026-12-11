// FI/EN-kielivalikko materiaalisivuston ylätunnisteeseen.
// FI on aktiivinen tällä sivulla; EN linkittää englanninkieliseen peilisivuun (en/).
(function () {
  var style = document.createElement("style");
  style.textContent =
    ".lang-toggle{display:inline-flex;align-items:center;gap:2px;border:1px solid rgba(255,255,255,.35);border-radius:9px;padding:2px;margin-left:10px}" +
    ".lang-toggle a,.lang-toggle span{font-size:12px;font-weight:700;padding:3px 8px;border-radius:7px;color:rgba(255,255,255,.75);text-decoration:none}" +
    ".lang-toggle span.active{background:rgba(255,255,255,.92);color:#1d3557}" +
    ".lang-toggle a:hover{color:#fff}";
  document.head.appendChild(style);

  var base = "/00-learning-platform-course-materials";
  var path = window.location.pathname;
  var rel = path.indexOf(base) === 0 ? path.slice(base.length) : path;
  if (rel.indexOf("/en/") === 0 || rel === "/en") return;
  var enHref = base + "/en" + (rel.endsWith("/") ? rel : rel.replace(/[^/]*$/, ""));
  if (rel === "" || rel === "/") enHref = base + "/en/";

  var header = document.querySelector(".md-header__inner");
  if (header && !document.querySelector(".lang-toggle")) {
    var toggle = document.createElement("div");
    toggle.className = "lang-toggle";
    toggle.setAttribute("aria-label", "Kieli / Language");
    toggle.innerHTML = '<span class="active">FI</span><a href="' + enHref + '">EN</a>';
    header.appendChild(toggle);
  }
})();
