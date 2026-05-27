// simulation.js
// Runs entirely in the browser, and also sends data to Flask if the server is running.

const SERVER = window.SIM_SERVER || 'http://127.0.0.1:5050/api/data';
const CLIENT_API_KEY = window.SIM_API_KEY || null;

function sleep(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }

function walk(val, min, max, step) {
  let next = val + (Math.random() * step * 2 - step);
  if (next < min) next = min + Math.abs(next - min) * 0.3;
  if (next > max) next = max - Math.abs(next - max) * 0.3;
  return parseFloat(next.toFixed(2));
}

window.simState = {
  speed: 60,
  temp: 45,
  accel: 0,
  tick: 0,
  running: false,
  interval: null,
  allData: [],
  alerts: [],
  packetCount: 0
};

function detectAnomaly(s, t, a) {
  if (a < -7) return ['crash', `CRASH DETECTED! Extreme deceleration: ${a.toFixed(1)} m/s²`];
  if (t > 90) return ['overheating', `OVERHEATING! Engine temp: ${t.toFixed(1)}°C`];
  if (a < -5 && s < 10) {
    return ['sudden_stop', `SUDDEN STOP! Speed: ${s.toFixed(1)} km/h | Accel: ${a.toFixed(1)} m/s²`];
  }
  return ['none', ''];
}

function generateReading() {
  const st = window.simState;
  st.tick++;

  st.speed = walk(st.speed, 0, 120, 5);
  st.temp = walk(st.temp, 20, 88, 2);
  st.accel = walk(st.accel, -4, 4, 1.5);

  if (st.tick % 60 === 0 && Math.random() > 0.6) {
    const type = ['crash', 'overheat', 'stop'][Math.floor(Math.random() * 3)];
    if (type === 'crash') {
      st.accel = -(7.5 + Math.random() * 2.5);
      st.speed = Math.random() * 25;
    }
    if (type === 'overheat') st.temp = 91 + Math.random() * 9;
    if (type === 'stop') {
      st.accel = -(5.5 + Math.random() * 2.5);
      st.speed = Math.random() * 8;
    }
  }

  const [anomalyType, anomalyMsg] = detectAnomaly(st.speed, st.temp, st.accel);
  const reading = {
    timestamp: new Date().toISOString(),
    speed: parseFloat(st.speed.toFixed(1)),
    temperature: parseFloat(st.temp.toFixed(1)),
    acceleration: parseFloat(st.accel.toFixed(2)),
    is_anomaly: anomalyType !== 'none',
    anomaly_type: anomalyType,
    anomaly_msg: anomalyMsg
  };

  st.packetCount++;
  st.allData.push(reading);
  if (reading.is_anomaly) st.alerts.push(reading);

  // Network impairment controls (client-side): use UI values if enabled
  const simulate = document.getElementById('simulate-network')?.checked;
  const loss = parseFloat(document.getElementById('loss-percent')?.value || 0) || 0;
  const extraMs = parseInt(document.getElementById('latency-ms')?.value || 0) || 0;

  // Decide whether to drop this packet
  if (simulate && Math.random() * 100 < loss) {
    // Dropped: still update UI but do not send to server
    return reading;
  }

  // If latency configured, delay the send to simulate network
  const doSend = async () => {
    if (extraMs > 0) await sleep(extraMs);
    const headers = { 'Content-Type': 'application/json' };
    if (CLIENT_API_KEY) headers['X-API-Key'] = CLIENT_API_KEY;
    fetch(SERVER, { method: 'POST', headers, body: JSON.stringify(reading) }).catch(() => {});
  };
  doSend();

  return reading;
}

function resetSimState() {
  Object.assign(window.simState, {
    speed: 60,
    temp: 45,
    accel: 0,
    tick: 0,
    running: false,
    allData: [],
    alerts: [],
    packetCount: 0
  });
}
