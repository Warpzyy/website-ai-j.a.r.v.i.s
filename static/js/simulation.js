/* simulation.js: halaman Simulasi Distribusi beserta animasinya. */

const Simulation = {
  form: null,
  data: null,
  timer: null,
  loadedFrom: null, // hitungan kalkulator yang sudah disalin ke form ini

  init() {
    this.form = createForm("sim");
    $("#simForm").addEventListener("submit", (event) => {
      event.preventDefault();
      this.run();
    });
    $("#simForm").addEventListener("input", () => this.clear());
    $("#simAgain").addEventListener("click", () => this.run());
    $("#simReplay").addEventListener("click", () => this.play());

    // Saat halaman dibuka, pakai parameter dari kalkulator (jika ada yang baru)
    App.onShow.simulasi = () => {
      if (App.lastCalc && App.lastCalc !== this.loadedFrom) {
        this.loadedFrom = App.lastCalc;
        this.form.write(App.lastCalc);
        this.clear();
      }
    };
  },

  clear() {
    clearInterval(this.timer);
    $("#simResult").hidden = true;
    $("#simEmpty").hidden = false;
    showError($("#simError"), "");
  },

  async run() {
    const request = { ...this.form.read(), trials: $("#simTrials").value.trim() };
    const buttons = [$("#simForm button[type=submit]"), $("#simAgain")];
    showError($("#simError"), "");
    buttons.forEach((b) => (b.disabled = true));
    try {
      this.data = await api("/api/simulate", request);
      // Simulasi ini menjadi konteks AI; seed disimpan agar hasilnya sama persis
      const { trials, ...calculation } = request;
      App.lastCalc = this.loadedFrom = calculation;
      App.lastCalcLabel = `${this.data.name}: ${this.data.label} = ${num(this.data.theory_event)}`;
      App.lastSim = { ...request, seed: this.data.seed };
      this.render();
    } catch (error) {
      this.clear();
      showError($("#simError"), error.message);
    } finally {
      buttons.forEach((b) => (b.disabled = false));
    }
  },

  render() {
    const d = this.data;
    $("#simEmpty").hidden = true;
    $("#simResult").hidden = false;
    $("#simEmpiricalLabel").textContent = `${d.label} empiris`;
    $("#simTheory").textContent = d.theory_event.toFixed(4);
    $("#simSamples").textContent = d.first_samples.join(", ");

    const row = (cells) => el("tr", {}, cells.map((c) => el("td", {}, c)));
    $("#simSummary").replaceChildren(
      row([d.label, d.empirical_event.toFixed(6), d.theory_event.toFixed(6)]),
      row(["Rata-rata", num(d.empirical_mean, 4), num(d.theory_mean, 4)]),
      row(["Varians", num(d.empirical_variance, 4), num(d.theory_variance, 4)]),
      row(["Selisih peluang", d.difference.toFixed(6), "-"]));
    $("#simTable").replaceChildren(...d.table.map((t) =>
      row([t.label, String(t.frequency), t.relative.toFixed(4), t.theory.toFixed(4)])));
    this.play();
  },

  /* Animasi: tampilkan bingkai demi bingkai, seolah percobaan sedang berjalan */
  play() {
    clearInterval(this.timer);
    const d = this.data;
    let index = 0;
    const step = () => {
      const frame = d.frames[index];
      $("#simCount").textContent = `${frame.n} / ${d.trials}`;
      $("#simEmpirical").textContent = frame.event.toFixed(4);
      $("#simProgress").value = frame.n / d.trials;
      Charts.simulation($("#simChart"), d, frame.relative);
      Charts.convergence($("#simConverge"), d, index);
      index += 1;
      if (index >= d.frames.length) clearInterval(this.timer);
    };
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) index = d.frames.length - 1;
    step();
    if (index < d.frames.length) this.timer = setInterval(step, 100);
  },
};
