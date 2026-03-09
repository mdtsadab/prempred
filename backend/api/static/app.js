const statusEl = document.getElementById('status');
const refreshBtn = document.getElementById('refreshBtn');
const tableWrap = document.getElementById('tableWrap');
const chartCanvas = document.getElementById('chartCanvas');
const globeCanvas = document.getElementById('globeCanvas');

const sortRows = (rows) => [...rows].sort((a, b) => b.title_probability - a.title_probability);

function renderTable(rows) {
  const sorted = sortRows(rows);
  tableWrap.innerHTML = `<table><thead><tr><th>#</th><th>Team</th><th>Chance</th></tr></thead><tbody>${sorted
    .map((r, i) => `<tr><td class="rank">${i + 1}</td><td>${r.team}</td><td>${(r.title_probability * 100).toFixed(2)}%</td></tr>`)
    .join('')}</tbody></table>`;
}

function renderChart(rows) {
  const sorted = sortRows(rows);
  const ctx = chartCanvas.getContext('2d');
  const w = chartCanvas.clientWidth;
  const h = chartCanvas.height;
  chartCanvas.width = w;

  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = '#d9ecff';
  ctx.font = '12px system-ui';

  const pad = { left: 45, right: 10, top: 14, bottom: 90 };
  const cw = w - pad.left - pad.right;
  const ch = h - pad.top - pad.bottom;

  ctx.strokeStyle = 'rgba(255,255,255,.2)';
  for (let i = 0; i <= 5; i += 1) {
    const y = pad.top + (ch * i) / 5;
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(w - pad.right, y);
    ctx.stroke();
  }

  sorted.forEach((r, i) => {
    const barW = cw / sorted.length - 8;
    const x = pad.left + i * (barW + 8);
    const barH = (r.title_probability * 100 * ch) / 100;
    const y = pad.top + ch - barH;

    ctx.fillStyle = `hsl(${190 + i * 10}, 90%, 62%)`;
    ctx.fillRect(x, y, barW, barH);

    ctx.fillStyle = '#d9ecff';
    ctx.save();
    ctx.translate(x + barW / 2, h - 58);
    ctx.rotate(-Math.PI / 5);
    ctx.textAlign = 'right';
    ctx.fillText(r.team, 0, 0);
    ctx.restore();
  });
}

async function fetchPredictions() {
  const endpoints = ['/predict/2025-26', '/results_2025_26.json'];
  for (const endpoint of endpoints) {
    try {
      const res = await fetch(endpoint);
      if (!res.ok) continue;
      const data = await res.json();
      if (Array.isArray(data)) return data;
    } catch (_) {
      // try next endpoint
    }
  }
  throw new Error('No prediction endpoint available');
}

async function loadPredictions() {
  statusEl.textContent = 'Refreshing...';
  try {
    const data = await fetchPredictions();
    renderTable(data);
    renderChart(data);
    statusEl.textContent = `Updated ${new Date().toLocaleTimeString()}`;
    return true;
  } catch (err) {
    statusEl.textContent = 'No data endpoint found. Start backend/api/serve.py';
    return false;
  }
}

function initLiveUpdates() {
  if (!window.EventSource) {
    setInterval(loadPredictions, 10000);
    return;
  }

  const source = new EventSource('/stream/2025-26');
  source.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      renderTable(data);
      renderChart(data);
      statusEl.textContent = `Live ${new Date().toLocaleTimeString()}`;
    } catch (_) {}
  };
  source.onerror = () => {
    statusEl.textContent = 'Live stream unavailable, using polling';
    source.close();
    setInterval(loadPredictions, 10000);
  };
}

function animateGlobe() {
  const ctx = globeCanvas.getContext('2d');
  let t = 0;

  const draw = () => {
    const w = globeCanvas.clientWidth;
    const h = globeCanvas.height;
    globeCanvas.width = w;

    const cx = w / 2;
    const cy = h / 2;
    const r = Math.min(w, h) * 0.27;

    ctx.clearRect(0, 0, w, h);

    const grad = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r * 1.1);
    grad.addColorStop(0, '#74e8ff');
    grad.addColorStop(0.25, '#3480ff');
    grad.addColorStop(1, '#102048');

    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = 'rgba(118,224,255,.65)';
    for (let i = -3; i <= 3; i += 1) {
      ctx.beginPath();
      const y = cy + i * (r / 4);
      ctx.ellipse(cx, y, r * Math.cos((i / 4) * Math.PI / 2), r / 6, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(t * 0.02);
    ctx.strokeStyle = 'rgba(99,240,255,.95)';
    ctx.beginPath();
    ctx.ellipse(0, 0, r * 1.45, r * 0.35, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    t += 1;
    requestAnimationFrame(draw);
  };

  draw();
}

refreshBtn.addEventListener('click', loadPredictions);
animateGlobe();
loadPredictions().then((ok) => ok && initLiveUpdates());
