// ==================== SHARED STATE & UTILITIES ====================
// Fall back to the theme the server already rendered (from the user's saved
// preference) before defaulting to light, so a first-time load on a new
// device matches the account's saved Dark Mode setting.
let theme = (() => { try { return localStorage.getItem('theme'); } catch (_) { return null; } })() || document.documentElement.getAttribute('data-theme') || 'light';
let charts = {};

// ==================== THEME ====================
function toggleTheme() {
  theme = theme === 'light' ? 'dark' : 'light';
  applyTheme(theme);
  showToast(theme === 'dark' ? 'Dark mode enabled' : 'Light mode enabled', 'info');
}

function applyTheme(t) {
  document.documentElement.setAttribute('data-theme', t);
  try { localStorage.setItem('theme', t); } catch (_) {}
  document.querySelectorAll('.theme-icon').forEach(icon => {
    icon.setAttribute('data-lucide', t === 'dark' ? 'moon' : 'sun');
  });
  if (typeof lucide !== 'undefined') lucide.createIcons();
}

// ==================== TOAST ====================
function showToast(message, type='info') {
  const container = document.getElementById('toastContainer');
  if (!container) return;
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  const icons = {success:'check-circle',error:'x-circle',warning:'alert-triangle',info:'info'};
  const colors = {success:'#22c55e',error:'#ef4444',warning:'#f59e0b',info:'#0d9488'};
  toast.innerHTML = `
    <i data-lucide="${icons[type]}" style="width:20px;height:20px;color:${colors[type]};"></i>
    <div style="flex:1;"><div style="font-weight:600;font-size:0.9rem;">${type.charAt(0).toUpperCase()+type.slice(1)}</div><div style="font-size:0.8rem;color:var(--text-secondary);">${message}</div></div>
    <button style="background:none;border:none;color:var(--text-light);cursor:pointer;" onclick="this.parentElement.remove()"><i data-lucide="x" style="width:14px;height:14px;"></i></button>`;
  container.appendChild(toast);
  if (typeof lucide !== 'undefined') lucide.createIcons();
  setTimeout(() => toast.remove(), 4000);
}

// ==================== MODAL ====================
function openModal(title, body, footer) {
  document.getElementById('modalTitle').textContent = title;
  document.getElementById('modalBody').innerHTML = body;
  if (footer) document.getElementById('modalFooter').innerHTML = footer;
  document.getElementById('modalOverlay').classList.add('open');
  if (typeof lucide !== 'undefined') lucide.createIcons();
}

function closeModal(e) {
  if (!e || e.target === document.getElementById('modalOverlay')) {
    document.getElementById('modalOverlay').classList.remove('open');
  }
}

// ==================== ANIMATED COUNTERS ====================
function animateCounters() {
  document.querySelectorAll('.count-up').forEach(el => {
    const target = parseInt(el.dataset.target);
    if (isNaN(target)) return;
    const duration = 1500;
    const start = performance.now();
    function update(now) {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const easeOut = 1 - Math.pow(1 - progress, 3);
      el.textContent = Math.floor(easeOut * target).toLocaleString();
      if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
  });
}

// ==================== CALENDAR WIDGET ====================
function renderClinicCalendar() {
  const widget = document.getElementById('clinicCalendar');
  if (!widget) return;
  const days = ['Su','Mo','Tu','We','Th','Fr','Sa'];
  let html = days.map(d => `<div class="cal-header">${d}</div>`).join('');
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth();
  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const today = now.getDate();
  const events = [5, 12, 18, today, 28];

  const prevMonthDays = new Date(year, month, 0).getDate();
  for (let i = 0; i < firstDay; i++) {
    html += `<div class="cal-day other" style="color:var(--text-light);opacity:0.4;">${prevMonthDays - firstDay + 1 + i}</div>`;
  }
  for (let i = 1; i <= daysInMonth; i++) {
    const cls = (i === today ? 'today' : '') + ' ' + (events.includes(i) ? 'has-event' : '');
    html += `<div class="cal-day ${cls}">${i}</div>`;
  }
  widget.innerHTML = html;
}

// ==================== CHARTS: CLINIC ====================
function initClinicRevenueChart(labels, data) {
  const ctx = document.getElementById('clinicRevenueChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.clinicRevenue) charts.clinicRevenue.destroy();
  charts.clinicRevenue = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels || ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
      datasets: [{
        label: 'Revenue',
        data: data || [3200,4100,3800,5200,4800,2100,1800],
        borderColor: '#0d9488',
        backgroundColor: 'rgba(13,148,136,0.1)',
        borderWidth: 3,
        tension: 0.4,
        fill: true,
        pointBackgroundColor: '#0d9488',
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
        pointRadius: 5,
        pointHoverRadius: 7
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#78716c' } },
        y: { grid: { color: 'rgba(0,0,0,0.03)' }, ticks: { color: '#78716c', callback: v => '$' + v } }
      }
    }
  });
}

