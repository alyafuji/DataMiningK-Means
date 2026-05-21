/**
 * FoodSec Jateng — charts.js
 * Semua fungsi inisialisasi Chart.js untuk halaman dashboard,
 * clustering, hasil, dan scatter plot.
 */

/* ──────────────────────────────────────────────────────
   HELPER: warna dengan transparansi
   ────────────────────────────────────────────────────── */
function hexAlpha(hex, alpha) {
  const r = parseInt(hex.slice(1,3),16);
  const g = parseInt(hex.slice(3,5),16);
  const b = parseInt(hex.slice(5,7),16);
  return `rgba(${r},${g},${b},${alpha})`;
}

/* ──────────────────────────────────────────────────────
   DASHBOARD: Bar chart indikator + Pie distribusi klaster
   ────────────────────────────────────────────────────── */
function initDashboardCharts(clusterAvg, clusterDist) {
  if (!clusterAvg || clusterAvg.length === 0) return;

  const labels   = clusterAvg.map(c => c.kategori);
  const colors   = clusterAvg.map(c => c.color);
  const colorsBg = clusterAvg.map(c => hexAlpha(c.color, 0.15));

  /* Bar Chart — rata-rata indikator */
  const barCtx = document.getElementById('indikatorChart');
  if (barCtx) {
    new Chart(barCtx, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'PoU (%)',
            data: clusterAvg.map(c => c.avg_pou),
            backgroundColor: hexAlpha('#3b82f6', 0.75),
            borderColor: '#3b82f6',
            borderWidth: 1.5,
            borderRadius: 5,
          },
          {
            label: 'Stunting (%)',
            data: clusterAvg.map(c => c.avg_stunting),
            backgroundColor: hexAlpha('#ef4444', 0.75),
            borderColor: '#ef4444',
            borderWidth: 1.5,
            borderRadius: 5,
          },
          {
            label: 'Pengeluaran Mkn (%)',
            data: clusterAvg.map(c => c.avg_pengeluaran),
            backgroundColor: hexAlpha('#eab308', 0.75),
            borderColor: '#eab308',
            borderWidth: 1.5,
            borderRadius: 5,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', labels: { font: { family: 'Plus Jakarta Sans', size: 12 }, boxWidth: 12, padding: 14 } },
          tooltip: { mode: 'index', intersect: false },
        },
        scales: {
          x: { grid: { display: false }, ticks: { font: { family: 'Plus Jakarta Sans', size: 12 } } },
          y: { grid: { color: '#f1f5f9' }, ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } }, beginAtZero: true },
        },
      },
    });
  }

  /* Pie Chart — distribusi klaster */
  const pieCtx = document.getElementById('pieChart');
  if (pieCtx) {
    const distLabels = Object.keys(clusterDist);
    const distValues = Object.values(clusterDist);
    const pieColors  = clusterAvg.map(c => c.color);

    new Chart(pieCtx, {
      type: 'doughnut',
      data: {
        labels: distLabels,
        datasets: [{
          data: distValues,
          backgroundColor: pieColors.map(c => hexAlpha(c, 0.85)),
          borderColor: pieColors,
          borderWidth: 2,
          hoverOffset: 8,
        }],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '60%',
        plugins: {
          legend: {
            position: 'right',
            labels: { font: { family: 'Plus Jakarta Sans', size: 12 }, boxWidth: 12, padding: 12 },
          },
          tooltip: {
            callbacks: {
              label: ctx => ` ${ctx.label}: ${ctx.parsed} wilayah`,
            },
          },
        },
      },
    });
  }
}

/* ──────────────────────────────────────────────────────
   CLUSTERING: Elbow Method chart
   ────────────────────────────────────────────────────── */
function initElbowChart(elbowData) {
  const ctx = document.getElementById('elbowChart');
  if (!ctx || !elbowData || elbowData.length === 0) return;

  new Chart(ctx, {
    type: 'line',
    data: {
      labels: elbowData.map(d => `k=${d.k}`),
      datasets: [{
        label: 'Inertia (WCSS)',
        data: elbowData.map(d => d.inertia),
        borderColor: '#3b82f6',
        backgroundColor: hexAlpha('#3b82f6', 0.08),
        borderWidth: 2.5,
        pointBackgroundColor: '#3b82f6',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 6,
        pointHoverRadius: 8,
        fill: true,
        tension: 0.35,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` Inertia: ${ctx.parsed.y.toFixed(4)}`,
          },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { family: 'Plus Jakarta Sans', size: 12 } } },
        y: { grid: { color: '#f1f5f9' }, ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } } },
      },
    },
  });
}

/* ──────────────────────────────────────────────────────
   CLUSTERING: PBW Score chart
   ────────────────────────────────────────────────────── */
