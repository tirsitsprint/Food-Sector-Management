/* AASTU Food Sector — vanilla JS: theme, dialogs, filters, tabs, toasts, mobile menu */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

  /* Light / black theme (saved in this browser) */
  $$('[data-theme-toggle]').forEach(b => b.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch (e) {}
  }));

  /* Mobile sidebar */
  const sidebar = $('#sidebar'), scrim = $('#scrim');
  function setNav(open) {
    if (!sidebar) return;
    sidebar.classList.toggle('is-open', open);
    if (scrim) scrim.hidden = !open;
  }
  $$('[data-nav-toggle]').forEach(b => b.addEventListener('click', () => setNav(!sidebar.classList.contains('is-open'))));
  if (scrim) scrim.addEventListener('click', () => setNav(false));

  /* Dialogs.
     <button data-open="m-new" data-mode="edit" data-title="Lunch" data-action="/save" data-delete="/del"
             data-complete="/done" data-values='{"field":"value"}'> */
  function openDialog(id, trigger) {
    const d = document.getElementById(id);
    if (!d || !d.showModal) return;
    const f = $('form', d);
    if (f) f.reset();
    const mode = (trigger && trigger.dataset.mode) || 'new';
    $$('[data-only]', d).forEach(el => { el.hidden = el.dataset.only !== mode; });
    if (f) {
      if (f.dataset.action0 === undefined) f.dataset.action0 = f.getAttribute('action') || '';
      f.setAttribute('action', (trigger && trigger.dataset.action) || f.dataset.action0);
    }
    const t = $('[data-dialog-title]', d);
    if (t) {
      if (d.dataset.title0 === undefined) d.dataset.title0 = t.textContent;
      t.textContent = (trigger && trigger.dataset.title) || d.dataset.title0;
    }
    const del = $('[data-delete-btn]', d);
    if (del && trigger && trigger.dataset.delete) del.formAction = trigger.dataset.delete;
    const done = $('[data-complete-btn]', d);
    if (done) {
      done.hidden = !(trigger && trigger.dataset.complete);
      if (trigger && trigger.dataset.complete) done.formAction = trigger.dataset.complete;
    }
    if (trigger && trigger.dataset.values) {
      const v = JSON.parse(trigger.dataset.values);
      if (f) Object.keys(v).forEach(k => { if (f.elements[k]) f.elements[k].value = v[k]; });
      $$('[data-fill]', d).forEach(el => { el.textContent = v[el.dataset.fill] || '—'; });
      $$('[data-badge]', d).forEach(el => { el.textContent = v[el.dataset.badge] || ''; el.className = 'badge tone-' + (v.tone || 'muted'); });
    }
    d.showModal();
    if (mode === 'new') { const first = $('input:not([type=hidden]), select, textarea', d); if (first && d.dataset.focus !== 'no') first.focus(); }
  }
  document.addEventListener('click', e => {
    const open = e.target.closest('[data-open]');
    if (open) { e.preventDefault(); openDialog(open.dataset.open, open); return; }
    const close = e.target.closest('[data-close]');
    if (close) { const d = close.closest('dialog'); if (d) d.close(); return; }
    const ask = e.target.closest('[data-confirm-click]');
    if (ask && !confirm(ask.dataset.confirmClick)) e.preventDefault();
  });
  $$('dialog.modal').forEach(d => d.addEventListener('mousedown', e => { if (e.target === d) d.close(); }));
  if (location.hash.length > 1) {            // e.g. /meals#new opens the "m-new" dialog
    openDialog('m-' + location.hash.slice(1));
    history.replaceState(null, '', location.pathname + location.search);
  }

  /* Tabs */
  $$('[data-tabs]').forEach(bar => {
    const tabs = $$('[data-tab]', bar);
    const show = name => {
      tabs.forEach(t => t.classList.toggle('is-on', t.dataset.tab === name));
      $$('[data-pane]').forEach(p => { p.hidden = p.dataset.pane !== name; });
    };
    tabs.forEach(t => t.addEventListener('click', () => show(t.dataset.tab)));
  });

  /* Search + chip filters */
  $$('[data-filter-group]').forEach(group => {
    const list = $(group.dataset.filterGroup);
    if (!list) return;
    const search = $('[data-search]', group), chips = $$('.chip', group);
    let tag = 'all';
    function apply() {
      const q = search ? search.value.trim().toLowerCase() : '';
      let shown = 0;
      $$('[data-row]', list).forEach(r => {
        const tagOk = tag === 'all' || (r.dataset.tags || '').split(' ').includes(tag);
        const textOk = !q || r.textContent.toLowerCase().includes(q);
        r.hidden = !(tagOk && textOk);
        if (!r.hidden) shown++;
      });
      const none = $('[data-no-results]', list);
      if (none) none.hidden = shown > 0 || !$('[data-row]', list);
    }
    if (search) search.addEventListener('input', apply);
    chips.forEach(c => c.addEventListener('click', () => {
      tag = c.dataset.filter;
      chips.forEach(x => x.classList.toggle('is-on', x === c));
      apply();
    }));
  });

  /* Status selects save immediately */
  $$('select[data-autosubmit]').forEach(s => s.addEventListener('change', () => s.form.requestSubmit()));

  /* Confirm + prevent double submit */
  $$('form[data-confirm]').forEach(f => f.addEventListener('submit', e => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));
  $$('form').forEach(f => f.addEventListener('submit', e => {
    if (e.defaultPrevented || f.getAttribute('method') === 'dialog') return;
    setTimeout(() => $$('button:not([type=button])', f).forEach(b => { b.disabled = true; }), 0);
  }));
  window.addEventListener('pageshow', () => $$('button:disabled').forEach(b => { b.disabled = false; }));

  /* Toasts */
  $$('.toast').forEach(t => {
    const dismiss = () => { t.classList.add('is-leaving'); setTimeout(() => t.remove(), 220); };
    $('button', t).addEventListener('click', dismiss);
    setTimeout(dismiss, 5000);
  });

  /* Show / hide password */
  $$('[data-toggle-password]').forEach(b => b.addEventListener('click', () => {
    const i = b.parentElement.querySelector('input');
    const show = i.type === 'password';
    i.type = show ? 'text' : 'password';
    b.textContent = show ? 'Hide' : 'Show';
  }));
})();