function initClinicPaymentChart(data) {
  const ctx = document.getElementById('clinicPaymentChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.clinicPayment) charts.clinicPayment.destroy();
  const chartData = data || [65, 25, 10];
  charts.clinicPayment = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Paid','Pending','Overdue'],
      datasets: [{
        data: chartData,
        backgroundColor: ['#22c55e','#f59e0b','#ef4444'],
        borderWidth: 0,
        hoverOffset: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: '70%',
      plugins: { legend: { position: 'bottom', labels: { usePointStyle: true, padding: 20, color: '#78716c' } } }
    }
  });
}

// ==================== CHARTS: ADMIN ====================
function initAdminNetworkChart(labels, data) {
  const ctx = document.getElementById('adminNetworkChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.adminNetwork) charts.adminNetwork.destroy();

  const chartLabels = labels || ['Week 1','Week 2','Week 3','Week 4'];
  const datasets = [];
  const colors = ['#0d9488', '#14b8a6', '#2dd4bf', '#5eead4'];
  let colorIdx = 0;

  if (data && typeof data === 'object') {
    for (const [name, values] of Object.entries(data)) {
      datasets.push({
        label: name,
        data: values,
        backgroundColor: colors[colorIdx % colors.length],
        borderRadius: 8
      });
      colorIdx++;
    }
  } else {
    datasets.push(
      { label: 'Downtown', data: [12000,15000,13000,18200], backgroundColor: '#0d9488', borderRadius: 8 },
      { label: 'Uptown', data: [8000,9500,11000,12100], backgroundColor: '#14b8a6', borderRadius: 8 },
      { label: 'Brooklyn', data: [6000,7200,6800,8500], backgroundColor: '#2dd4bf', borderRadius: 8 },
      { label: 'Queens', data: [4000,3800,4200,5100], backgroundColor: '#5eead4', borderRadius: 8 }
    );
  }

  charts.adminNetwork = new Chart(ctx, {
    type: 'bar',
    data: { labels: chartLabels, datasets: datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'bottom', labels: { usePointStyle: true, padding: 15, color: '#78716c' } } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#78716c' } },
        y: { grid: { color: 'rgba(0,0,0,0.03)' }, ticks: { color: '#78716c', callback: v => '$' + v } }
      }
    }
  });
}

function initAdminClinicChart() {
  const ctx = document.getElementById('adminClinicChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.adminClinic) charts.adminClinic.destroy();
  charts.adminClinic = new Chart(ctx, {
    type: 'radar',
    data: {
      labels: ['Patients','Revenue','Satisfaction','Efficiency','Growth'],
      datasets: [
        { label: 'Downtown', data: [95,90,88,92,85], borderColor: '#0d9488', backgroundColor: 'rgba(13,148,136,0.1)', pointBackgroundColor: '#0d9488' },
        { label: 'Uptown', data: [75,70,85,80,78], borderColor: '#38bdf8', backgroundColor: 'rgba(56,189,248,0.1)', pointBackgroundColor: '#38bdf8' }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'bottom', labels: { color: '#78716c' } } },
      scales: { r: { grid: { color: 'rgba(0,0,0,0.05)' }, pointLabels: { color: '#78716c' }, ticks: { display: false } } }
    }
  });
}

function initAdminGrowthChart(labels, data) {
  const ctx = document.getElementById('adminGrowthChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.adminGrowth) charts.adminGrowth.destroy();
  charts.adminGrowth = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels || ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug'],
      datasets: [{
        label: 'New Patients',
        data: data || [180,220,195,240,280,310,295,340],
        borderColor: '#0d9488',
        backgroundColor: 'rgba(13,148,136,0.1)',
        borderWidth: 3,
        tension: 0.4,
        fill: true
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#78716c' } },
        y: { grid: { color: 'rgba(0,0,0,0.03)' }, ticks: { color: '#78716c' } }
      }
    }
  });
}

function initAdminRevenuePieChart(labels, data) {
  const ctx = document.getElementById('adminRevenuePieChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.adminRevenuePie) charts.adminRevenuePie.destroy();
  charts.adminRevenuePie = new Chart(ctx, {
    type: 'pie',
    data: {
      labels: labels || ['Downtown','Uptown','Brooklyn','Queens'],
      datasets: [{
        data: data || [48,32,15,5],
        backgroundColor: ['#0d9488','#14b8a6','#2dd4bf','#5eead4'],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'right', labels: { usePointStyle: true, padding: 15, color: '#78716c' } } }
    }
  });
}

function initAdminTreatmentChart(labels, data) {
  const ctx = document.getElementById('adminTreatmentChart');
  if (!ctx || typeof Chart === 'undefined') return;
  if (charts.adminTreatment) charts.adminTreatment.destroy();
  charts.adminTreatment = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels || ['Cleaning','Whitening','Root Canal','Implants','Ortho','Crown'],
      datasets: [{
        label: 'Procedures',
        data: data || [145,89,34,12,28,56],
        backgroundColor: '#38bdf8',
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false }, ticks: { color: '#78716c' } },
        y: { grid: { color: 'rgba(0,0,0,0.03)' }, ticks: { color: '#78716c' } }
      }
    }
  });
}

// ==================== INIT ====================
document.addEventListener('DOMContentLoaded', () => {
  if (typeof lucide !== 'undefined') lucide.createIcons();
  applyTheme(theme);
});
