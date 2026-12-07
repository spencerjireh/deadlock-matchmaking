// Renders every <div class="vl-chart" data-chart="name"> from assets/charts/name.json,
// themed to match the page, and re-renders when the light/dark switch is used.
(function () {
  const base = new URL("../charts/", document.currentScript.src);
  const specs = new Map();
  const views = new Map();

  const themes = {
    light: { ink: "#1c1915", ink2: "#5c5446", grid: "#dccfb4", axis: "#b9ab8d" },
    dark: { ink: "#efdebf", ink2: "#a99d86", grid: "#2e2a24", axis: "#4a443a" },
  };

  function mode() {
    return document.body.getAttribute("data-md-color-scheme") === "slate" ? "dark" : "light";
  }

  function wrap(text, max) {
    const lines = [""];
    text.split(" ").forEach(function (w) {
      const cur = lines[lines.length - 1];
      if (cur && (cur + " " + w).length > max) lines.push(w);
      else lines[lines.length - 1] = cur ? cur + " " + w : w;
    });
    return lines.length > 1 ? lines : text;
  }

  // Axis titles are single strings in the specs; break them to fit the space available.
  function fit(spec, width) {
    const s = JSON.parse(JSON.stringify(spec));
    const h = typeof s.height === "number" ? s.height : 400;
    (s.layer || [s]).forEach(function (l) {
      const e = l.encoding || {};
      if (e.x && typeof e.x.title === "string") e.x.title = wrap(e.x.title, Math.max(20, Math.floor((width - 60) / 6.4)));
      if (e.y && typeof e.y.title === "string") e.y.title = wrap(e.y.title, Math.max(20, Math.floor(h / 6.4)));
    });
    return s;
  }

  function config(t, narrow) {
    const font = getComputedStyle(document.body).fontFamily;
    return {
      background: "transparent",
      font: font,
      view: { stroke: null },
      axis: {
        labelColor: t.ink2, titleColor: t.ink2, labelFontSize: 12, titleFontSize: 12, titleFontWeight: "normal",
        titlePadding: 10, gridColor: t.grid, domainColor: t.axis, tickColor: t.axis, labelLimit: 220,
      },
      axisY: { domain: false, ticks: false, labelPadding: 8 },
      axisX: { grid: false },
      axisXBand: narrow ? { labelAngle: -40, labelAlign: "right", labelBaseline: "middle" } : { labelAngle: 0 },
      legend: { labelColor: t.ink, titleColor: t.ink2, labelFontSize: 12, titleFontSize: 12, titleFontWeight: "normal", symbolSize: 90, labelLimit: 400 },
      text: { color: t.ink, font: font },
      rule: { color: t.ink2 },
      point: { opacity: 1 },
    };
  }

  async function render(el) {
    const name = el.dataset.chart;
    if (!specs.has(name)) {
      specs.set(name, fetch(new URL(name + ".json", base)).then(function (r) {
        if (!r.ok) throw new Error("chart " + name + ": HTTP " + r.status);
        return r.json();
      }));
    }
    const spec = await specs.get(name);
    const m = mode();
    if (views.has(el)) views.get(el).finalize();
    const width = el.getBoundingClientRect().width || 700;
    const narrow = width < 520;
    const res = await vegaEmbed(el, fit(spec, width), { actions: false, renderer: "svg", config: config(themes[m], narrow), loader: { baseURL: new URL("../", base).href }, tooltip: { theme: m === "dark" ? "dark" : "light" } });
    views.set(el, res);
    el.dataset.rendered = m + (narrow ? "-narrow" : "");
  }

  function renderAll() {
    document.querySelectorAll(".vl-chart").forEach(function (el) {
      render(el).catch(function (e) {
        el.textContent = "This chart could not be loaded.";
        console.error(e);
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    renderAll();
    // charts inside a closed breakdown have no width yet; draw them when it opens
    document.addEventListener("toggle", function (e) {
      if (e.target.open) e.target.querySelectorAll(".vl-chart").forEach(function (el) { render(el).catch(console.error); });
    }, true);
    new MutationObserver(renderAll).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });
    // re-render when a resize crosses the narrow layout threshold (for example rotating a phone)
    let timer = null;
    window.addEventListener("resize", function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        document.querySelectorAll(".vl-chart").forEach(function (el) {
          const narrow = (el.getBoundingClientRect().width || 700) < 520;
          if ((el.dataset.rendered || "").endsWith("-narrow") !== narrow) render(el).catch(console.error);
        });
      }, 200);
    });
  });
})();
