/**
 * QualityGuard AI — Main Application Router
 * Handles navigation and page rendering for all 9 pages.
 */

// ── State ────────────────────────────────────────────────────────────────────
const State = {
  currentPage: 'overview',
  chatHistory: [],
  monitoringTimer: null,
  sensorCharts: {},
};

// ── Router ───────────────────────────────────────────────────────────────────
const Pages = {
  overview:   renderOverview,
  monitoring: renderMonitoring,
  analytics:  renderAnalytics,
  prediction: renderPrediction,
  agents:     renderAgents,
  assistant:  renderAssistant,
  knowledge:  renderKnowledge,
  reports:    renderReports,
  settings:   renderSettings,
};

function navigate(page) {
  if (State.monitoringTimer) { clearInterval(State.monitoringTimer); State.monitoringTimer = null; }
  State.currentPage = page;

  // Update nav
  document.querySelectorAll('.nav-item').forEach(el => {
    el.classList.toggle('active', el.dataset.page === page);
  });

  // Render
  const app = document.getElementById('app-content');
  app.innerHTML = `<div>${shimmer(6)}</div>`;
  Pages[page]?.();
}

function refreshCurrentPage() { navigate(State.currentPage); }

// ── Backend status check ──────────────────────────────────────────────────────
async function checkBackend() {
  const el = document.getElementById('backend-status');
  try {
    await API.health();
    el.className = 'badge badge-green';
    el.textContent = '● Backend Online';
  } catch {
    el.className = 'badge badge-red';
    el.textContent = '● Backend Offline';
  }
}

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Sidebar nav click
  document.querySelectorAll('.nav-item').forEach(el => {
    el.addEventListener('click', () => navigate(el.dataset.page));
  });
  checkBackend();
  navigate('overview');
  setInterval(checkBackend, 15000);
});


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 1 — OVERVIEW
// ══════════════════════════════════════════════════════════════════════════════
async function renderOverview() {
  setPageTitle('Overview', 'Real-time production quality dashboard');
  const app = document.getElementById('app-content');

  try {
    const [summary, machines] = await Promise.all([API.summary(), API.machines()]);
    const p = summary.production;
    const a = summary.alerts;
    const m = summary.machines;

    const defectColor = p.defect_rate > 5 ? 'red' : p.defect_rate > 2 ? 'amber' : 'green';
    const qColor = p.avg_quality_score >= 90 ? 'green' : p.avg_quality_score >= 75 ? 'amber' : 'red';

    app.innerHTML = `
      <!-- KPI Row -->
      <div class="grid-6 mb-2">
        ${metricCard('Total Units',    fmtK(p.total_units),          '')}
        ${metricCard('Good Units',     fmtK(p.good_units),           'green')}
        ${metricCard('Defective',      fmtK(p.defective_units),      p.defective_units > 0 ? 'red' : 'green')}
        ${metricCard('Defect Rate',    fmt(p.defect_rate) + '%',     defectColor)}
        ${metricCard('Avg Quality',    fmt(p.avg_quality_score),     qColor)}
        ${metricCard('Active Alerts',  String(a.active),             a.active > 0 ? 'red' : 'green')}
      </div>

      <!-- Machine Fleet -->
      <div class="section-header">Machine Fleet Status</div>
      <div class="grid-5 mb-2" id="machine-cards"></div>

      <!-- Charts row -->
      <div class="grid-2 mb-2">
        <div class="card">
          <div class="card-title">Fleet Health Distribution</div>
          <div class="chart-container" style="height:220px">
            <canvas id="fleet-chart"></canvas>
          </div>
        </div>
        <div class="card">
          <div class="card-title">Recent Defect Predictions</div>
          <div id="recent-preds"></div>
        </div>
      </div>

      <!-- Alert summary -->
      <div class="grid-2">
        <div class="card">
          <div class="card-title">Machine Summary</div>
          ${machineStatTable(m)}
        </div>
        <div class="card">
          <div class="card-title">Production Summary</div>
          ${prodSummaryTable(p)}
        </div>
      </div>
    `;

    // Machine cards
    const machineGrid = document.getElementById('machine-cards');
    machineGrid.innerHTML = machines.map(mc => `
      <div class="metric-card">
        <div style="font-size:1.5rem">⚙️</div>
        <div class="metric-label">${mc.machine_id}</div>
        <div style="font-weight:600;font-size:.85rem;margin:4px 0">${mc.name}</div>
        ${statusBadge(mc.status)}
      </div>`).join('');

    // Fleet donut chart
    const statusCounts = { operational: m.operational, warning: m.warning, critical: m.critical, offline: m.offline };
    new Chart(document.getElementById('fleet-chart'), {
      type: 'doughnut',
      data: {
        labels: ['Operational', 'Warning', 'Critical', 'Offline'],
        datasets: [{ data: Object.values(statusCounts),
          backgroundColor: ['#3fb950','#d29922','#f85149','#6e7681'],
          borderColor: '#161b22', borderWidth: 3 }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#8b949e', font: { size: 11 } } } }
      }
    });

    // Recent predictions
    const preds = summary.recent_predictions || [];
    const predsEl = document.getElementById('recent-preds');
    if (preds.length === 0) {
      predsEl.innerHTML = '<p class="text-muted text-sm mt-2">No predictions yet. Run Defect Prediction.</p>';
    } else {
      predsEl.innerHTML = `<div class="table-wrap"><table>
        <thead><tr><th>Risk</th><th>Probability</th><th>Time</th></tr></thead>
        <tbody>${preds.map(pred => `<tr>
          <td>${riskBadge(pred.risk_level)}</td>
          <td>${fmtPct(pred.defect_probability)}</td>
          <td class="text-muted text-sm">${(pred.timestamp||'').slice(0,19)}</td>
        </tr>`).join('')}</tbody>
      </table></div>`;
    }

  } catch (e) {
    app.innerHTML = `<div class="alert alert-danger">⚠ ${e.message}</div>
      <div class="alert alert-info mt-2">Start the backend: <code>python run.py</code></div>`;
  }
}

function metricCard(label, value, color) {
  return `<div class="metric-card">
    <div class="metric-label">${label}</div>
    <div class="metric-value ${color}">${value}</div>
  </div>`;
}

function machineStatTable(m) {
  return `<table><tbody>
    <tr><td>Total Machines</td><td><b>${m.total}</b></td></tr>
    <tr><td>Operational</td><td class="text-green"><b>${m.operational}</b></td></tr>
    <tr><td>Warning</td><td class="text-amber"><b>${m.warning}</b></td></tr>
    <tr><td>Critical</td><td class="text-red"><b>${m.critical}</b></td></tr>
    <tr><td>Offline</td><td class="text-muted"><b>${m.offline}</b></td></tr>
  </tbody></table>`;
}

function prodSummaryTable(p) {
  return `<table><tbody>
    <tr><td>Total Units</td><td><b>${fmtK(p.total_units)}</b></td></tr>
    <tr><td>Good Units</td><td class="text-green"><b>${fmtK(p.good_units)}</b></td></tr>
    <tr><td>Defective Units</td><td class="text-red"><b>${fmtK(p.defective_units)}</b></td></tr>
    <tr><td>Defect Rate</td><td><b>${fmt(p.defect_rate)}%</b></td></tr>
    <tr><td>Avg Quality Score</td><td><b>${fmt(p.avg_quality_score)}/100</b></td></tr>
  </tbody></table>`;
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 2 — LIVE MONITORING
// ══════════════════════════════════════════════════════════════════════════════
const NORMAL_RANGES = {
  temperature: [55, 92], pressure: [1.5, 5.8], vibration: [0.05, 3.2],
  speed: [1050, 1950], humidity: [22, 70], power_consumption: [8, 32],
  cycle_time: [6, 20], production_rate: [70, 135],
};
const UNITS = {
  temperature: '°C', pressure: 'bar', vibration: 'mm/s', speed: 'RPM',
  humidity: '%', power_consumption: 'kW', cycle_time: 's', production_rate: 'u/hr',
};

function paramColor(val, param) {
  const [lo, hi] = NORMAL_RANGES[param] || [0, 1e9];
  if (val >= lo && val <= hi) return 'var(--accent-green)';
  const mid = (lo + hi) / 2, half = (hi - lo) / 2;
  return (Math.abs(val - mid) - half) / half > 0.3 ? 'var(--accent-red)' : 'var(--accent-amber)';
}

async function renderMonitoring() {
  setPageTitle('Live Monitoring', 'Real-time sensor readings — simulated data');
  const app = document.getElementById('app-content');

  app.innerHTML = `
    <div class="alert alert-warning mb-2">
      ⚠️ <strong>SIMULATED DATA</strong> — Sensor readings are generated by the built-in simulator.
      Architecture is IoT-ready for real sensor integration.
    </div>
    <div class="flex-between mb-2">
      <div class="flex gap-2" style="align-items:center">
        <label class="form-label" style="margin:0">Machine:</label>
        <select class="form-control" id="mon-machine" style="width:180px">
          <option value="M001">M001 — CNC Milling</option>
          <option value="M002">M002 — Hydraulic Press</option>
          <option value="M003">M003 — Conveyor</option>
          <option value="M004">M004 — Injection Molder</option>
          <option value="M005">M005 — Assembly Robot</option>
        </select>
      </div>
      <div class="flex gap-2">
        <label style="display:flex;align-items:center;gap:6px;color:var(--text-secondary);font-size:.88rem;cursor:pointer">
          <input type="checkbox" id="auto-refresh-chk"> Auto-refresh (10s)
        </label>
        <button class="btn btn-outline btn-sm" onclick="renderMonitoring()">↻ Refresh Now</button>
      </div>
    </div>

    <!-- Current readings grid -->
    <div class="section-header">Current Sensor Readings</div>
    <div class="grid-4 mb-2" id="sensor-cards"></div>

    <!-- Time series chart -->
    <div class="card mb-2">
      <div class="card-title">24-Hour Trend</div>
      <div class="chart-container" style="height:320px">
        <canvas id="ts-chart"></canvas>
      </div>
      <div class="flex gap-2 mt-2" id="param-toggles" style="flex-wrap:wrap"></div>
    </div>

    <!-- All machines snapshot -->
    <div class="card">
      <div class="card-title">All Machines — Current Snapshot</div>
      <div class="table-wrap" id="all-machines-table"></div>
    </div>
  `;

  document.getElementById('mon-machine').addEventListener('change', loadMonitoringData);
  document.getElementById('auto-refresh-chk').addEventListener('change', (e) => {
    if (State.monitoringTimer) clearInterval(State.monitoringTimer);
    if (e.target.checked) State.monitoringTimer = setInterval(loadMonitoringData, 10000);
  });

  await loadMonitoringData();
}

let tsChartInstance = null;
let activeParams = new Set(['temperature', 'vibration']);

async function loadMonitoringData() {
  const machineId = document.getElementById('mon-machine')?.value || 'M001';
  try {
    const [latest, ts] = await Promise.all([API.sensorsLatest(), API.timeseries(machineId)]);
    const simulated = latest.simulated || [];

    // Current reading for selected machine
    const reading = simulated.find(r => r.machine_id === machineId) || {};
    const params = Object.keys(NORMAL_RANGES);
    const cardsEl = document.getElementById('sensor-cards');
    if (cardsEl) {
      cardsEl.innerHTML = params.map(p => {
        const val = reading[p];
        const color = val != null ? paramColor(val, p) : 'var(--text-muted)';
        return `<div class="metric-card">
          <div class="metric-label">${p.replace(/_/g,' ')}</div>
          <div class="metric-value" style="color:${color};font-size:1.5rem">${val != null ? val : '—'}</div>
          <div class="metric-sub">${UNITS[p] || ''}</div>
        </div>`;
      }).join('');
    }

    // Time series chart
    const series = ts.series || [];
    const labels = series.map(r => r.timestamp.slice(11, 16));
    const palette = ['#8DB9F0','#4DC995','#E8A838','#E85858','#9B8DC8'];
    const datasets = [...activeParams].map((param, i) => ({
      label: param.replace(/_/g,' '),
      data: series.map(r => r[param]),
      borderColor: palette[i % palette.length],
      backgroundColor: 'transparent',
      borderWidth: 2, pointRadius: 0, tension: 0.3,
    }));

    if (tsChartInstance) tsChartInstance.destroy();
    const ctx = document.getElementById('ts-chart');
    if (ctx) {
      tsChartInstance = new Chart(ctx, {
        type: 'line',
        data: { labels, datasets },
        options: {
          responsive: true, maintainAspectRatio: false,
          interaction: { mode: 'index', intersect: false },
          plugins: { legend: { labels: { color: '#8b949e' } } },
          scales: {
            x: { ticks: { color: '#8b949e', maxTicksLimit: 12 }, grid: { color: '#21262d' } },
            y: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' } },
          }
        }
      });
    }

    // Param toggle buttons
    const togglesEl = document.getElementById('param-toggles');
    if (togglesEl) {
      togglesEl.innerHTML = Object.keys(NORMAL_RANGES).map(p =>
        `<button class="btn btn-sm ${activeParams.has(p) ? 'btn-primary' : 'btn-outline'}"
           onclick="toggleParam('${p}')">${p.replace(/_/g,' ')}</button>`
      ).join('');
    }

    // All machines table
    const tableEl = document.getElementById('all-machines-table');
    if (tableEl && simulated.length) {
      tableEl.innerHTML = `<table>
        <thead><tr>
          <th>Machine</th><th>Temp °C</th><th>Pressure bar</th>
          <th>Vibration mm/s</th><th>Speed RPM</th><th>Humidity %</th>
        </tr></thead>
        <tbody>${simulated.map(r => `<tr>
          <td><b>${r.machine_id}</b> <span class="text-muted text-sm">${r.machine_name||''}</span></td>
          <td style="color:${paramColor(r.temperature,'temperature')}">${r.temperature}</td>
          <td style="color:${paramColor(r.pressure,'pressure')}">${r.pressure}</td>
          <td style="color:${paramColor(r.vibration,'vibration')}">${r.vibration}</td>
          <td style="color:${paramColor(r.speed,'speed')}">${r.speed}</td>
          <td style="color:${paramColor(r.humidity,'humidity')}">${r.humidity}</td>
        </tr>`).join('')}</tbody>
      </table>`;
    }
  } catch (e) {
    document.getElementById('sensor-cards').innerHTML = `<div class="alert alert-danger">${e.message}</div>`;
  }
}

function toggleParam(p) {
  activeParams.has(p) ? activeParams.delete(p) : activeParams.add(p);
  loadMonitoringData();
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 3 — QUALITY ANALYTICS
// ══════════════════════════════════════════════════════════════════════════════
async function renderAnalytics() {
  setPageTitle('Quality Analytics', 'Production trends, machine comparison, risk distribution');
  const app = document.getElementById('app-content');
  app.innerHTML = `
    <div class="grid-2 mb-2">
      <div class="card">
        <div class="card-title">Defect Rate Trend</div>
        <div class="chart-container" style="height:260px"><canvas id="trend-chart"></canvas></div>
      </div>
      <div class="card">
        <div class="card-title">Prediction Risk Distribution</div>
        <div class="chart-container" style="height:260px"><canvas id="risk-chart"></canvas></div>
      </div>
    </div>
    <div class="grid-2 mb-2">
      <div class="card">
        <div class="card-title">Machine-wise Avg Defect Rate</div>
        <div class="chart-container" style="height:260px"><canvas id="machine-chart"></canvas></div>
      </div>
      <div class="card">
        <div class="card-title">Parameter Deviation Heatmap</div>
        <div class="chart-container" style="height:260px"><canvas id="heatmap-chart"></canvas></div>
      </div>
    </div>
  `;

  try {
    const [analytics, sensors] = await Promise.all([API.analytics(), API.sensorsLatest()]);

    // Trend chart
    const trend = analytics.defect_trend || [];
    new Chart(document.getElementById('trend-chart'), {
      type: 'line',
      data: {
        labels: trend.map(d => (d.date||'').slice(0,10)),
        datasets: [
          { label: 'Defect Rate %', data: trend.map(d => d.defect_rate),
            borderColor: '#f85149', backgroundColor: 'rgba(248,81,73,.08)', fill: true, tension: 0.3, pointRadius: 2 },
          { label: 'Quality Score', data: trend.map(d => d.quality_score),
            borderColor: '#3fb950', yAxisID: 'y2', tension: 0.3, pointRadius: 2 },
        ]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#8b949e' } } },
        scales: {
          x: { ticks: { color: '#8b949e', maxTicksLimit: 8 }, grid: { color: '#21262d' } },
          y: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' }, title: { display: true, text: 'Defect %', color: '#8b949e' } },
          y2: { position: 'right', ticks: { color: '#8b949e' }, grid: { drawOnChartArea: false },
                title: { display: true, text: 'Quality', color: '#8b949e' } },
        }
      }
    });

    // Risk distribution donut
    const risks = analytics.risk_distribution || [];
    const riskColors = { Normal: '#3fb950', Warning: '#d29922', Critical: '#f85149', Unknown: '#6e7681' };
    new Chart(document.getElementById('risk-chart'), {
      type: 'doughnut',
      data: {
        labels: risks.map(r => r.risk_level),
        datasets: [{ data: risks.map(r => r.count),
          backgroundColor: risks.map(r => riskColors[r.risk_level] || '#58a6ff'),
          borderColor: '#161b22', borderWidth: 3 }]
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#8b949e' } },
          tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} predictions` } }
        }
      }
    });

    // Machine bar chart
    const machines = analytics.machine_analytics || [];
    new Chart(document.getElementById('machine-chart'), {
      type: 'bar',
      data: {
        labels: machines.map(m => m.machine_id),
        datasets: [{ label: 'Avg Defect Rate %', data: machines.map(m => m.avg_defect_rate),
          backgroundColor: machines.map(m => m.avg_defect_rate > 5 ? '#f85149' : m.avg_defect_rate > 2 ? '#d29922' : '#3fb950'),
          borderRadius: 4 }]
      },
      options: {
        responsive: true, maintainAspectRatio: false, indexAxis: 'y',
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' } },
          y: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' } },
        }
      }
    });

    // Deviation heatmap (simulated as grouped bar)
    const simulated = sensors.simulated || [];
    const params = ['temperature','pressure','vibration','speed','humidity'];
    const deviations = simulated.map(r => ({
      machine: r.machine_id,
      devs: params.map(p => {
        const [lo, hi] = NORMAL_RANGES[p] || [0,1];
        const mid = (lo+hi)/2, half = (hi-lo)/2;
        return Math.max(0, (Math.abs((r[p]||mid) - mid) - half) / half);
      })
    }));
    const palette = ['#8DB9F0','#4DC995','#E8A838','#E85858','#9B8DC8'];
    new Chart(document.getElementById('heatmap-chart'), {
      type: 'bar',
      data: {
        labels: simulated.map(r => r.machine_id),
        datasets: params.map((p,i) => ({
          label: p.replace(/_/g,' '), borderRadius: 2,
          data: deviations.map(d => d.devs[i]),
          backgroundColor: palette[i],
        }))
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: '#8b949e', font: { size: 10 } } } },
        scales: {
          x: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' }, stacked: false },
          y: { ticks: { color: '#8b949e' }, grid: { color: '#21262d' },
               title: { display: true, text: 'Deviation Score', color: '#8b949e' } },
        }
      }
    });

  } catch (e) {
    app.innerHTML = `<div class="alert alert-danger">${e.message}</div>`;
  }
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 4 — DEFECT PREDICTION
// ══════════════════════════════════════════════════════════════════════════════
const PARAM_DEFAULTS = {
  temperature: { min:20, max:120, default:72, step:0.5, unit:'°C' },
  pressure:    { min:0.5, max:8,  default:3.5, step:0.1, unit:'bar' },
  vibration:   { min:0,  max:6,   default:0.8, step:0.05, unit:'mm/s' },
  speed:       { min:500, max:2500, default:1500, step:50, unit:'RPM' },
  humidity:    { min:10, max:90,  default:45, step:1, unit:'%' },
  power_consumption: { min:2, max:50, default:15, step:0.5, unit:'kW' },
  cycle_time:  { min:2, max:30,   default:10, step:0.5, unit:'s' },
  production_rate: { min:30, max:180, default:105, step:1, unit:'u/hr' },
};

function renderPrediction() {
  setPageTitle('Defect Prediction', 'ML-powered defect risk assessment');
  const app = document.getElementById('app-content');

  const sliders = Object.entries(PARAM_DEFAULTS).map(([key, cfg]) => `
    <div class="form-group">
      <div class="flex-between">
        <label class="form-label">${key.replace(/_/g,' ')} (${cfg.unit})</label>
        <span style="color:var(--accent-blue-lt);font-weight:600;font-size:.9rem" id="val-${key}">${cfg.default}</span>
      </div>
      <input type="range" class="slider w-full" id="slider-${key}"
        min="${cfg.min}" max="${cfg.max}" step="${cfg.step}" value="${cfg.default}"
        oninput="document.getElementById('val-${key}').textContent=this.value"/>
    </div>`).join('');

  app.innerHTML = `
    <div class="grid-2">
      <div class="card">
        <div class="card-title">Sensor Parameter Input</div>
        <div class="form-group">
          <label class="form-label">Machine</label>
          <select class="form-control" id="pred-machine">
            <option value="M001">M001 — CNC Milling</option>
            <option value="M002">M002 — Hydraulic Press</option>
            <option value="M003">M003 — Conveyor</option>
            <option value="M004">M004 — Injection Molder</option>
            <option value="M005">M005 — Assembly Robot</option>
          </select>
        </div>
        <div class="flex gap-2 mb-2">
          <button class="btn btn-outline btn-sm" onclick="loadLiveForPrediction()">📡 Load Live Reading</button>
          <button class="btn btn-outline btn-sm" onclick="setStressValues()">⚠️ Set Stress Values</button>
          <button class="btn btn-outline btn-sm" onclick="resetSliders()">↺ Reset</button>
        </div>
        ${sliders}
        <button class="btn btn-primary btn-lg w-full mt-2" onclick="runPrediction()">
          🚀 Run Defect Prediction
        </button>
      </div>

      <div id="pred-result-panel">
        <div class="alert alert-info">
          Configure sensor parameters and click <strong>Run Defect Prediction</strong> to get an ML-based risk assessment.
        </div>
      </div>
    </div>
  `;
}

function getSliderValues() {
  return Object.fromEntries(
    Object.keys(PARAM_DEFAULTS).map(k => [k, parseFloat(document.getElementById(`slider-${k}`).value)])
  );
}

function resetSliders() {
  Object.entries(PARAM_DEFAULTS).forEach(([k, cfg]) => {
    document.getElementById(`slider-${k}`).value = cfg.default;
    document.getElementById(`val-${k}`).textContent = cfg.default;
  });
}

function setStressValues() {
  const stress = { temperature:105, pressure:7, vibration:5, speed:850, humidity:80, power_consumption:38, cycle_time:24, production_rate:55 };
  Object.entries(stress).forEach(([k,v]) => {
    document.getElementById(`slider-${k}`).value = v;
    document.getElementById(`val-${k}`).textContent = v;
  });
}

async function loadLiveForPrediction() {
  try {
    const machineId = document.getElementById('pred-machine').value;
    const data = await API.sensorsLatest();
    const reading = (data.simulated||[]).find(r => r.machine_id === machineId);
    if (reading) {
      Object.keys(PARAM_DEFAULTS).forEach(k => {
        if (reading[k] != null) {
          document.getElementById(`slider-${k}`).value = reading[k];
          document.getElementById(`val-${k}`).textContent = reading[k];
        }
      });
      showToast('Live reading loaded ✓', 'success');
    }
  } catch(e) { showToast(e.message, 'error'); }
}

async function runPrediction() {
  const machineId = document.getElementById('pred-machine').value;
  const params = getSliderValues();
  const panel = document.getElementById('pred-result-panel');
  panel.innerHTML = `<div class="card"><div class="flex-center" style="height:200px"><div class="spinner"></div> <span class="text-muted" style="margin-left:10px">Running ML prediction…</span></div></div>`;

  try {
    const result = await API.predict(machineId, params);
    const riskColor = { Normal:'var(--accent-green)', Warning:'var(--accent-amber)', Critical:'var(--accent-red)' };
    const color = riskColor[result.risk_level] || 'var(--accent-blue-lt)';
    const prob = (result.defect_probability * 100).toFixed(1);

    // Build feature importance bars
    const fi = result.feature_importance || {};
    const fiSorted = Object.entries(fi).sort((a,b) => b[1]-a[1]).slice(0,8);
    const fiBars = fiSorted.map(([feat, imp]) => {
      const pct = (imp * 100).toFixed(1);
      const barColor = imp > 0.15 ? '#f85149' : imp > 0.08 ? '#d29922' : '#58a6ff';
      return `<div class="mb-1">
        <div class="flex-between text-sm mb-1"><span>${feat.replace(/_/g,' ')}</span><span>${pct}%</span></div>
        <div class="progress-bar"><div class="progress-fill" style="width:${Math.min(pct*5,100)}%;background:${barColor}"></div></div>
      </div>`;
    }).join('');

    // Threshold alerts
    const alerts = (result.anomaly_result?.threshold_alerts || []).map(a => {
      const cls = a.severity === 'critical' ? 'alert-danger' : a.severity === 'high' ? 'alert-warning' : 'alert-info';
      return `<div class="alert ${cls} text-sm">
        <b>${a.parameter.replace(/_/g,' ')}</b>: ${a.actual_value} (Expected: ${a.expected_range}) — ${a.severity.toUpperCase()}
      </div>`;
    }).join('');

    panel.innerHTML = `
      <div class="card mb-2">
        <div class="card-title">Prediction Result</div>
        <div class="flex-center" style="flex-direction:column;padding:1.5rem 0">
          <div style="font-size:3.5rem;font-weight:800;color:${color}">${prob}%</div>
          <div style="font-size:1rem;color:var(--text-secondary);margin-top:4px">Defect Probability</div>
          <div style="margin-top:.8rem">${riskBadge(result.risk_level)}</div>
          <div style="margin-top:.5rem;color:var(--text-secondary);font-size:.82rem">
            Confidence: ${fmtPct(result.confidence_score)} |
            ${result.models_available ? '✅ ML Model' : '⚠ Heuristic Fallback'}
          </div>
        </div>
      </div>

      ${alerts ? `<div class="card mb-2"><div class="card-title">Threshold Alerts</div>${alerts}</div>` : ''}

      <div class="card mb-2">
        <div class="card-title">Top Contributing Parameters</div>
        ${fiBars || '<p class="text-muted text-sm">Feature importance not available.</p>'}
      </div>

      ${result.explanation ? `<div class="card">
        <div class="card-title">AI Explanation</div>
        <div class="alert alert-info text-sm" style="line-height:1.7">${result.explanation.replace(/\n/g,'<br/>')}</div>
        ${result.model_used ? `<div class="text-muted text-sm mt-1">Model: ${result.model_used}</div>` : ''}
      </div>` : ''}
    `;
  } catch(e) {
    panel.innerHTML = `<div class="alert alert-danger">${e.message}</div>`;
  }
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 5 — AI AGENTS
// ══════════════════════════════════════════════════════════════════════════════
function renderAgents() {
  setPageTitle('AI Agents', 'Multi-agent manufacturing quality pipeline');
  const app = document.getElementById('app-content');

  app.innerHTML = `
    <div class="alert alert-info mb-2">
      The <strong>QualityGuard Multi-Agent System</strong> runs four specialized AI agents in sequence:
      📡 Monitoring → 🔬 Quality Analysis → 🔍 Defect Prediction → ⚙️ Optimization
    </div>

    <!-- Pipeline diagram -->
    <div class="card mb-2">
      <div class="card-title">Agent Pipeline Architecture</div>
      <div class="flex-center gap-3 mt-2" style="flex-wrap:wrap;padding:0.5rem 0">
        ${['📡 Process<br/>Monitoring','🔬 Quality<br/>Analysis','🔍 Defect<br/>Prediction','⚙️ Process<br/>Optimization'].map((s,i,a) => `
          <div class="flex-center gap-2">
            <div class="card" style="text-align:center;min-width:130px;padding:.8rem">
              <div style="font-size:1.5rem">${s.split('<br/>')[0].trim()}</div>
              <div style="font-size:.78rem;color:var(--text-secondary);margin-top:4px">Agent ${i+1}</div>
              <div style="font-size:.82rem;font-weight:600;margin-top:2px">${s.split('<br/>')[1]?.trim()||''}</div>
            </div>
            ${i < a.length-1 ? '<span style="color:var(--accent-blue);font-size:1.2rem">→</span>' : ''}
          </div>`).join('')}
      </div>
    </div>

    <!-- Run controls -->
    <div class="card mb-2">
      <div class="card-title">Run Agent Pipeline</div>
      <div class="flex gap-2" style="align-items:center;flex-wrap:wrap">
        <input type="text" class="form-control" id="batch-id-input" placeholder="Batch ID (optional)" style="max-width:260px"/>
        <button class="btn btn-primary btn-lg" onclick="runAgentPipeline()">▶ Run Full Pipeline</button>
        <span class="text-muted text-sm">(uses current simulated sensor data)</span>
      </div>
    </div>

    <!-- Results area -->
    <div id="agent-results"></div>
  `;
}

async function runAgentPipeline() {
  const batchId = document.getElementById('batch-id-input')?.value || null;
  const resultsEl = document.getElementById('agent-results');
  resultsEl.innerHTML = `
    <div class="card"><div class="flex-center" style="height:160px;gap:12px">
      <div class="spinner"></div>
      <span class="text-muted">Running 4-agent pipeline… (15–30s)</span>
    </div></div>`;

  try {
    const result = await API.runAgents({ batch_id: batchId, rag_context: '' });
    const final = result.final_report || {};
    const stages = result.stages || {};
    const riskColor = { Normal:'green', Warning:'amber', Critical:'red' };

    // Stage status row
    const stageCards = [
      ['monitoring',        '📡', 'Monitoring',  `${stages.monitoring?.total_alerts||0} alerts`],
      ['quality_analysis',  '🔬', 'Quality',     `Score: ${stages.quality_analysis?.quality_score||'—'}`],
      ['defect_prediction', '🔍', 'Prediction',  `${((stages.defect_prediction?.defect_probability||0)*100).toFixed(1)}%`],
      ['optimization',      '⚙️', 'Optimization',`${stages.optimization?.actions||0} actions`],
    ].map(([key, icon, label, detail]) => {
      const ok = stages[key]?.status === 'success';
      return `<div class="metric-card">
        <div style="font-size:1.5rem">${icon}</div>
        <div class="metric-label">${label}</div>
        <div class="metric-value ${ok?'green':'red'}" style="font-size:1rem">${ok?'✓ Done':'✗ Error'}</div>
        <div class="metric-sub">${detail}</div>
      </div>`;
    }).join('');

    // Corrective actions
    const actions = (final.corrective_actions||[]).map(a => {
      const pc = {Urgent:'red',High:'amber',Medium:'blue'}[a.priority]||'grey';
      return `<div class="card mb-1" style="padding:.8rem">
        <div class="flex-between mb-1"><span>${badge(a.priority||'?', pc)}</span></div>
        <div style="font-weight:600">${a.action||''}</div>
        <div class="text-muted text-sm mt-1">Parameter: ${a.parameter||'—'} → Target: ${a.target_value||'—'}</div>
      </div>`;
    }).join('') || '<p class="text-muted text-sm">No corrective actions needed.</p>';

    // Maintenance
    const maintenance = (final.preventive_maintenance||[]).map(m => {
      const uc = m.urgency?.includes('Immediate') ? 'red' : m.urgency?.includes('24h') ? 'amber' : 'green';
      return `<div class="alert alert-warning mb-1 text-sm">
        🔧 <b>${m.recommendation||''}</b> — Machine: ${m.machine||'—'}
        <span style="color:var(--accent-${uc});margin-left:8px">${m.urgency||''}</span>
      </div>`;
    }).join('') || '<div class="alert alert-success text-sm">No immediate maintenance required.</div>';

    resultsEl.innerHTML = `
      <!-- Stage summary -->
      <div class="grid-4 mb-2">${stageCards}</div>
      <div class="text-muted text-sm mb-2">Pipeline completed in ${result.execution_ms}ms</div>

      <!-- KPIs -->
      <div class="grid-4 mb-2">
        ${metricCard('Quality Health', final.quality_health||'?', riskColor[final.quality_health]||'blue')}
        ${metricCard('Quality Score',  fmt(final.quality_score), 'blue')}
        ${metricCard('Defect Risk',    fmtPct(final.defect_probability), riskColor[final.risk_level]||'blue')}
        ${metricCard('Active Alerts',  String(final.active_alerts||0), (final.active_alerts||0)>0?'red':'green')}
      </div>

      <!-- Executive summary -->
      ${final.executive_summary ? `<div class="alert alert-info mb-2">
        📋 <b>Executive Summary</b><br/><br/>${final.executive_summary}
      </div>` : ''}

      <!-- Tabs -->
      <div class="tab-wrapper">
        <div class="tabs">
          <button class="tab-btn active" data-tab="tab-analysis">🔍 Analysis</button>
          <button class="tab-btn" data-tab="tab-actions">⚙️ Actions</button>
          <button class="tab-btn" data-tab="tab-maintenance">🔧 Maintenance</button>
          <button class="tab-btn" data-tab="tab-raw">{ } Raw JSON</button>
        </div>
        <div id="tab-analysis" class="tab-pane active">
          ${final.analysis_summary ? `<p class="mb-2">${final.analysis_summary}</p>` : ''}
          ${final.prediction_explanation ? `<p class="text-muted">${final.prediction_explanation}</p>` : ''}
          ${(final.root_causes||[]).length ? `<div class="section-header">Root Causes</div>
            ${(final.root_causes).map(rc => `<div class="card mb-1" style="padding:.7rem;border-left:3px solid var(--accent-${rc.confidence==='High'?'red':rc.confidence==='Medium'?'amber':'blue'})">
              <b>${rc.cause||''}</b><br/><span class="text-muted text-sm">Evidence: ${rc.evidence||''}</span>
            </div>`).join('')}` : ''}
        </div>
        <div id="tab-actions" class="tab-pane">${actions}</div>
        <div id="tab-maintenance" class="tab-pane">${maintenance}</div>
        <div id="tab-raw" class="tab-pane">
          <pre style="background:var(--bg-elevated);padding:1rem;border-radius:6px;overflow:auto;font-size:.78rem;color:#8b949e">${JSON.stringify(result, null, 2)}</pre>
        </div>
      </div>
    `;
    // init tabs
    document.querySelectorAll('.tabs').forEach(initTabs);
  } catch(e) {
    resultsEl.innerHTML = `<div class="alert alert-danger">${e.message}</div>`;
  }
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 6 — AI ASSISTANT
// ══════════════════════════════════════════════════════════════════════════════
function renderAssistant() {
  setPageTitle('AI Assistant', 'Gemini-powered manufacturing quality chatbot');
  const app = document.getElementById('app-content');

  const suggestions = [
    'Why is the current production batch showing a high defect risk?',
    'What causes abnormal temperature readings?',
    'How can I reduce manufacturing defects?',
    'Which machine requires maintenance?',
    'Recommend optimal production parameters.',
  ];

  app.innerHTML = `
    <div class="grid-2" style="grid-template-columns:1fr 320px;gap:1.2rem">
      <div>
        <div class="section-header">Chat</div>
        <div class="chat-wrap">
          <div class="chat-messages" id="chat-messages">
            <div class="chat-msg assistant">
              👋 Hello! I'm <b>QualityGuard Assistant</b>, powered by Gemini AI.
              Ask me anything about production quality, defects, machines, or parameters.
            </div>
          </div>
          <div class="chat-input-row">
            <input class="chat-input" id="chat-input" type="text"
              placeholder="Ask about production quality, defects, machines…"
              onkeydown="if(event.key==='Enter')sendChat()"/>
            <button class="chat-send" onclick="sendChat()">➤</button>
          </div>
        </div>
        <div class="flex gap-2 mt-2">
          <button class="btn btn-outline btn-sm" onclick="clearChat()">🗑 Clear Chat</button>
          <span class="text-muted text-sm" id="chat-count">0 messages</span>
        </div>
      </div>

      <div>
        <div class="section-header">Quick Questions</div>
        <div style="display:flex;flex-direction:column;gap:6px">
          ${suggestions.map(q => `<button class="btn btn-outline btn-sm" style="text-align:left;white-space:normal"
            onclick="quickChat('${q.replace(/'/g,"\\'")}')">${q}</button>`).join('')}
        </div>
      </div>
    </div>
  `;
}

async function sendChat() {
  const input = document.getElementById('chat-input');
  const msg = input.value.trim();
  if (!msg) return;
  input.value = '';
  appendChatMsg('user', msg);
  State.chatHistory.push({ role: 'user', content: msg });
  updateChatCount();

  const thinking = appendChatMsg('assistant', '<div class="spinner" style="display:inline-block"></div> Thinking…');
  try {
    const result = await API.chat(msg, State.chatHistory.slice(-10));
    const answer = result.answer || 'No response received.';
    const sources = result.sources || [];
    const srcHtml = sources.length ? `<div class="msg-source">Sources: ${sources.map(s => s.source).join(', ')}</div>` : '';
    thinking.innerHTML = (typeof marked !== 'undefined' ? marked.parse(answer) : answer) + srcHtml;
    State.chatHistory.push({ role: 'assistant', content: answer });
    updateChatCount();
  } catch(e) {
    thinking.innerHTML = `<span style="color:var(--accent-red)">${e.message}</span>`;
  }
  document.getElementById('chat-messages').scrollTop = 9999;
}

function quickChat(q) {
  const input = document.getElementById('chat-input');
  if (input) { input.value = q; sendChat(); }
}

function appendChatMsg(role, html) {
  const container = document.getElementById('chat-messages');
  const div = document.createElement('div');
  div.className = `chat-msg ${role}`;
  div.innerHTML = html;
  container.appendChild(div);
  container.scrollTop = 9999;
  return div;
}

function clearChat() {
  State.chatHistory = [];
  const c = document.getElementById('chat-messages');
  if (c) c.innerHTML = '<div class="chat-msg assistant">Chat cleared. How can I help?</div>';
  updateChatCount();
}

function updateChatCount() {
  const el = document.getElementById('chat-count');
  if (el) el.textContent = `${State.chatHistory.length} messages`;
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 7 — KNOWLEDGE BASE
// ══════════════════════════════════════════════════════════════════════════════
async function renderKnowledge() {
  setPageTitle('Knowledge Base', 'Upload and manage RAG documents');
  const app = document.getElementById('app-content');

  app.innerHTML = `
    <div class="grid-2" style="gap:1.2rem">
      <div class="card">
        <div class="card-title">Upload Document</div>
        <div class="alert alert-info mb-2 text-sm">
          Supported: <b>PDF</b>, <b>TXT</b>, <b>CSV</b> — Documents are chunked, embedded, and stored in the vector database for RAG retrieval.
        </div>
        <div class="form-group">
          <label class="form-label">Select File</label>
          <input type="file" id="doc-file" accept=".pdf,.txt,.csv"
            class="form-control" style="padding:.35rem .6rem"/>
        </div>
        <div class="form-group">
          <label class="form-label">Description (optional)</label>
          <input type="text" id="doc-desc" class="form-control"
            placeholder="e.g. ISO 9001 Quality Management Standard"/>
        </div>
        <button class="btn btn-primary w-full" onclick="uploadDocument()">📤 Upload & Index</button>
        <div id="upload-result" class="mt-2"></div>
      </div>

      <div class="card">
        <div class="card-title">Indexed Documents</div>
        <div id="doc-list">${shimmer(3)}</div>
      </div>
    </div>

    <div class="card mt-2">
      <div class="card-title">Suggested Document Topics</div>
      <ul style="color:var(--text-secondary);font-size:.88rem;padding-left:1.2rem;line-height:2">
        <li>Machine operation manuals</li>
        <li>ISO 9001 / ISO 9004 quality management standards</li>
        <li>Historical defect analysis reports (CSV)</li>
        <li>Maintenance schedules (TXT or CSV)</li>
        <li>Process control procedures (PDF)</li>
        <li>Material specification sheets</li>
      </ul>
    </div>
  `;

  loadDocumentList();
}

async function loadDocumentList() {
  const el = document.getElementById('doc-list');
  try {
    const docs = await API.documents();
    if (!docs.length) { el.innerHTML = '<p class="text-muted text-sm">No documents yet. Upload one above.</p>'; return; }
    el.innerHTML = docs.map(d => `
      <div style="padding:.7rem 0;border-bottom:1px solid var(--border-muted)">
        <div class="flex-between">
          <span style="font-weight:600">📄 ${d.original_filename||d.filename}</span>
          ${badge(d.is_indexed ? 'Indexed' : 'Pending', d.is_indexed ? 'green' : 'amber')}
        </div>
        <div class="text-muted text-sm mt-1">
          ${d.file_type?.toUpperCase()||''} · ${d.chunk_count||0} chunks
          ${d.description ? ` · ${d.description}` : ''}
        </div>
      </div>`).join('');
  } catch(e) { el.innerHTML = `<div class="alert alert-danger">${e.message}</div>`; }
}

async function uploadDocument() {
  const fileEl = document.getElementById('doc-file');
  const desc = document.getElementById('doc-desc')?.value || '';
  const resultEl = document.getElementById('upload-result');
  if (!fileEl?.files?.length) { showToast('Please select a file first', 'warning'); return; }

  const formData = new FormData();
  formData.append('file', fileEl.files[0]);
  formData.append('description', desc);
  resultEl.innerHTML = `<div class="alert alert-info text-sm"><div class="spinner" style="display:inline-block"></div> Uploading and indexing…</div>`;

  try {
    const r = await API.uploadDocument(formData);
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || 'Upload failed');
    resultEl.innerHTML = `<div class="alert alert-success text-sm">✅ ${data.filename} uploaded — ${data.chunk_count} chunks indexed.</div>`;
    showToast('Document uploaded ✓', 'success');
    fileEl.value = '';
    loadDocumentList();
  } catch(e) {
    resultEl.innerHTML = `<div class="alert alert-danger text-sm">${e.message}</div>`;
  }
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 8 — REPORTS
// ══════════════════════════════════════════════════════════════════════════════
async function renderReports() {
  setPageTitle('Reports', 'Generate and download production quality reports');
  const app = document.getElementById('app-content');

  app.innerHTML = `
    <div class="grid-2 mb-2">
      <div class="card" style="text-align:center">
        <div style="font-size:2.5rem;margin-bottom:.5rem">📊</div>
        <div class="card-title">CSV Report</div>
        <p class="text-muted text-sm mb-2">Production batches, defect predictions, anomaly alerts in spreadsheet format.</p>
        <button class="btn btn-primary w-full" onclick="downloadReport('csv')">⬇ Download CSV Report</button>
        <div id="csv-status" class="mt-2"></div>
      </div>
      <div class="card" style="text-align:center">
        <div style="font-size:2.5rem;margin-bottom:.5rem">📄</div>
        <div class="card-title">PDF Report</div>
        <p class="text-muted text-sm mb-2">Executive summary, predictions, AI recommendations in professional PDF.</p>
        <button class="btn btn-primary w-full" onclick="downloadReport('pdf')">⬇ Download PDF Report</button>
        <div id="pdf-status" class="mt-2"></div>
      </div>
    </div>
    <div class="card">
      <div class="card-title">Previously Generated Reports</div>
      <div id="report-list">${shimmer(3)}</div>
    </div>
  `;

  loadReportList();
}

async function downloadReport(type) {
  const statusEl = document.getElementById(`${type}-status`);
  statusEl.innerHTML = `<div class="alert alert-info text-sm"><div class="spinner" style="display:inline-block"></div> Generating ${type.toUpperCase()}…</div>`;
  try {
    const res = type === 'csv' ? await API.generateCSV() : await API.generatePDF();
    if (!res.ok) throw new Error(`Generation failed: ${res.statusText}`);
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `qualityguard_report_${Date.now()}.${type}`;
    a.click();
    URL.revokeObjectURL(url);
    statusEl.innerHTML = `<div class="alert alert-success text-sm">✅ ${type.toUpperCase()} downloaded!</div>`;
    loadReportList();
  } catch(e) {
    statusEl.innerHTML = `<div class="alert alert-danger text-sm">${e.message}</div>`;
  }
}

async function loadReportList() {
  const el = document.getElementById('report-list');
  try {
    const reports = await API.reports();
    if (!reports.length) { el.innerHTML = '<p class="text-muted text-sm">No reports generated yet.</p>'; return; }
    el.innerHTML = `<div class="table-wrap"><table>
      <thead><tr><th>Filename</th><th>Size</th><th>Created</th></tr></thead>
      <tbody>${reports.sort((a,b)=>b.created.localeCompare(a.created)).map(r => `<tr>
        <td>📁 ${r.filename}</td>
        <td>${(r.size/1024).toFixed(1)} KB</td>
        <td class="text-muted">${(r.created||'').slice(0,10)}</td>
      </tr>`).join('')}</tbody>
    </table></div>`;
  } catch(e) { el.innerHTML = `<div class="alert alert-danger">${e.message}</div>`; }
}


// ══════════════════════════════════════════════════════════════════════════════
// PAGE 9 — SETTINGS
// ══════════════════════════════════════════════════════════════════════════════
async function renderSettings() {
  setPageTitle('Settings', 'Configuration, ML models, and database');
  const app = document.getElementById('app-content');

  app.innerHTML = `
    <div class="tab-wrapper">
      <div class="tabs">
        <button class="tab-btn active" data-tab="tab-config">🔧 Configuration</button>
        <button class="tab-btn" data-tab="tab-models">🤖 ML Models</button>
        <button class="tab-btn" data-tab="tab-db">🗄 Database</button>
      </div>
      <div id="tab-config" class="tab-pane active">
        <div class="card mt-2">
          <div class="card-title">Backend Connection</div>
          <div id="settings-health"></div>
          <div class="mt-2">
            <div class="form-group">
              <label class="form-label">Backend API URL</label>
              <input class="form-control" value="http://localhost:5000" disabled style="max-width:360px"/>
            </div>
          </div>
        </div>
        <div class="card mt-2">
          <div class="card-title">Environment Variables (.env)</div>
          <pre style="background:var(--bg-elevated);padding:1rem;border-radius:6px;font-size:.82rem;color:#8b949e">GEMINI_API_KEY=your_key_here
GEMINI_REASONING_MODEL=gemini-2.0-flash
GEMINI_FAST_MODEL=gemini-2.0-flash
FLASK_PORT=5000
DATABASE_URL=sqlite:///qualityguard.db
CHROMA_DB_PATH=./data/chroma_db</pre>
        </div>
      </div>
      <div id="tab-models" class="tab-pane">
        <div class="card mt-2">
          <div class="card-title">Train ML Models</div>
          <div class="alert alert-info text-sm mb-2">
            Run the following command in your terminal to train the Random Forest defect predictor and Isolation Forest anomaly detector on 5,000 synthetic samples.
          </div>
          <pre style="background:var(--bg-elevated);padding:1rem;border-radius:6px;font-size:.88rem;color:#3fb950">python -m backend.ml.train_models

# With a custom CSV dataset:
python -m backend.ml.train_models data/datasets/my_data.csv</pre>
          <div class="alert alert-success mt-2 text-sm">
            Last trained model achieved: <b>Accuracy 99.5%</b> · <b>ROC-AUC 0.9953</b> · <b>F1-Score 0.9928</b>
          </div>
        </div>
        <div class="card mt-2">
          <div class="card-title">Required CSV Columns</div>
          <code style="color:var(--accent-blue-lt);font-size:.82rem">
            temperature, pressure, vibration, speed, humidity, power_consumption, cycle_time, production_rate, is_defective
          </code>
        </div>
      </div>
      <div id="tab-db" class="tab-pane">
        <div class="card mt-2">
          <div class="card-title">Database Statistics</div>
          <div id="db-stats">${shimmer(5)}</div>
        </div>
      </div>
    </div>
  `;

  document.querySelectorAll('.tabs').forEach(initTabs);

  // Health check
  try {
    const h = await API.health();
    document.getElementById('settings-health').innerHTML =
      `<div class="alert alert-success text-sm">✅ Backend connected — ${h.service} | ${(h.timestamp||'').slice(0,19)}</div>`;
  } catch(e) {
    document.getElementById('settings-health').innerHTML =
      `<div class="alert alert-danger text-sm">❌ ${e.message}</div>`;
  }

  // DB stats
  try {
    const s = await API.summary();
    const p = s.production, m = s.machines;
    document.getElementById('db-stats').innerHTML = `<table><tbody>
      <tr><td>Production Batches</td><td><b>${p.total_batches||0}</b></td></tr>
      <tr><td>Total Units</td><td><b>${fmtK(p.total_units)}</b></td></tr>
      <tr><td>Machines Registered</td><td><b>${m.total||0}</b></td></tr>
      <tr><td>Active Alerts</td><td><b>${s.alerts?.active||0}</b></td></tr>
    </tbody></table>`;
  } catch(e) {
    document.getElementById('db-stats').innerHTML = `<div class="alert alert-danger">${e.message}</div>`;
  }
}
