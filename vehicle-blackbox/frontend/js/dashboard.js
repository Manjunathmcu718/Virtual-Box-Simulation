// dashboard.js - controls, charts, gauges, table

const MAX = 60;
const CIRCUMFERENCE = 276.5;

const chartOpts = {
  responsive: true,
  maintainAspectRatio: true,
  animation: { duration: 0 },
  plugins: {
    legend: {
      labels: { color: '#94a3b8', boxWidth: 10, font: { size: 11 } }
    }
  },
  scales: {
    x: { ticks: { color: '#64748b', maxTicksLimit: 6 }, grid: { color: '#1e293b' } },
    y: { ticks: { color: '#64748b' }, grid: { color: '#1e293b' } }
  }
};

const chartST = new Chart(document.getElementById('chart-st').getContext('2d'), {
  type: 'line',
  data: {
    labels: [],
    datasets: [
      {
        label: 'Speed (km/h)',
        data: [],
        borderColor: '#00e5ff',
        backgroundColor: 'rgba(0,229,255,.07)',
        tension: 0.4,
        pointRadius: 0,
        fill: true
      },
      {
        label: 'Temp (°C)',
        data: [],
        borderColor: '#fbbf24',
        backgroundColor: 'rgba(251,191,36,.07)',
        tension: 0.4,
        pointRadius: 0,
        fill: true
      },
    ]
  },
  options: {
    ...chartOpts,
    scales: { ...chartOpts.scales, y: { ...chartOpts.scales.y, min: 0, max: 130 } }
  }
});

const chartA = new Chart(document.getElementById('chart-a').getContext('2d'), {
  type: 'line',
  data: {
    labels: [],
    datasets: [
      {
        label: 'Acceleration (m/s²)',
        data: [],
        borderColor: '#a855f7',
        backgroundColor: 'rgba(168,85,247,.07)',
        tension: 0.4,
        pointRadius: 0,
        fill: true
      }
    ]
  },
  options: {
    ...chartOpts,
    scales: { ...chartOpts.scales, y: { ...chartOpts.scales.y, min: -12, max: 12 } }
  }
});

function setArc(id, val, min, max) {
  const pct = Math.min(1, Math.max(0, (val - min) / (max - min)));
  document.getElementById(id).style.strokeDashoffset = CIRCUMFERENCE * (1 - pct);
}

function fmt(iso) {
  return new Date(iso).toLocaleTimeString('en-US', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  });
}

function updateUI(r) {
  document.getElementById('val-speed').textContent = r.speed.toFixed(1);
  document.getElementById('val-temp').textContent = r.temperature.toFixed(1);
  document.getElementById('val-accel').textContent = r.acceleration.toFixed(2);

  setArc('arc-speed', r.speed, 0, 120);
  setArc('arc-temp', r.temperature, 20, 100);
  setArc('arc-accel', r.acceleration + 10, 0, 20);

  document.getElementById('card-temp').classList.toggle('warning', r.temperature > 90);

  const st = window.simState;
  document.getElementById('stat-total').textContent = st.allData.length;
  document.getElementById('stat-anomalies').textContent = st.alerts.length;
  document.getElementById('packet-badge').textContent = `${st.packetCount} packets`;

  const alertBadge = document.getElementById('alert-badge');
  if (st.alerts.length > 0) {
    alertBadge.style.display = '';
    alertBadge.textContent = `${st.alerts.length} alerts`;
  }

  const label = fmt(r.timestamp);
  chartST.data.labels.push(label);
  chartST.data.datasets[0].data.push(r.speed);
  chartST.data.datasets[1].data.push(r.temperature);
  if (chartST.data.labels.length > MAX) {
    chartST.data.labels.shift();
    chartST.data.datasets.forEach((d) => d.data.shift());
  }
  chartST.update();

  chartA.data.labels.push(label);
  chartA.data.datasets[0].data.push(r.acceleration);
  if (chartA.data.labels.length > MAX) {
    chartA.data.labels.shift();
    chartA.data.datasets[0].data.shift();
  }
  chartA.update();

  addTableRow(r);
  if (r.is_anomaly) showAlert(r);
}

function addTableRow(r) {
  const tableBody = document.getElementById('table-body');
  const tr = document.createElement('tr');
  if (r.is_anomaly) tr.className = 'anomaly-row';

  const tagClass = { crash: 'crash', overheating: 'overheat', sudden_stop: 'stop' }[r.anomaly_type] || 'normal';
  const tagLabel = r.is_anomaly ? r.anomaly_type.replace('_', ' ') : 'normal';
  tr.innerHTML = `
    <td>${fmt(r.timestamp)}</td>
    <td>${r.speed.toFixed(1)} km/h</td>
    <td>${r.temperature.toFixed(1)}°C</td>
    <td>${r.acceleration.toFixed(2)}</td>
    <td><span class="tag ${tagClass}">${tagLabel}</span></td>
  `;
  tableBody.prepend(tr);

  const rows = tableBody.querySelectorAll('tr');
  if (rows.length > 25) rows[rows.length - 1].remove();
}

let simInterval = null;

function startSim() {
  if (simInterval) clearInterval(simInterval);
  window.simState.running = true;
  document.getElementById('btn-start').style.display = 'none';
  document.getElementById('btn-stop').style.display = '';
  document.getElementById('status-dot').className = 'status-dot running';
  document.getElementById('status-label').textContent = 'Transmitting';

  simInterval = setInterval(() => {
    if (!window.simState.running) return;
    const reading = generateReading();
    updateUI(reading);
  }, 1000);
}

function stopSim() {
  window.simState.running = false;
  clearInterval(simInterval);
  simInterval = null;
  document.getElementById('btn-start').style.display = '';
  document.getElementById('btn-stop').style.display = 'none';
  document.getElementById('status-dot').className = 'status-dot';
  document.getElementById('status-label').textContent = 'Idle';
}

function resetSim() {
  stopSim();
  resetSimState();
  clearData();

  ['val-speed', 'val-temp'].forEach((id) => {
    document.getElementById(id).textContent = '0.0';
  });
  document.getElementById('val-accel').textContent = '0.00';
  ['arc-speed', 'arc-temp', 'arc-accel'].forEach((id) => {
    document.getElementById(id).style.strokeDashoffset = CIRCUMFERENCE;
  });
  document.getElementById('stat-total').textContent = '0';
  document.getElementById('stat-anomalies').textContent = '0';
  document.getElementById('packet-badge').textContent = '0 packets';
  document.getElementById('alert-badge').style.display = 'none';
  document.getElementById('card-temp').classList.remove('warning');
}

function clearData() {
  [chartST, chartA].forEach((chart) => {
    chart.data.labels = [];
    chart.data.datasets.forEach((dataset) => {
      dataset.data = [];
    });
    chart.update();
  });
  document.getElementById('table-body').innerHTML = '';
  document.getElementById('alert-list').innerHTML =
    '<p class="empty-msg">No alerts yet. System nominal.</p>';
}

function exportCSV() {
  const data = window.simState.allData;
  if (!data.length) {
    alert('No data to export. Start the simulation first.');
    return;
  }

  const header = 'timestamp,speed,temperature,acceleration,is_anomaly,anomaly_type,anomaly_msg\n';
  const rows = data.map((r) =>
    `${r.timestamp},${r.speed},${r.temperature},${r.acceleration},${r.is_anomaly},${r.anomaly_type},"${String(r.anomaly_msg).replaceAll('"', '""')}"`
  ).join('\n');

  const blob = new Blob([header + rows], { type: 'text/csv' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `blackbox_${new Date().toISOString().slice(0, 10)}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
}
