/**
 * TripBoard — app.js
 * Sidebar toggle, tab switching, form toggles, delete confirm, counter animation
 */

/* ── Sidebar (mobile) ── */
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
  document.getElementById('overlay').classList.toggle('show');
}

/* ── Delete confirmation ── */
function confirmDelete(name) {
  return confirm(`Delete "${name}"?\n\nThis action cannot be undone.`);
}

/* ── Tab switching ── */
function switchTab(name, btn) {
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + name).classList.add('active');
  btn.classList.add('active');
  // Update URL hash without scrolling
  history.replaceState(null, '', '#' + name);
}

/* ── Inline form toggle ── */
function toggleForm(id) {
  const el = document.getElementById(id);
  const visible = el.style.display !== 'none';
  el.style.display = visible ? 'none' : 'block';
  if (!visible) {
    const first = el.querySelector('input, select, textarea');
    if (first) first.focus();
    el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
}

/* ── Animate stat counters ── */
function animateCounters() {
  document.querySelectorAll('.stat-value').forEach(el => {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target) || target === 0) return;
    let current = 0;
    const step  = Math.max(1, Math.ceil(target / 30));
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current;
      if (current >= target) clearInterval(timer);
    }, 18);
  });
}

if (document.querySelector('.stat-grid')) {
  animateCounters();
}
