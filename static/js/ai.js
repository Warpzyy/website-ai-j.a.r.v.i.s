/* ai.js: halaman AI Statistical Assistant, lalu menyalakan seluruh aplikasi. */

const Assistant = {
  init() {
    document.querySelectorAll("#aiTasks button").forEach((button) =>
      button.addEventListener("click", () => this.send(button.dataset.task, button.textContent)));
    $("#aiForm").addEventListener("submit", (event) => {
      event.preventDefault();
      const question = $("#aiQuestion").value.trim();
      if (question) this.send("ask", question);
    });
    App.onShow.ai = () => this.refresh();
  },

  refresh() {
    $("#aiContext").textContent = App.lastCalc ? App.lastCalcLabel : "Belum ada perhitungan";
    $("#aiSimContext").textContent = App.lastSim ? `${App.lastSim.trials} percobaan` : "Belum ada simulasi";
    const status = $("#aiStatus");
    status.textContent = "API key Gemini belum dikonfigurasi, jadi AI belum bisa menjawab. Fitur lain tetap berfungsi.";
    status.hidden = App.aiReady;
  },

  setBusy(busy) {
    document.querySelectorAll("#aiTasks button, #aiForm button").forEach((b) => (b.disabled = busy));
  },

  async send(task, title) {
    const answer = el("div", { class: "entry-a" });
    $("#aiLog").append(el("div", { class: "entry" }, el("div", { class: "entry-q" }, `> ${title}`), answer));

    if (!App.lastCalc) {
      answer.classList.add("is-error");
      answer.textContent = "Lakukan perhitungan dulu di menu Kalkulator Probabilitas.";
      return;
    }
    answer.textContent = "J.A.R.V.I.S sedang menulis...";
    this.setBusy(true);
    try {
      const data = await api("/api/ai", {
        task,
        question: task === "ask" ? title : "",
        calculation: App.lastCalc,
        simulation: App.lastSim,
      });
      this.renderText(answer, data.text);
      if (task === "ask") $("#aiQuestion").value = "";
    } catch (error) {
      answer.classList.add("is-error");
      answer.textContent = error.message;
    } finally {
      this.setBusy(false);
    }
  },

  /* Ubah teks bergaya Markdown sederhana menjadi elemen HTML yang aman */
  renderText(node, text) {
    const bold = (line) => line.split("**").map((part, i) => (i % 2 ? el("strong", {}, part) : part));
    node.replaceChildren(...text.split("\n").filter((l) => l.trim()).map((line) => {
      const heading = line.match(/^#{1,6}\s+(.*)/);
      if (heading) return el("h3", {}, bold(heading[1]));
      return el("p", {}, bold(line.replace(/^\s*[*-]\s+/, "• ")));
    }));
  },
};

/* ---------- Mulai aplikasi ---------- */
(async function start() {
  $("#railToggle").addEventListener("click", () => {
    const open = $(".rail").classList.toggle("is-open");
    $("#railToggle").setAttribute("aria-expanded", String(open));
  });

  try {
    const meta = await api("/api/meta");
    App.meta = meta.distributions;
    App.guide = meta.guide;
    App.aiReady = meta.ai_ready;
  } catch (error) {
    showError($("#globalError"), error.message);
    showView();
    return;
  }

  Calculator.init();
  Simulation.init();
  Assistant.init();
  App.onShow.diskrit = () => Catalog.render("diskrit");
  App.onShow.kontinu = () => Catalog.render("kontinu");
  App.onShow.panduan = () => Guide.render();
  renderDashboard();

  document.querySelectorAll("[data-go]").forEach((button) =>
    button.addEventListener("click", () => (location.hash = `#${button.dataset.go}`)));
  window.addEventListener("hashchange", showView);
  showView();

  // Grafik utama dashboard: kurva normal baku dari backend
  try {
    const hero = await api("/api/calculate", {
      distribution: "normal", params: { mu: 0, sigma: 1 }, mode: "between", query: { x1: -1, x2: 1 },
    });
    Charts.distribution($("#heroChart"), hero, "density");
  } catch (error) {
    $("#heroChart").textContent = error.message;
  }
})();