function initPbwChart(pbwData) {
  const ctx = document.getElementById('pbwChart');
  if (!ctx || !pbwData || pbwData.length === 0) return;

  const maxPbw = Math.max(...pbwData.map(d => d.pbw_score));
  const bgColors = pbwData.map(d =>
    d.pbw_score === maxPbw ? hexAlpha('#22c55e', 0.8) : hexAlpha('#94a3b8', 0.5)
  );
  const borderColors = pbwData.map(d =>
    d.pbw_score === maxPbw ? '#16a34a' : '#94a3b8'
  );

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: pbwData.map(d => `k=${d.k}`),
      datasets: [{
        label: 'PBW Score',
        data: pbwData.map(d => d.pbw_score),
        backgroundColor: bgColors,
        borderColor: borderColors,
        borderWidth: 1.5,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` PBW: ${ctx.parsed.y.toFixed(6)}`,
            afterLabel: ctx => ctx.parsed.y === maxPbw ? ' ★ Optimal' : '',
          },
        },
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { family: 'Plus Jakarta Sans', size: 12 } } },
        y: {
          grid: { color: '#f1f5f9' },
          ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } },
          beginAtZero: true,
          max: 1,
        },
      },
    },
  });
}

/* ──────────────────────────────────────────────────────
   HASIL: PCA Scatter Plot
   ────────────────────────────────────────────────────── */
function initScatterChart(scatterData, clusterColors) {
  const ctx = document.getElementById('scatterChart');
  if (!ctx || !scatterData || scatterData.length === 0) return;

  /* Kelompokkan per label klaster */
  const groups = {};
  scatterData.forEach(d => {
    if (!groups[d.label]) groups[d.label] = { label: d.kategori, color: d.color, data: [] };
    groups[d.label].data.push({ x: d.x, y: d.y, nama: d.nama });
  });

  const datasets = Object.values(groups).map(g => ({
    label: g.label,
    data: g.data,
    backgroundColor: hexAlpha(g.color, 0.75),
    borderColor: g.color,
    borderWidth: 1.5,
    pointRadius: 7,
    pointHoverRadius: 9,
  }));

  new Chart(ctx, {
    type: 'scatter',
    data: { datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
          labels: { font: { family: 'Plus Jakarta Sans', size: 12 }, boxWidth: 12, padding: 12 },
        },
        tooltip: {
          callbacks: {
            label: ctx => {
              const point = ctx.raw;
              return ` ${point.nama} (${ctx.parsed.x.toFixed(3)}, ${ctx.parsed.y.toFixed(3)})`;
            },
          },
        },
      },
      scales: {
        x: {
          title: { display: true, text: 'PCA Komponen 1', font: { family: 'Plus Jakarta Sans', size: 12 } },
          grid: { color: '#f1f5f9' },
          ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } },
        },
        y: {
          title: { display: true, text: 'PCA Komponen 2', font: { family: 'Plus Jakarta Sans', size: 12 } },
          grid: { color: '#f1f5f9' },
          ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } },
        },
      },
    },
  });
}

/* ──────────────────────────────────────────────────────
   HASIL: Radar / Bar chart rata-rata indikator per klaster
   ────────────────────────────────────────────────────── */
function initRadarChart(clusterSummary, clusterColors) {
  const ctx = document.getElementById('radarChart');
  if (!ctx || !clusterSummary || clusterSummary.length === 0) return;

  const labels = clusterSummary.map(c => c.kategori);
  const colors = clusterSummary.map(c => clusterColors[c.cluster_label] || '#94a3b8');

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label: 'PoU (%)',
          data: clusterSummary.map(c => c.avg_pou),
          backgroundColor: hexAlpha('#3b82f6', 0.7),
          borderColor: '#3b82f6', borderWidth: 1.5, borderRadius: 4,
        },
        {
          label: 'Stunting (%)',
          data: clusterSummary.map(c => c.avg_stunting),
          backgroundColor: hexAlpha('#ef4444', 0.7),
          borderColor: '#ef4444', borderWidth: 1.5, borderRadius: 4,
        },
        {
          label: 'Pengeluaran (%)',
          data: clusterSummary.map(c => c.avg_pengeluaran),
          backgroundColor: hexAlpha('#eab308', 0.7),
          borderColor: '#eab308', borderWidth: 1.5, borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
          labels: { font: { family: 'Plus Jakarta Sans', size: 11 }, boxWidth: 10, padding: 10 },
        },
        tooltip: { mode: 'index', intersect: false },
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } } },
        y: { grid: { color: '#f1f5f9' }, ticks: { font: { family: 'Plus Jakarta Sans', size: 11 } }, beginAtZero: true },
      },
    },
  });
}
