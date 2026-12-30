{
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  };
  const main = $('main'), stage = $('stage'), noRes = $('noresults');
  const K_PROG = 'nc-progress-v3', K_THEME = 'nc-theme-v1', K_SEED = 'nc-seed-v1';
  const load = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };

  // ---------- theme
  function setTheme(t) {
    document.documentElement.dataset.theme = t;
    for (const c of document.querySelectorAll('.card')) c.classList.toggle('nightMode', t === 'dark');
    try { localStorage.setItem(K_THEME, t); } catch {}
  }
  let savedTheme = null;
  try { savedTheme = localStorage.getItem(K_THEME); } catch {}
  setTheme(savedTheme === 'dark' || savedTheme === 'light' ? savedTheme
    : (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
  $('theme').onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');

  // ---------- cards and their order
  const overviews = [...stage.querySelectorAll('.overview')];
  const cards = [...stage.querySelectorAll('.pair')].map(p => ({
    el: p, id: p.dataset.id, type: p.dataset.type, label: p.dataset.label, section: p.dataset.section,
    parent: p.dataset.parent, slug: p.dataset.slug, pattern: p.dataset.pattern,
    front: p.children[0], back: p.children[1],
  }));
  const byId = new Map(cards.map(c => [c.id, c]));
  const sections = [...new Set(cards.map(c => c.section))];

  // Drills are shuffled once per browser session, so their position never gives the answer away.
  let seed = 0;
  try { seed = +sessionStorage.getItem(K_SEED) || 0; } catch {}
  if (!seed) { seed = 1 + Math.floor(Math.random() * 2 ** 31); try { sessionStorage.setItem(K_SEED, seed); } catch {} }
  const rand = (a => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; })(seed);
  const shuffle = arr => { for (let i = arr.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [arr[i], arr[j]] = [arr[j], arr[i]]; } return arr; };

  const order = [];
  for (const s of sections) {
    const inSec = cards.filter(c => c.section === s);
    order.push(...inSec.filter(c => c.type === 'solve'), ...shuffle(inSec.filter(c => c.type === 'spot')));
  }
  let pn = 0, dn = 0;
  for (const c of order) c.num = c.type === 'solve' ? String(++pn) : 'D' + (++dn);

  // ---------- progress
  let prog = load(K_PROG, {});
  const state = c => prog[c.id] || 'new';
  const markText = { known: '✓', again: '↺', new: '' };
  const markLabel = { known: 'Got it', again: 'Marked again', new: 'Not seen yet' };
  const setMark = (m, c) => { const s = state(c); m.className = 'mark ' + s; m.textContent = markText[s]; m.title = markLabel[s]; };

  // ---------- library rows and groups (DOM follows the study order)
  const groups = [];
  for (const s of sections) {
    for (const t of ['solve', 'spot']) {
      const g = el('div', 'lib-group', (sections.length > 1 ? s + ' · ' : '') + (t === 'solve' ? 'Problems' : 'Pattern drills'));
      g.dataset.section = s; g.dataset.type = t;
      stage.insertBefore(g, noRes); groups.push(g);
      for (const c of order.filter(x => x.section === s && x.type === t)) stage.insertBefore(c.el, noRes);
    }
  }
  for (const c of cards) {
    const row = el('button', 'row');
    row.setAttribute('aria-expanded', 'false');
    c.rowMark = el('span', 'mark');
    row.append(el('span', 'num', c.num), el('span', 'title', c.label),
      el('span', 'type' + (c.type === 'spot' ? ' spot' : ''), c.type === 'solve' ? 'Problem' : 'Drill'),
      el('span', 'sub', c.type === 'solve' ? c.pattern : ''), c.rowMark, el('span', 'chev', '›'));
    row.onclick = () => toggleOpen(c);
    c.el.prepend(row);
    c.text = (c.num + ' ' + c.label + ' ' + c.pattern + ' ' + c.el.textContent).toLowerCase();
  }

  // ---------- links between cards, and out to NeetCode
  for (const c of cards) {
    const frontCard = c.front.querySelector('.card'), backCard = c.back.querySelector('.card');
    if (c.type === 'solve') {
      const x = el('div', 'extra');
      const a = el('a', '', 'Solve it on NeetCode ↗');
      a.href = `https://neetcode.io/problems/${encodeURIComponent(c.slug)}/question`;
      a.target = '_blank'; a.rel = 'noopener';
      x.append(a); frontCard.append(x);
      const drills = order.filter(d => d.parent === c.id);
      if (drills.length) {
        // Shown in the Library only: in study mode it would reveal which drills map to this problem.
        const list = el('div', 'extra drill-list');
        list.append(el('span', '', 'Drills built on this problem:'));
        for (const d of drills) {
          const b = el('button', 'chip', `${d.num} ${d.label}`);
          b.onclick = () => openCard(d);
          list.append(b);
        }
        backCard.querySelector('.answer').after(list);
      }
    } else {
      const h = backCard.querySelector('.answer-title'), parent = byId.get(c.parent);
      if (h && parent) {
        const b = el('button', '', h.textContent);
        b.title = 'Open this problem';
        b.onclick = () => (mode === 'library' ? openCard(parent) : go(parent));
        h.replaceChildren(b);
      }
    }
  }
  const style = el('style');
  style.textContent = '.mode-study .drill-list{display:none}.pair{scroll-margin-top:calc(var(--head) + 12px)}';
  document.head.append(style);

  for (const o of overviews) {
    const n = cards.filter(c => c.section === o.dataset.section).length;
    const b = el('button', 'primary start', `Start studying (${n} cards)`);
    b.onclick = () => { buildQueue(); mode = 'study'; render(true); };
    o.querySelector('.body').append(b);
  }

  // ---------- side list
  const nav = $('nav'), navItems = new Map(), ovItems = {};
  const navButton = (num, label, onClick) => {
    const b = el('button');
    const mark = el('span', 'mark');
    b.append(el('span', 'num', num), el('span', 'label', label), mark);
    b.title = label; b.onclick = onClick;
    return [b, mark];
  };
  for (const s of sections) {
    if (sections.length > 1) nav.append(el('div', 'sec', s));
    const [ov] = navButton('', 'Pattern overview', () => { mode = 'overview'; overviewSection = s; render(true); });
    ovItems[s] = ov; nav.append(ov);
    for (const t of ['solve', 'spot']) {
      const g = el('div', 'group', t === 'solve' ? 'Problems' : 'Pattern drills ');
      if (t === 'spot') g.append(el('small', '', '· shuffled'));
      nav.append(g);
      for (const c of order.filter(x => x.section === s && x.type === t)) {
        const [b, mark] = navButton(c.num, c.label, () => (mode === 'library' ? openCard(c) : go(c)));
        navItems.set(c, { b, mark }); nav.append(b);
      }
    }
  }

  // ---------- study session
  let mode = 'study', overviewSection = null, filter = 'all', queue = [], pos = 0, revealed = false;
  let session = { known: new Set(), missed: new Set() };

  function buildQueue(ids) {
    let list;
    if (ids) list = order.filter(c => ids.includes(c.id));
    else {
      // Today: cards marked Again first, then unseen ones, then the rest; the study order breaks ties.
      const rank = c => ({ again: 0, new: 1, known: 2 })[state(c)];
      list = order.filter(c => filter === 'all' || c.type === filter)
        .map((c, i) => [c, i]).sort((a, b) => rank(a[0]) - rank(b[0]) || a[1] - b[1]).map(x => x[0]);
    }
    queue = list; pos = 0; revealed = false;
    session = { known: new Set(), missed: new Set() };
  }

  function go(c) {
    let i = queue.indexOf(c);
    if (mode === 'study') {
      // Mid-session: a card behind you (or outside the queue) is slotted in next, so you keep your place.
      if (queue[pos] !== c && i <= pos) { queue.splice(pos + 1, 0, c); i = pos + 1; }
    } else if (i < 0) { queue.splice(pos, 0, c); i = pos; }
    pos = i; revealed = false; mode = 'study'; render(true);
  }

  function move(d) {
    const n = pos + d;
    if (n < 0 || n >= queue.length) return;
    pos = n; revealed = false; render(true);
  }

  function reveal() {
    revealed = true; render();
    const r = queue[pos].back.getBoundingClientRect();
    if (r.top > innerHeight * 0.6) window.scrollBy({ top: r.top - innerHeight * 0.3, behavior: 'smooth' });
  }

  function rate(known) {
    const c = queue[pos];
    prog[c.id] = known ? 'known' : 'again';
    save(K_PROG, prog);
    if (known) { session.known.add(c.id); session.missed.delete(c.id); }
    else {
      session.missed.add(c.id); session.known.delete(c.id);
      if (!queue.slice(pos + 1).includes(c)) queue.push(c); // comes back later in this session
    }
    if (pos < queue.length - 1) { pos++; revealed = false; render(true); } else finish();
  }

  function finish() {
    mode = 'summary';
    const box = $('summary'); box.replaceChildren();
    const missed = [...session.missed].map(id => byId.get(id));
    box.append(el('h2', '', 'Session done'),
      el('p', '', missed.length ? 'Redo the cards you marked Again while they are fresh.' : 'Nothing left to redo. Come back tomorrow, or study it all again.'));
    const stats = el('div', 'stats');
    for (const [n, label] of [[session.known.size, 'Got it'], [missed.length, 'Again']]) {
      const s = el('div'); s.append(el('b', '', String(n)), el('span', '', label)); stats.append(s);
    }
    box.append(stats);
    if (missed.length) {
      const ul = el('ul');
      for (const c of missed) ul.append(el('li', '', `${c.num}  ${c.label}`));
      box.append(ul);
    }
    const btns = el('div', 'btns');
    if (missed.length) {
      const b = el('button', 'primary', `Redo the ${missed.length} missed`);
      b.onclick = () => { buildQueue(missed.map(c => c.id)); mode = 'study'; render(true); };
      btns.append(b);
    }
    const all = el('button', missed.length ? '' : 'primary', 'Study everything again');
    all.onclick = () => { buildQueue(); mode = 'study'; render(true); };
    const ov = el('button', '', 'Read the pattern overview');
    ov.onclick = () => { mode = 'overview'; overviewSection = sections[0]; render(true); };
    btns.append(all, ov);
    box.append(btns);
    render(true);
  }

  // ---------- library
  function toggleOpen(c, force) {
    const open = force ?? !c.el.classList.contains('open');
    c.el.classList.toggle('open', open);
    c.el.querySelector('.row').setAttribute('aria-expanded', String(open));
  }
  function openCard(c) {
    mode = 'library'; $('search').value = ''; toggleOpen(c, true); render();
    c.el.scrollIntoView({ block: 'start' });
  }

  // ---------- render
  function render(scrollTop = false) {
    main.className = 'main mode-' + (mode === 'library' ? 'library' : 'study');
    $('tab-study').setAttribute('aria-pressed', String(mode !== 'library'));
    $('tab-library').setAttribute('aria-pressed', String(mode === 'library'));
    const cur = mode === 'study' ? queue[pos] : null;
    const q = $('search').value.trim().toLowerCase();

    overviews.forEach(o => { o.hidden = !(mode === 'overview' && o.dataset.section === overviewSection); });
    for (const c of cards) {
      if (mode === 'library') { c.el.hidden = !!q && !c.text.includes(q); c.back.hidden = false; }
      else { c.el.hidden = c !== cur; c.back.hidden = !revealed; }
      setMark(c.rowMark, c);
      const item = navItems.get(c);
      setMark(item.mark, c);
      item.b.setAttribute('aria-current', String(c === cur));
    }
    groups.forEach(g => { g.hidden = mode !== 'library' || !cards.some(c => !c.el.hidden && c.section === g.dataset.section && c.type === g.dataset.type); });
    noRes.hidden = !(mode === 'library' && cards.every(c => c.el.hidden));
    for (const s in ovItems) ovItems[s].setAttribute('aria-current', String(mode === 'overview' && overviewSection === s));
    $('summary').hidden = mode !== 'summary';
    $('statusbar').hidden = mode !== 'study';
    $('actions').hidden = mode !== 'study';

    if (cur) {
      $('status').textContent = `Card ${pos + 1} of ${queue.length} · ${cur.type === 'solve' ? 'Problem' : 'Drill'}`;
      $('reveal').hidden = revealed; $('again').hidden = !revealed; $('known').hidden = !revealed;
      $('prev').disabled = pos === 0; $('next').disabled = pos === queue.length - 1;
      navItems.get(cur).b.scrollIntoView({ block: 'nearest' });
    }
    const n = { known: 0, again: 0, new: 0 };
    for (const c of cards) n[state(c)]++;
    $('counts').textContent = `${n.known} known · ${n.again} again · ${n.new} new`;
    const deck = cur ? cur.section : mode === 'overview' ? overviewSection : (sections.length > 1 ? 'All sections' : sections[0]);
    const inDeck = cards.filter(c => deck === 'All sections' || c.section === deck);
    $('deck').textContent = deck;
    $('meta').textContent = `${inDeck.filter(c => c.type === 'solve').length} problems · ${inDeck.filter(c => c.type === 'spot').length} drills`;
    $('bar').style.width = (100 * n.known / cards.length) + '%';
    $('progress').textContent = `${n.known} of ${cards.length} known`;
    if (scrollTop) window.scrollTo({ top: 0, behavior: 'instant' });
  }

  // ---------- controls
  $('reveal').onclick = reveal;
  $('again').onclick = () => rate(false);
  $('known').onclick = () => rate(true);
  $('prev').onclick = () => move(-1);
  $('next').onclick = () => move(1);
  $('tab-study').onclick = () => { if (mode === 'library' || mode === 'summary') { if (!queue.length) buildQueue(); mode = 'study'; } render(true); };
  $('tab-library').onclick = () => { mode = 'library'; render(true); };
  $('filter').onchange = e => { filter = e.target.value; buildQueue(); mode = 'study'; render(true); };
  $('search').oninput = () => render();
  $('reset').onclick = () => {
    if (!confirm('Clear every Got it and Again mark?')) return;
    prog = {}; save(K_PROG, prog); buildQueue(); render();
  };

  // Keys work even after a mouse click leaves a button focused.
  document.addEventListener('keydown', e => {
    if (mode !== 'study' || e.altKey || e.ctrlKey || e.metaKey) return;
    const t = e.target, tag = t.tagName;
    if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') return;
    const ours = tag !== 'BUTTON' || $('actions').contains(t);
    if (e.key === ' ' && ours) {
      e.preventDefault();
      if (!revealed) reveal();
      return;
    }
    if (e.key === 'Enter' && !revealed && ours && t !== $('prev') && t !== $('next')) { e.preventDefault(); reveal(); return; }
    if (revealed && e.key === '1') { e.preventDefault(); rate(false); }
    else if (revealed && e.key === '2') { e.preventDefault(); rate(true); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); move(-1); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); move(1); }
  });

  // Copy button on every code block.
  for (const c of document.querySelectorAll('.code')) {
    const head = el('div', 'code-head', 'Python');
    const b = el('button', '', 'Copy code');
    b.onclick = async () => {
      try {
        await navigator.clipboard.writeText(c.querySelector('pre').textContent);
        b.textContent = 'Copied'; setTimeout(() => (b.textContent = 'Copy code'), 1200);
      } catch { b.textContent = 'Select the code to copy'; }
    };
    head.append(b); c.prepend(head);
  }

  // First visit opens on the pattern overview; after that, straight into today's cards.
  buildQueue();
  if (Object.keys(prog).length === 0 && overviews.length) { mode = 'overview'; overviewSection = sections[0]; }
  render();
}
