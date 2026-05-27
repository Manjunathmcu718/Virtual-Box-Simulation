// networking.js — handshake UI and congestion control demo

function switchTab(name, btn) {
  document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b  => b.classList.remove('active'));
  const pane = document.getElementById('tab-' + name);
  if (pane) pane.classList.add('active');
  if (btn) btn.classList.add('active');
}

function toggleHS(el) {
  const wasActive = el.classList.contains('active');
  document.querySelectorAll('.hs-step').forEach(s => s.classList.remove('active'));
  if (!wasActive) el.classList.add('active');
}

// Congestion control demo
let ccInterval = null;
let ccChart = null;

function startCongestionDemo() {
  const loss = parseFloat(document.getElementById('cc-loss').value) || 0;
  const rtt = parseInt(document.getElementById('cc-rtt').value) || 200;

  // Setup chart
  const ctx = document.getElementById('chart-cwnd').getContext('2d');
  if (ccChart) ccChart.destroy();
  ccChart = new Chart(ctx, {
    type: 'line',
    data: { labels: [], datasets: [{ label: 'cwnd (MSS)', data: [], borderColor: '#00e5ff', fill: false }] },
    options: { animation:{duration:0}, scales:{x:{ticks:{color:'#64748b'}}, y:{ticks:{color:'#64748b'}}} }
  });

  let cwnd = 1; // start with 1 MSS
  let ssthresh = 1000;
  let time = 0;

  document.getElementById('cc-start').style.display = 'none';
  document.getElementById('cc-stop').style.display = '';

  ccInterval = setInterval(() => {
    time += 1;

    // simulate packet loss event with probability = loss%
    const lost = Math.random() * 100 < loss;
    if (lost) {
      // multiplicative decrease
      ssthresh = Math.max(1, Math.floor(cwnd / 2));
      cwnd = Math.max(1, Math.floor(cwnd / 2));
    } else {
      // if below ssthresh => slow start (exponential)
      if (cwnd < ssthresh) cwnd *= 2; else cwnd += 1; // additive increase
    }

    // cap cwnd to a reasonable value for charting
    cwnd = Math.min(cwnd, 512);

    // push to chart
    ccChart.data.labels.push(time.toString());
    ccChart.data.datasets[0].data.push(cwnd);
    if (ccChart.data.labels.length > 60) { ccChart.data.labels.shift(); ccChart.data.datasets[0].data.shift(); }
    ccChart.update();

  }, Math.max(50, rtt));
}

function stopCongestionDemo() {
  if (ccInterval) clearInterval(ccInterval);
  ccInterval = null;
  document.getElementById('cc-start').style.display = '';
  document.getElementById('cc-stop').style.display = 'none';
}

// BDP / Throughput Calculator
function computeBDP() {
  const rtt = parseFloat(document.getElementById('bdp-rtt').value) || 100;
  const bw = parseFloat(document.getElementById('bdp-bw').value) || 100;
  const mss = parseInt(document.getElementById('bdp-mss').value) || 1460;
  const loss = parseFloat(document.getElementById('bdp-loss').value) || 1;

  // BDP = bandwidth (bytes/s) × RTT (s)
  const bwBytesPerSec = (bw * 1_000_000) / 8; // convert Mbps to bytes/sec
  const rttSec = rtt / 1000;
  const bdp = bwBytesPerSec * rttSec;
  const bdpMSS = Math.ceil(bdp / mss);

  // Max throughput = BDP / RTT
  const maxTput = bw;

  // Practical throughput (Mathis formula approximation): tput ≈ bandwidth * sqrt(1 / (p * RTT))
  // where p is packet loss rate
  const p = loss / 100;
  const practTput = p > 0 ? bw * Math.sqrt(1 / (p * rtt / 1000)) : bw;

  document.getElementById('bdp-value').textContent = bdp.toFixed(0);
  document.getElementById('max-tput').textContent = maxTput.toFixed(2);
  document.getElementById('pract-tput').textContent = Math.min(practTput, bw).toFixed(2);
  document.getElementById('opt-cwnd').textContent = bdpMSS.toString();
  document.getElementById('bdp-result').style.display = '';
}

// TCP Retransmission Visualization
let rexmitInterval = null;
let rexmitRunning = false;

function startRetransmitDemo() {
  const initSeq = parseInt(document.getElementById('rexmit-seq').value) || 1000;
  const window = parseInt(document.getElementById('rexmit-window').value) || 4;
  const lossPkt = parseInt(document.getElementById('rexmit-loss-pkt').value) || 3;

  const log = document.getElementById('rexmit-log');
  log.innerHTML = '';

  let senderSeq = initSeq;
  let senderUnackedSeq = initSeq;
  let receiverSeq = initSeq;
  let pktSent = 0;
  let timeout = false;

  document.getElementById('rexmit-start').style.display = 'none';
  document.getElementById('rexmit-stop').style.display = '';
  rexmitRunning = true;

  const logLine = (msg, color = 'var(--text)') => {
    const line = document.createElement('div');
    line.style.color = color;
    line.textContent = msg;
    log.appendChild(line);
    log.scrollTop = log.scrollHeight;
  };

  logLine(`[INIT] Sender Seq=${initSeq}, Receiver ready, Window=${window} MSS`, 'var(--cyan)');
  logLine('');

  rexmitInterval = setInterval(() => {
    if (!rexmitRunning) return;

    // Send up to 'window' packets if no timeout
    if (!timeout && senderSeq < senderUnackedSeq + window * 1460) {
      pktSent++;
      const seq = senderSeq;
      senderSeq += 1460;

      // Check if this packet should be lost
      if (pktSent === lossPkt) {
        logLine(`[SEND] Pkt #${pktSent} Seq=${seq} (LOST)`, 'var(--red)');
        timeout = true;
        setTimeout(() => {
          logLine(`[TIMEOUT] Retransmitting Pkt #${pktSent} Seq=${seq}`, 'var(--amber)');
          timeout = false;
          receiverSeq = seq + 1460;
        }, 800);
      } else {
        logLine(`[SEND] Pkt #${pktSent} Seq=${seq}`, 'var(--green)');
        receiverSeq = seq + 1460;
        setTimeout(() => {
          logLine(`[ACK] Receiver Ack=${receiverSeq}`, 'var(--purple)');
          senderUnackedSeq = receiverSeq;
        }, 300);
      }
    } else if (senderSeq >= senderUnackedSeq + window * 1460) {
      logLine(`[FLOW CONTROL] Sender blocked (sent ${(senderSeq - initSeq) / 1460} packets, waiting for ACK)`, 'var(--muted)');
      clearInterval(rexmitInterval);
      rexmitRunning = false;
      document.getElementById('rexmit-start').style.display = '';
      document.getElementById('rexmit-stop').style.display = 'none';
    }
  }, 600);
}

function stopRetransmitDemo() {
  rexmitRunning = false;
  if (rexmitInterval) clearInterval(rexmitInterval);
  document.getElementById('rexmit-start').style.display = '';
  document.getElementById('rexmit-stop').style.display = 'none';
}

document.addEventListener('DOMContentLoaded', () => {
  const ccStart = document.getElementById('cc-start');
  const ccStop = document.getElementById('cc-stop');
  if (ccStart) ccStart.addEventListener('click', startCongestionDemo);
  if (ccStop) ccStop.addEventListener('click', stopCongestionDemo);

  const rxStart = document.getElementById('rexmit-start');
  const rxStop = document.getElementById('rexmit-stop');
  if (rxStart) rxStart.addEventListener('click', startRetransmitDemo);
  if (rxStop) rxStop.addEventListener('click', stopRetransmitDemo);
});
