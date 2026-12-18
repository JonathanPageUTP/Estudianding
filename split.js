// Pantalla dividida: agrega un botón pequeño en cualquier página para abrirla
// junto a otra (arriba/abajo o lado a lado). El visor vive en split.html.
(function () {
  if (window.__esSplit) return;
  window.__esSplit = true;

  var script = document.currentScript;
  if (!script || !script.src) return;
  var root = new URL("./", script.src);

  function pdfViewerUrl(url) {
    var v = new URL("pdf.html", root);
    var rel = url.pathname.indexOf(root.pathname) === 0 ? url.pathname.slice(root.pathname.length) : url.pathname;
    v.searchParams.set("f", decodeURIComponent(rel) + url.search);
    return v.href;
  }

  var inFrame;
  try { inFrame = window.self !== window.top; } catch (e) { inFrame = true; }
  if (inFrame) {
    // Dentro de un panel no se muestra el botón (evita divisiones anidadas)
    document.documentElement.classList.add("es-in-split");

    // Dentro de un panel: los PDF se abren en el visor propio (los navegadores
    // móviles no muestran PDF dentro de un iframe) y los enlaces internos con
    // target="_blank" se quedan en el mismo panel en vez de abrir otra pestaña.
    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
      if (!a || a.hasAttribute("download") || a.hasAttribute("data-es-native")) return;
      var url;
      try { url = new URL(a.getAttribute("href"), location.href); } catch (err) { return; }
      if (url.origin !== location.origin) return;
      if (/\.pdf$/i.test(url.pathname)) {
        e.preventDefault();
        location.href = pdfViewerUrl(url);
      } else if (a.target === "_blank") {
        e.preventDefault();
        location.href = url.href;
      }
    }, true);
    return;
  }

  function relativeToRoot() {
    var path = location.pathname;
    var base = root.pathname;
    var rel = path.indexOf(base) === 0 ? path.slice(base.length) : path;
    return (rel || "index.html") + location.search + location.hash;
  }

  function mount() {
    if (document.getElementById("esSplitBtn")) return;

    var css = document.createElement("style");
    css.textContent =
      "#esSplitBtn{position:fixed;right:0;top:50%;transform:translateY(-50%);z-index:9990;" +
      "width:30px;height:46px;padding:0 0 0 2px;margin:0;border:1px solid rgba(255,255,255,.14);border-right:0;" +
      "border-radius:12px 0 0 12px;background:rgba(17,17,17,.62);color:#fff;" +
      "-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);display:flex;align-items:center;justify-content:center;" +
      "cursor:pointer;opacity:.6;transition:opacity .25s ease,width .25s ease;-webkit-tap-highlight-color:transparent;" +
      "box-shadow:0 4px 14px -4px rgba(0,0,0,.35)}" +
      "#esSplitBtn:hover,#esSplitBtn:focus-visible{opacity:1;width:36px;outline:none}" +
      "#esSplitBtn svg{width:17px;height:17px;display:block}" +
      "@media print{#esSplitBtn{display:none}}";
    document.head.appendChild(css);

    var btn = document.createElement("button");
    btn.id = "esSplitBtn";
    btn.type = "button";
    btn.title = "Dividir pantalla";
    btn.setAttribute("aria-label", "Dividir pantalla en dos");
    btn.innerHTML =
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' +
      '<rect x="4" y="3" width="16" height="18" rx="2.5"/><path d="M4 12h16"/></svg>';
    btn.addEventListener("click", function () {
      var url = new URL("split.html", root);
      url.searchParams.set("a", relativeToRoot());
      url.searchParams.set("b", "index.html");
      location.href = url.href;
    });
    document.body.appendChild(btn);
  }

  if (document.body) mount();
  else document.addEventListener("DOMContentLoaded", mount);
})();
