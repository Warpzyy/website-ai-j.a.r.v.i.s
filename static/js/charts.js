/* charts.js: semua gambar Plotly ada di sini. */

const Charts = {
  colors: { base: "#9db4cf", pick: "#0f8b8d", line: "#12386b", area: "rgba(25,195,230,0.35)" },

  layout(xTitle, yTitle) {
    return {
      margin: { l: 56, r: 16, t: 16, b: 48 },
      paper_bgcolor: "#fff",
      plot_bgcolor: "#fff",
      font: { family: "Segoe UI, system-ui, sans-serif", size: 12, color: "#132238" },
      xaxis: { title: { text: xTitle }, gridcolor: "#e3eaf2", zeroline: false },
      yaxis: { title: { text: yTitle }, gridcolor: "#e3eaf2", rangemode: "tozero" },
      showlegend: false,
      bargap: 0.25,
    };
  },

  draw(node, traces, layout) {
    if (!window.Plotly) {
      node.textContent = "Grafik tidak bisa dimuat: library Plotly gagal diunduh. Periksa koneksi internet.";
      return;
    }
    Plotly.react(node, traces, layout, { responsive: true, displaylogo: false });
  },

  /* view: "density" (PMF/PDF) atau "cdf" */
  distribution(node, result, view) {
    const data = result.chart;
    const c = this.colors;

    if (data.type === "discrete") {
      const isCdf = view === "cdf";
      this.draw(node, [{
        type: "bar",
        x: data.x,
        y: isCdf ? data.cdf : data.pmf,
        marker: { color: data.selected.map((s) => (s ? c.pick : c.base)) },
        hovertemplate: isCdf ? "k = %{x}<br>P(X ≤ k) = %{y:.6f}<extra></extra>" : "k = %{x}<br>P(X = k) = %{y:.6f}<extra></extra>",
      }], this.layout("k", isCdf ? "P(X ≤ k)" : "P(X = k)"));
      return;
    }

    const y = view === "cdf" ? data.cdf : data.pdf;
    const [low, high] = data.region;
    const inside = data.x.map((x, i) => [x, y[i]]).filter(([x]) => x >= low && x <= high);
    this.draw(node, [
      { type: "scatter", mode: "lines", x: inside.map((p) => p[0]), y: inside.map((p) => p[1]),
        fill: "tozeroy", fillcolor: c.area, line: { width: 0 }, hoverinfo: "skip" },
      { type: "scatter", mode: "lines", x: data.x, y, line: { color: c.line, width: 2.5 },
        hovertemplate: view === "cdf" ? "x = %{x:.4f}<br>F(x) = %{y:.6f}<extra></extra>" : "x = %{x:.4f}<br>f(x) = %{y:.6f}<extra></extra>" },
    ], this.layout("x", view === "cdf" ? "F(x) = P(X ≤ x)" : "f(x)"));
  },

  simulation(node, sim, relative) {
    const layout = this.layout("nilai", "frekuensi relatif");
    layout.xaxis.type = "category";
    layout.xaxis.automargin = true;
    layout.xaxis.tickangle = -45;
    layout.xaxis.title.text = sim.axis_title;
    layout.yaxis.range = [0, 1.15 * Math.max(...sim.theory, ...sim.frames.at(-1).relative)];
    layout.showlegend = true;
    layout.legend = { orientation: "h", y: 1.15 };
    this.draw(node, [
      { type: "bar", name: "Empiris", x: sim.labels, y: relative, customdata: sim.ranges,
        hovertemplate: "%{customdata}<br>%{y:.4f}<extra>Empiris</extra>", marker: { color: this.colors.base } },
      { type: "scatter", mode: "lines+markers", name: "Teori", x: sim.labels, y: sim.theory, line: { color: this.colors.line } },
    ], layout);
  },

  convergence(node, sim, upTo) {
    const frames = sim.frames.slice(0, upTo + 1);
    const layout = this.layout("jumlah percobaan", sim.label);
    layout.xaxis.range = [0, sim.trials];
    layout.yaxis.range = [0, Math.min(1.05, Math.max(sim.theory_event * 2, sim.empirical_event * 1.5, 0.05))];
    this.draw(node, [
      { type: "scatter", mode: "lines", x: frames.map((f) => f.n), y: frames.map((f) => f.event), line: { color: this.colors.pick, width: 2 } },
      { type: "scatter", mode: "lines", x: [0, sim.trials], y: [sim.theory_event, sim.theory_event], line: { color: this.colors.line, dash: "dash" } },
    ], layout);
  },
};
