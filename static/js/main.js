/* main.js: data bersama, komunikasi ke backend, navigasi,
   form parameter, serta halaman Diskrit/Kontinu dan Panduan. */

const App = {
  meta: [],          // daftar distribusi dari server
  guide: {},         // materi panduan dari server
  aiReady: false,
  lastCalc: null,    // permintaan kalkulator terakhir (dipakai simulasi & AI)
  lastCalcLabel: "",
  lastSim: null,     // permintaan simulasi terakhir (lengkap dengan seed)
  onShow: {},        // fungsi yang dijalankan saat sebuah halaman dibuka
};

const $ = (selector) => document.querySelector(selector);

/* Buat elemen HTML dengan aman (teks tidak pernah dianggap sebagai HTML) */
function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key === "class") node.className = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  node.append(...children.flat().filter((child) => child !== null && child !== undefined));
  return node;
}

/* Kirim data ke Flask. Tanpa `body` berarti GET. */
async function api(url, body) {
  let response;
  try {
    response = await fetch(url, body
      ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
      : undefined);
  } catch {
    throw new Error("Server tidak bisa dihubungi. Pastikan aplikasi masih berjalan.");
  }
  let data;
  try { data = await response.json(); } catch { throw new Error("Jawaban server tidak bisa dibaca."); }
  if (!response.ok) throw new Error(data.error || "Terjadi kesalahan.");
  return data;
}

function showError(node, message) {
  node.textContent = message || "";
  node.hidden = !message;
}

const findDist = (id) => App.meta.find((d) => d.id === id);
const num = (value, digits = 6) => Number(value.toFixed(digits)).toString();

/* ---------- Form dinamis: isian berubah sesuai distribusi ---------- */
function field(prefix, name, label, value, step = "any", hint = "") {
  return el("label", { class: "field" },
    el("span", {}, label),
    el("input", { id: `${prefix}-${name}`, "data-name": name, type: "text", inputmode: "decimal", value, step }),
    hint ? el("small", {}, hint) : null);
}

function fillDistSelect(select) {
  for (const kind of ["diskrit", "kontinu"]) {
    select.append(el("optgroup", { label: kind === "diskrit" ? "Diskrit" : "Kontinu" },
      App.meta.filter((d) => d.kind === kind).map((d) => el("option", { value: d.id }, d.name))));
  }
}

/* Membuat satu "set form" (dipakai kalkulator dan simulasi) */
function createForm(prefix) {
  const distSelect = $(`#${prefix}Dist`);
  const modeSelect = $(`#${prefix}Mode`);
  const paramBox = $(`#${prefix}Params`);
  const queryBox = $(`#${prefix}Query`);

  function renderQuery() {
    const dist = findDist(distSelect.value);
    if (dist.kind === "diskrit") {
      queryBox.replaceChildren(field(prefix, "k", "Nilai k", dist.k_default));
    } else if (modeSelect.value === "between") {
      queryBox.replaceChildren(
        field(prefix, "x1", "Batas bawah interval", dist.x_default.x1),
        field(prefix, "x2", "Batas atas interval", dist.x_default.x2));
    } else {
      queryBox.replaceChildren(field(prefix, "x", "Nilai x", dist.x_default.x));
    }
  }

  function renderAll() {
    const dist = findDist(distSelect.value);
    paramBox.replaceChildren(...dist.params.map((p) => field(prefix, p.name, p.label, p.default, p.step, p.hint)));
    const modes = dist.kind === "diskrit"
      ? [["eq", "P(X = k)"], ["le", "P(X ≤ k)"], ["ge", "P(X ≥ k)"]]
      : [["between", "P(a ≤ X ≤ b)"], ["le", "P(X ≤ x)"], ["ge", "P(X ≥ x)"]];
    modeSelect.replaceChildren(...modes.map(([value, text]) => el("option", { value }, text)));
    renderQuery();
  }

  const values = (box) => Object.fromEntries([...box.querySelectorAll("input")].map((i) => [i.dataset.name, i.value.trim()]));

  fillDistSelect(distSelect);
  distSelect.addEventListener("change", renderAll);
  modeSelect.addEventListener("change", renderQuery);
  renderAll();

  return {
    read: () => ({ distribution: distSelect.value, params: values(paramBox), mode: modeSelect.value, query: values(queryBox) }),
    write(request) {
      distSelect.value = request.distribution;
      renderAll();
      modeSelect.value = request.mode;
      renderQuery();
      for (const [name, value] of Object.entries({ ...request.params, ...request.query })) {
        const input = $(`#${prefix}-${name}`);
        if (input) input.value = value;
      }
    },
  };
}

