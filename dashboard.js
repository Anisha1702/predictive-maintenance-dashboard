const $ = (id) => document.getElementById(id);

function drawChart(points) {
  const canvas = $("riskChart");
  const ctx = canvas.getContext("2d");
  const width = canvas.clientWidth || 500;
  const height = 150;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  ctx.scale(ratio, ratio);
  ctx.clearRect(0, 0, width, height);

  const left = 28, right = 8, top = 10, bottom = 24;
  const chartW = width - left - right, chartH = height - top - bottom;

  ctx.strokeStyle = "#e8edf4";
  ctx.lineWidth = 1;
  [0, 25, 50, 75, 100].forEach(v => {
    const y = top + chartH - (v / 100) * chartH;
    ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(width-right, y); ctx.stroke();
    ctx.fillStyle = "#8995a7"; ctx.font = "10px Segoe UI"; ctx.fillText(String(v), 3, y+3);
  });

  if (!points.length) return;
  ctx.beginPath();
  points.forEach((p, i) => {
    const x = left + (points.length === 1 ? chartW : i * chartW / (points.length - 1));
    const y = top + chartH - p * chartH;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  });
  ctx.strokeStyle = "#3167d5"; ctx.lineWidth = 2.5; ctx.stroke();
  points.forEach((p, i) => {
    const x = left + (points.length === 1 ? chartW : i * chartW / (points.length - 1));
    const y = top + chartH - p * chartH;
    ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI*2); ctx.fillStyle = "#3167d5"; ctx.fill();
  });
  ctx.fillStyle = "#8995a7"; ctx.font = "10px Segoe UI";
  ctx.fillText("Oldest", left, height-5); ctx.fillText("Latest", width-42, height-5);
}

function renderAlerts(alerts) {
  $("alertCount").textContent = alerts.length;
  if (!alerts.length) {
    $("alerts").innerHTML = '<p class="muted">No alerts yet. Use “Simulate machine fault” to test the alert system.</p>';
    return;
  }
  $("alerts").innerHTML = alerts.map(a =>
    `<div class="alert-item"><strong>${a.message}</strong><span>${a.timestamp} • ${(a.failure_probability*100).toFixed(1)}% risk • ${a.delivery}</span></div>`
  ).join("");
}

async function refresh() {
  try {
    const response = await fetch("/api/status");
    const data = await response.json();
    if (!data.latest) return;
    const latest = data.latest;
    const s = latest.sensors;
    const risk = latest.failure_probability;
    const percent = Math.round(risk * 100);

    $("machineStatus").textContent = latest.prediction;
    $("machineStatus").className = "status-value " + (risk >= data.threshold ? "high" : "normal");
    $("statusHint").textContent = risk >= data.threshold
      ? "Risk is above the alert threshold. Check the equipment."
      : "Machine readings are currently below the alert threshold.";
    $("probability").textContent = percent + "%";
    $("meterFill").style.width = percent + "%";
    $("meterFill").style.background = risk >= data.threshold ? "#d84c55" : "#15966a";
    $("accuracy").textContent = (data.model_accuracy * 100).toFixed(1) + "%";

    $("temperature").textContent = s.temperature_c.toFixed(1);
    $("pressure").textContent = s.pressure_psi.toFixed(1);
    $("vibration").textContent = s.vibration_mm_s.toFixed(2);
    $("speed").textContent = Math.round(s.speed_rpm);
    $("power").textContent = s.power_kw.toFixed(1);
    $("lastUpdated").textContent = "Updated " + latest.timestamp;

    drawChart(data.history.map(item => item.failure_probability));
    renderAlerts(data.alerts);
  } catch (error) {
    $("lastUpdated").textContent = "Connecting to the local server…";
  }
}

async function postAction(path, button) {
  button.disabled = true;
  try {
    await fetch(path, { method: "POST" });
    await refresh();
  } finally {
    button.disabled = false;
  }
}

$("faultButton").addEventListener("click", () => postAction("/api/test-fault", $("faultButton")));
$("normalButton").addEventListener("click", () => postAction("/api/normal", $("normalButton")));
window.addEventListener("resize", refresh);
refresh();
setInterval(refresh, 2000);
