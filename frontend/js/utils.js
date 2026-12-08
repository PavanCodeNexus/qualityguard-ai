/**
 * QualityGuard AI — UI Utilities
 */

/* ── Toast notifications ── */
function showToast(msg, type = 'info', duration = 3500) {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    Object.assign(container.style, {
      position: 'fixed', bottom: '20px', right: '20px',
      zIndex: '9999', display: 'flex', flexDirection: 'column', gap: '8px',
    });
    document.body.appendChild(container);
  }
  const t = document.createElement('div');
  const colors = { info: '#1f6feb', success: '#3fb950', warning: '#d29922', error: '#f85149' };
  Object.assign(t.style, {
    background: '#1c2128', border: `1px solid ${colors[type] || colors.info}`,
    color: '#e6edf3', padding: '0.6rem 1rem', borderRadius: '6px',
    fontSize: '0.88rem', maxWidth: '340px', boxShadow: '0 2px 10px rgba(0,0,0,.5)',
    animation: 'fadeIn 0.2s ease',
  });
  const icons = { info: 'ℹ️', success: '✅', warning: '⚠️', error: '❌' };
  t.textContent = `${icons[type] || ''} ${msg}`;
  container.appendChild(t);
  setTimeout(() => t.remove(), duration);
}

/* ── Loading overlay ── */
function showLoading(msg = 'Processing…') {
  let el = document.getElementById('loading-overlay');
  if (!el) {
    el = document.createElement('div');
    el.id = 'loading-overlay';
    el.className = 'loading-overlay';
    document.body.appendChild(el);
  }
  el.innerHTML = `<div class="spinner"></div> <span>${msg}</span>`;
  el.classList.remove('hidden');
}
function hideLoading() {
  const el = document.getElementById('loading-overlay');
  if (el) el.classList.add('hidden');
}

/* ── Badge helper ── */
function badge(text, level = 'blue') {
  return `<span class="badge badge-${level}">${text}</span>`;
}

/* ── Risk level → badge ── */
function riskBadge(risk) {
  const map = { Normal: 'green', Warning: 'amber', Critical: 'red' };
  return badge(risk || 'Unknown', map[risk] || 'grey');
}

/* ── Status badge ── */
function statusBadge(status) {
  const map = { operational: 'green', warning: 'amber', critical: 'red', offline: 'grey' };
  return badge(status, map[status] || 'grey');
}

/* ── Format numbers ── */
function fmt(n, decimals = 1) {
  if (n == null) return '—';
  return Number(n).toFixed(decimals);
}
function fmtPct(n) { return n != null ? (Number(n) * 100).toFixed(1) + '%' : '—'; }
function fmtK(n)   { return n != null ? Number(n).toLocaleString() : '—'; }

/* ── Tabs ── */
function initTabs(tabsEl) {
  const btns = tabsEl.querySelectorAll('.tab-btn');
  btns.forEach(btn => {
    btn.addEventListener('click', () => {
      btns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const target = btn.dataset.tab;
      tabsEl.closest('.tab-wrapper')?.querySelectorAll('.tab-pane').forEach(p => {
        p.classList.toggle('active', p.id === target);
      });
    });
  });
}

/* ── Error display ── */
function renderError(container, message) {
  container.innerHTML = `<div class="alert alert-danger">${message}</div>`;
}

/* ── Empty state ── */
function renderEmpty(container, message) {
  container.innerHTML = `<div class="alert alert-info">${message}</div>`;
}

/* ── Page title updater ── */
function setPageTitle(title, subtitle = '') {
  const el = document.getElementById('page-title');
  const sub = document.getElementById('page-subtitle');
  if (el) el.textContent = title;
  if (sub) sub.textContent = subtitle;
}

/* ── Shimmer skeleton ── */
function shimmer(rows = 3) {
  return Array.from({ length: rows }).map(() =>
    `<div style="height:20px; background:linear-gradient(90deg,#1c2128 25%,#21262d 50%,#1c2128 75%);
     background-size:200%;animation:shimmer 1.2s infinite;border-radius:4px;margin-bottom:10px;"></div>`
  ).join('');
}

/* ── Inject shimmer keyframe once ── */
if (!document.getElementById('shimmer-style')) {
  const s = document.createElement('style');
  s.id = 'shimmer-style';
  s.textContent = `@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}
  @keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}`;
  document.head.appendChild(s);
}
