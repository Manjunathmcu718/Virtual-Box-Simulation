// alerts.js

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function showAlert(r) {
  const list = document.getElementById('alert-list');
  const empty = list.querySelector('.empty-msg');
  if (empty) empty.remove();

  const typeClass = {
    crash: 'crash',
    overheating: 'overheating',
    sudden_stop: 'sudden_stop'
  }[r.anomaly_type] || 'crash';

  const div = document.createElement('div');
  div.className = `alert-item ${typeClass}`;
  div.innerHTML = `
    <div class="alert-type">${escapeHtml(r.anomaly_type.replace('_', ' '))}</div>
    <div class="alert-msg">${escapeHtml(r.anomaly_msg)}</div>
    <div class="alert-time">${escapeHtml(new Date(r.timestamp).toLocaleTimeString())}</div>
  `;
  list.prepend(div);

  const items = list.querySelectorAll('.alert-item');
  if (items.length > 20) items[items.length - 1].remove();
}
