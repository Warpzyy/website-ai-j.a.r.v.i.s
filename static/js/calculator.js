/* calculator.js: halaman Kalkulator Probabilitas. */

const Calculator = {
  form: null,
  result: null,
  view: "density",

  init() {
    this.form = createForm("calc");
    $("#calcForm").addEventListener("submit", (event) => {
      event.preventDefault();
      this.run();
    });
    // Kalau input diubah, hasil lama disembunyikan supaya tidak menyesatkan
    $("#calcForm").addEventListener("input", () => this.clear());
    document.querySelectorAll(".switch button").forEach((button) =>
      button.addEventListener("click", () => this.setView(button.dataset.view)));
  },

  clear() {
    $("#calcResult").hidden = true;
    $("#calcEmpty").hidden = false;
    showError($("#calcError"), "");
  },

  /* Dipanggil dari halaman lain: isi form lalu langsung hitung */
  open(request) {
    this.form.write(request);
    location.hash = "#kalkulator";
    this.run();
  },

  async run() {
    const request = this.form.read();
    const button = $("#calcForm button[type=submit]");
    showError($("#calcError"), "");
    button.disabled = true;
    try {
      this.result = await api("/api/calculate", request);
      App.lastCalc = request;
      App.lastCalcLabel = `${this.result.name}: ${this.result.label} = ${this.result.probability_text}`;
      App.lastSim = null; // simulasi lama milik hitungan lama
      this.render();
    } catch (error) {
      this.clear();
      showError($("#calcError"), error.message);
    } finally {
      button.disabled = false;
    }
  },

  render() {
    const r = this.result;
    $("#calcEmpty").hidden = true;
    $("#calcResult").hidden = false;
    $("#resLabel").textContent = r.label;
    $("#resValue").textContent = r.probability_text;
    $("#resPercent").textContent = `= ${r.percent_text}%`;

    const names = { mean: "Mean", variance: "Varians", std: "Standar deviasi", mode: "Modus" };
    $("#resStats").replaceChildren(...Object.entries(r.stats).map(([key, value]) =>
      el("div", {}, el("dt", {}, names[key]), el("dd", {}, value))));

    $("#resFormula").textContent = r.formula;
    $("#resSubstitution").textContent = r.substitution;
    $("#resDensity").hidden = !r.density;
    $("#resDensity").textContent = r.density ? `${r.density.text} = ${r.density.value}` : "";
    $("#resSteps").replaceChildren(...r.steps.map((s) => el("li", {}, s)));
    $("#resNotes").replaceChildren(...r.notes.map((n) => el("li", {}, n)));
    $("#resInterpretation").textContent = r.interpretation;
    $("#resConclusion").textContent = r.conclusion;
    $("#btnDensity").textContent = r.kind === "diskrit" ? "PMF" : "PDF";
    this.setView("density");
  },

  setView(view) {
    this.view = view;
    document.querySelectorAll(".switch button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === view)));
    if (this.result) Charts.distribution($("#calcChart"), this.result, view);
  },
};