/* ---------- Navigasi berdasarkan #hash ---------- */
function showView() {
  const name = location.hash.slice(1) || "dashboard";
  const view = document.getElementById(`view-${name}`) || $("#view-dashboard");
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("is-active", v === view));
  document.querySelectorAll(".rail nav a").forEach((a) => {
    if (a.hash === `#${view.id.slice(5)}`) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  $(".rail").classList.remove("is-open");
  $("#railToggle").setAttribute("aria-expanded", "false");
  window.scrollTo(0, 0);
  App.onShow[view.id.slice(5)]?.();
  // Grafik perlu diukur ulang setelah halaman terlihat
  view.querySelectorAll(".js-plotly-plot").forEach((plot) => window.Plotly?.Plots.resize(plot));
}

/* ---------- Dashboard ---------- */
function renderDashboard() {
  for (const [kind, target, page] of [["diskrit", "#dashDiscrete", "diskrit"], ["kontinu", "#dashContinuous", "kontinu"]]) {
    $(target).replaceChildren(...App.meta.filter((d) => d.kind === kind).map((d) =>
      el("li", {}, el("a", { href: `#${page}`, onclick: () => Catalog.select(d.id) },
        el("b", {}, d.name), el("span", {}, d.summary)))));
  }
}

/* ---------- Halaman Distribusi Diskrit / Kontinu ---------- */
const Catalog = {
  pages: {
    diskrit: { list: "#listDiscrete", sheet: "#sheetDiscrete", current: "binomial" },
    kontinu: { list: "#listContinuous", sheet: "#sheetContinuous", current: "normal" },
  },

  select(id) {
    this.pages[findDist(id).kind].current = id;
    this.render(findDist(id).kind);
  },

  async render(kind) {
    const page = this.pages[kind];
    const dist = findDist(page.current);
    if (!dist) return;
    $(page.list).replaceChildren(...App.meta.filter((d) => d.kind === kind).map((d) =>
      el("button", { type: "button", "aria-pressed": String(d.id === dist.id), onclick: () => this.select(d.id) }, d.name)));

    const chart = el("div", { class: "chart chart-small" });
    $(page.sheet).replaceChildren(
      el("h2", {}, `Distribusi ${dist.name}`),
      el("p", {}, App.guide[dist.id].definition),
      el("p", { class: "formula" }, dist.formula),
      el("h3", {}, "Parameter"),
      el("ul", {}, App.guide[dist.id].symbols.map((s) => el("li", {}, s))),
      el("h3", {}, "Bentuk grafik (contoh parameter)"),
      chart,
      el("div", { class: "actions" },
        el("button", { type: "button", class: "btn btn-accent", onclick: () => Calculator.open(App.guide[dist.id].example.request) }, "Hitung distribusi ini"),
        el("button", { type: "button", class: "btn", onclick: () => Guide.open(dist.id) }, "Baca materinya")));

    try {
      const result = await api("/api/calculate", App.guide[dist.id].example.request);
      if (chart.isConnected) Charts.distribution(chart, result, "density");
    } catch (error) {
      chart.textContent = error.message;
    }
  },
};

/* ---------- Panduan Pembelajaran ---------- */
const Guide = {
  current: "binomial",

  open(id) {
    this.current = id;
    if (location.hash === "#panduan") this.render();
    else location.hash = "#panduan";
  },

  async render() {
    const dist = findDist(this.current);
    if (!dist) return;
    const lesson = App.guide[dist.id];
    $("#guideToc").replaceChildren(...App.meta.map((d) =>
      el("button", { type: "button", "aria-pressed": String(d.id === dist.id), onclick: () => this.open(d.id) }, d.name)));

    const solution = el("div", {}, "Menghitung penyelesaian...");
    const list = (items) => el("ul", {}, items.map((i) => el("li", {}, i)));
    const source = lesson.source.url
      ? el("a", { href: lesson.source.url, target: "_blank", rel: "noopener" }, lesson.source.text)
      : lesson.source.text;

    $("#guideBody").replaceChildren(
      el("h2", {}, `Distribusi ${dist.name}`),
      el("h3", {}, "Pengertian"), el("p", {}, lesson.definition),
      el("h3", {}, "Karakteristik"), list(lesson.traits),
      el("h3", {}, "Kegunaan"), el("p", {}, lesson.use),
      el("h3", {}, "Parameter"), list(dist.params.map((p) => p.label)),
      el("h3", {}, "Rumus"), el("p", { class: "formula" }, dist.formula),
      el("h3", {}, "Keterangan simbol"), list(lesson.symbols),
      el("h3", {}, "Contoh soal"), el("p", {}, lesson.example.question),
      el("h3", {}, "Penyelesaian"), solution,
      el("button", { type: "button", class: "btn", onclick: () => Calculator.open(lesson.example.request) }, "Coba di kalkulator"),
      el("h3", {}, "Penerapan sehari-hari"), el("p", {}, lesson.daily),
      el("h3", {}, "Sumber"), el("p", {}, source));

    try {
      const result = await api("/api/calculate", lesson.example.request);
      solution.replaceChildren(el("ol", { class: "notebook" }, result.steps.map((s) => el("li", {}, s))));
    } catch (error) {
      solution.textContent = error.message;
    }
  },
};
