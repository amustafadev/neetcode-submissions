{
  // ---------- data
  const SEC = DATA.sections[0];
  const problems = SEC.cards.map((c, i) => ({ ...c, type: 'problem', idx: i }));
  const drills = problems.flatMap(p => p.looks.map(l => ({ ...l, type: 'drill', parent: p })));
  const byId = new Map([...problems, ...drills].map(c => [c.id, c]));
  const ALL = [...problems, ...drills];

  // ---------- storage
  const K = { prog: 'nc-progress-v3', notes: 'nc-notes-v1', theme: 'nc-theme-v1', seed: 'nc-seed-v1' };
  const load = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch { return d; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} };
  let prog = load(K.prog, {});
  const notes = load(K.notes, {});
  const state = c => prog[c.id] || 'new';
  const STATUS = { known: ['k', 'Known'], again: ['a', 'Again'], new: ['', 'New'] };
  const status = c => { const [cls, label] = STATUS[state(c)]; return `<span class="st"><i class="dot ${cls}"></i>${label}</span>`; };

  // Drills are shuffled once per browser session, so their order never gives the answer away.
  let seed = 0;
  try { seed = +sessionStorage.getItem(K.seed) || 0; } catch {}
  if (!seed) { seed = 1 + Math.floor(Math.random() * 2 ** 31); try { sessionStorage.setItem(K.seed, seed); } catch {} }
  const rand = (a => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; })(seed);
  const shuffled = drills.slice();
  for (let i = shuffled.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]]; }

  // ---------- helpers
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const strip = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent; };
  const nc = slug => `https://neetcode.io/problems/${encodeURIComponent(slug)}/question`;
  const P = {
    arrowRight: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>', arrowLeft: '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
    external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>', check: '<path d="M20 6 9 17l-5-5"/>',
    again: '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>', moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    eye: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    book: '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>', x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    chevronRight: '<path d="m9 6 6 6-6 6"/>', target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    bulb: '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.3 1 2.3h6c0-1 .4-1.8 1-2.3A7 7 0 0 0 12 2Z"/>',
    code: '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    pen: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>', history: '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l3 2"/>',
    layers: '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>', copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
  };
  const icon = (n, s = 18) => `<svg class="ic" width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[n]}</svg>`;
  const counts = (list = ALL) => { const n = { known: 0, again: 0, new: 0 }; for (const c of list) n[state(c)]++; return n; };
  const plural = (n, w) => `${n} ${w}${n === 1 ? '' : 's'}`;

  // ---------- theme
  const root = document.documentElement;
  let theme = null;
  try { theme = localStorage.getItem(K.theme); } catch {}
  if (theme !== 'dark' && theme !== 'light') theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  const applyTheme = () => root.classList.toggle('night', theme === 'dark');
  applyTheme();

  // ---------- session
  const LAYERS = [['Pattern', 'target', 'The pattern and a picture of it'], ['Approach', 'bulb', 'The plan in words, and its cost'],
    ['Code', 'code', 'Your accepted solution'], ['Traps', 'alert', 'The bugs you hit, and why they happen']];
  let S = null; // { mode, queue, pos, done:Set, missed:Set, unlocked, tab, picked }
  let q = '', libFilter = 'all', openRows = new Set(), readTab = 0, readSub = null, peek = false;

  function todayOrder(list) {
    const rank = c => ({ again: 0, new: 1, known: 2 })[state(c)];
    return list.map((c, i) => [c, i]).sort((a, b) => rank(a[0]) - rank(b[0]) || a[1] - b[1]).map(x => x[0]);
  }
  function start(mode, ids) {
    let queue;
    if (ids) queue = ids.map(id => byId.get(id));
    else if (mode === 'problems') queue = todayOrder(problems);
    else if (mode === 'drills') queue = todayOrder(shuffled);
    else queue = [...todayOrder(problems), ...todayOrder(shuffled)];
    S = { mode, queue, pos: 0, done: new Set(), missed: new Set(), unlocked: 0, tab: 0, picked: null, sub: null };
    go('#study');
  }
  const cur = () => S && S.queue[S.pos];
  function resetCard() { S.unlocked = 0; S.tab = 0; S.picked = null; S.sub = null; peek = false; }
  function move(d) {
    const n = S.pos + d;
    if (n < 0 || n >= S.queue.length) return;
    S.pos = n; resetCard(); render(true);
  }
  function rate(known) {
    const c = cur();
    prog[c.id] = known ? 'known' : 'again'; save(K.prog, prog);
    S.done.add(c.id);
    if (known) S.missed.delete(c.id);
    else { S.missed.add(c.id); if (!S.queue.slice(S.pos + 1).includes(c)) S.queue.push(c); }
    if (S.pos < S.queue.length - 1) { S.pos++; resetCard(); render(true); } else go('#done');
  }
  function revealNext() {
    const c = cur();
    if (c.type === 'drill') { if (S.picked === null) { S.picked = -1; render(); } return; }
    if (S.unlocked < LAYERS.length) { S.unlocked++; S.tab = S.unlocked - 1; peek = false; render(); }
  }
  function pick(i) { if (cur().type === 'drill' && S.picked === null) { S.picked = i; render(); } }

  // ---------- routing
  const go = h => { if (location.hash === h) render(true); else location.hash = h; };
  const route = () => {
    const h = location.hash.slice(1) || (Object.keys(prog).length ? 'home' : 'home');
    const [name, arg] = h.split('/');
    return { name, arg: arg && decodeURIComponent(arg) };
  };

  // ---------- header
  function header(r) {
    const n = counts(), pct = Math.round(100 * n.known / ALL.length);
    const on = k => (r.name === k || (k === 'study' && ['study', 'done'].includes(r.name)) ? ' aria-current="page"' : '');
    document.getElementById('top').innerHTML = `
      <a class="brand" href="#home" aria-label="NeetCode study, home">
        <svg class="mark" viewBox="0 0 32 32" aria-hidden="true"><rect x="1" y="1" width="30" height="30" rx="9" fill="var(--ink)"/><rect x="7" y="8" width="8" height="16" rx="2" fill="var(--paper)"/><rect x="17" y="8" width="8" height="16" rx="2" fill="var(--accent)"/><path d="M19.5 16h3" stroke="var(--paper)" stroke-width="1.8" stroke-linecap="round"/></svg>
        <span class="word">NeetCode<em>study</em></span></a>
      <nav class="nav" aria-label="Main"><a href="#home"${on('home')}>Home</a><a href="#study"${on('study')}>Study</a><a href="#library"${on('library')}${r.name === 'card' ? ' aria-current="page"' : ''}>Library</a></nav>
      <div class="tools">
        <label class="search">${icon('search', 16)}<input id="hq" type="search" placeholder="Search cards" aria-label="Search cards" value="${esc(q)}"><kbd>/</kbd></label>
        <div class="score" title="${n.known} of ${ALL.length} cards known"><div class="ring" style="--p:${pct}"></div><span><b>${n.known}</b> of ${ALL.length} known</span></div>
        <button class="iconbtn" id="theme" aria-label="Switch to ${theme === 'dark' ? 'light' : 'dark'} theme">${icon(theme === 'dark' ? 'sun' : 'moon', 19)}</button>
      </div>`;
    const hq = document.getElementById('hq');
    hq.oninput = () => { q = hq.value; if (route().name === 'library') renderLibraryBody(); };
    hq.onkeydown = e => { if (e.key === 'Enter') { q = hq.value; go('#library'); } };
    document.getElementById('theme').onclick = () => { theme = theme === 'dark' ? 'light' : 'dark'; try { localStorage.setItem(K.theme, theme); } catch {} applyTheme(); header(route()); };
  }

  // ---------- home
  function home() {
    const n = counts(), total = ALL.length, todo = n.again + n.new;
    const pn = counts(problems), dn = counts(drills);
    const due = n.again ? `${plural(n.again, 'card')} to review first, then ${n.new} new.` : n.new ? `${n.new} new cards, problems first, then drills.` : 'Everything is known. Run through it again to keep it fresh.';
    return `<div class="page">
      <section class="hero"><div><p class="eyebrow">NeetCode 150 · Section ${esc(SEC.dir.split(' ')[0])}</p><h1>${esc(SEC.name)}</h1>
        <p class="lede">${SEC.overview ? SEC.overview.summary : ''}</p></div>
        <div class="mastery"><div class="big"><b>${n.known}</b><span>of ${total} cards known</span></div>
          <div class="bar3" aria-hidden="true"><i class="k" style="width:${100 * n.known / total}%"></i><i class="a" style="width:${100 * n.again / total}%"></i></div>
          <div class="legend"><span><i class="dot k"></i>${n.known} known</span><span><i class="dot a"></i>${n.again} to review</span><span><i class="dot"></i>${n.new} new</span></div></div></section>
      <section class="startall"><div><h2>Today's session</h2><p>${due}</p></div>
        <button class="btn" data-start="all">Start ${todo ? `with ${todo}` : 'again'} ${icon('arrowRight', 16)}</button></section>
      <section class="paths">
        <a class="path learn" href="#guide"><span class="pic">${icon('book', 20)}</span><h2>Learn the pattern</h2><p>The two loop styles, and five questions to ask before you write one.</p><span class="go">Read the guide ${icon('arrowRight', 15)}</span></a>
        <button class="path" data-start="problems"><span class="pic">${icon('layers', 20)}</span><h2>Practise problems</h2><p>${problems.length} problems. Recall the pattern, the approach and the code, one layer at a time.</p><span class="go">${pn.again ? `${pn.again} to review` : 'Start'} ${icon('arrowRight', 15)}</span></button>
        <button class="path drill" data-start="drills"><span class="pic">${icon('eye', 20)}</span><h2>Drill recognition</h2><p>${drills.length} problems in disguise. Pick which of the ${problems.length} each one really is.</p><span class="go">${dn.again ? `${dn.again} to review` : 'Start'} ${icon('arrowRight', 15)}</span></button>
      </section>
      <section><div class="section-h"><h2>Problems</h2><a href="#library">Open the library</a></div>
        <div class="table">${problems.map(p => `<div class="trow"><a class="trow-h" href="#card/${encodeURIComponent(p.id)}" style="text-decoration:none">
          <span class="num">${p.idx + 1}</span><span class="t">${esc(p.title)}</span><span class="p">${esc(p.pattern)}</span><span class="dr">${plural(p.looks.length, 'drill')}</span><span class="stc">${status(p)}</span><span class="chev">${icon('chevronRight', 18)}</span></a></div>`).join('')}</div></section>
    </div>`;
  }

  // ---------- guide
  function guide() {
    const o = SEC.overview || { title: SEC.name, html: '' };
    return `<div class="page guide"><p class="eyebrow">Pattern guide · ${esc(SEC.name)}</p><h1>${esc(o.title)}</h1><div class="body">${o.html}</div>
      <div class="btns"><button class="btn accent" data-start="problems">Practise the problems ${icon('arrowRight', 16)}</button><button class="btn" data-start="drills">Drill recognition</button></div></div>`;
  }

  // ---------- study and read views
  function leftPane(c, read) {
    const isDrill = c.type === 'drill';
    const n = S ? S.queue.length : 0;
    const bar = read
      ? `<div class="bar"><a class="btn small ghost" href="#library">${icon('arrowLeft', 16)} Library</a>${S ? `<a class="btn small ghost" href="#study">Back to your session</a>` : ''}</div>`
      : `<div class="bar"><button class="btn small ghost" data-act="exit">${icon('arrowLeft', 16)} Exit session</button><button class="btn small ghost" data-act="jump">Jump to… <kbd>J</kbd></button></div>`;
    const crumb = isDrill
      ? `<div class="crumb"><span class="kind drill">${icon('eye', 14)} Drill</span><span>A problem in disguise</span></div>`
      : `<div class="crumb"><span class="kind">${icon('target', 14)} Problem</span><span>${esc(SEC.name)}</span><span>·</span><b>Problem ${c.idx + 1} of ${problems.length}</b></div>`;
    let body;
    if (isDrill) body = `<h1 class="title">Which problem is this, really?</h1><div class="prob"><p>${c.story}</p></div>`;
    else {
      const atts = c.attempts || [];
      const subsLocked = !read && S.unlocked < 3;
      const tabNow = read ? readTab : S.tab, selSub = tabNow === 4 ? subIndex(c, read) : -1;
      body = `<h1 class="title">${esc(c.title)}</h1><div class="prob">${c.problem}</div>
        <div class="meta"><a class="link" href="${nc(c.slug)}" target="_blank" rel="noopener">Solve it on NeetCode ${icon('external', 15)}</a></div>
        ${read ? '' : `<details class="box" ${notes[c.id] ? 'open' : ''}><summary>${icon('pen', 17)} Write your approach first<span class="hint">Saved on this device</span><span class="chev">${icon('chevronRight', 16)}</span></summary>
          <textarea id="approach" placeholder="Which pattern, and why? What are l and r? When does the loop stop?" aria-label="Your approach"></textarea></details>`}
        ${atts.length ? `<div class="box subs"><div class="box-h">${icon('history', 17)} Your submissions · ${atts.length}${subsLocked ? `<span class="hint">${icon('lock', 13)} Opens with the Code layer</span>` : ''}</div>
          <div class="sublist">${atts.map((a, i) => [a, i]).reverse().map(([a, i]) => `<button class="subrow${selSub === i ? ' on' : ''}" data-sub="${i}" ${subsLocked ? 'disabled' : ''}>
            <b>${esc(a.name)}</b>${a.byHand ? '<span class="tag">added by hand</span>' : ''}<span class="note">${a.notes.length ? esc(a.notes[0]) : 'No notes'}</span>${icon('chevronRight', 15)}</button>`).join('')}</div></div>` : ''}`;
    }
    const session = read || !S ? '' : `<div class="session"><div class="row"><span>${{ all: "Today's session", problems: 'Problems', drills: 'Drills', pick: 'Practice' }[S.mode]}</span><b>Card ${S.pos + 1} of ${n}</b></div>
      <div class="segs">${S.queue.map((x, i) => `<i class="${i === S.pos ? 'c' : S.done.has(x.id) && i < S.pos ? (state(x) === 'known' ? 'k' : 'a') : ''}"></i>`).join('')}</div></div>`;
    return `<section class="left">${bar}${crumb}${body}${session}</section>`;
  }

  function subIndex(c, read) {
    const v = read ? readSub : S.sub;
    return v === null || v === undefined ? c.attempts.length - 1 : v;
  }
  const fmtTime = us => us >= 1000 ? `${(us / 1000).toFixed(us >= 10000 ? 0 : 1)} ms` : us >= 10 ? `${us.toFixed(0)} µs` : us >= 1 ? `${us.toFixed(1)} µs` : `${us.toFixed(2)} µs`;
  const fmtMem = kb => kb >= 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${kb.toFixed(kb >= 100 ? 0 : 1)} KB`;
  function perfChart(c, sel) {
    const rows = c.attempts.map((a, i) => [a, i]).filter(([a]) => a.bench);
    if (!rows.length) return '';
    const ok = rows.filter(([a]) => a.bench.correct);
    const best = Math.min(...(ok.length ? ok : rows).map(([a]) => a.bench.median));
    const top = Math.max(...rows.map(([a]) => a.bench.max));
    const m = (DATA.bench && DATA.bench.machine) || {}, n = (DATA.bench && DATA.bench.method && DATA.bench.method.samples) || 100;
    const label = b => {
      if (!b.correct) return '<em class="bad">wrong answer</em>';
      if (rows.length < 2) return '';
      const r = b.median / best;
      return r === 1 ? '<em class="best">fastest</em>' : r < 1.15 ? '<em>about the same</em>' : `<em>${r < 10 ? r.toFixed(1) : Math.round(r)}× slower</em>`;
    };
    return `<div class="perf"><div class="perf-h"><h3>Speed on this machine</h3><span>median time per call · lower is faster</span></div>
      ${rows.reverse().map(([a, i]) => {
        const b = a.bench, lo = 100 * b.min / top, hi = 100 * b.max / top;
        return `<button class="prow${i === sel ? ' on' : ''}" data-sub="${i}" title="fastest ${fmtTime(b.min)}, median ${fmtTime(b.median)}, slowest ${fmtTime(b.max)} over ${b.samples || n} runs">
          <span class="pl">${esc(a.name)}</span>
          <span class="ptrack" aria-hidden="true"><span class="pbar" style="width:${Math.max(1.5, 100 * b.median / top)}%"></span><span class="prange" style="left:${lo}%;width:${Math.max(.6, hi - lo)}%"></span></span>
          <span class="pv"><b>${fmtTime(b.median)}</b>${label(b)}</span><span class="pm">${fmtMem(b.peak_kb)}</span></button>`;
      }).join('')}
      <p class="perf-note">${n} timed runs each, on ${esc(m.cpu || 'this machine')} with Python ${esc(m.python || '')}${m.power === 'battery' ? ', on battery' : ''}. Inputs at the largest size the problem allows${c.benchBatch ? `, ${c.benchBatch.toLocaleString()} calls per run` : ''}. Memory is what the solution itself allocates. The thin line spans fastest to slowest run.</p></div>`;
  }
  function perfBlock(c, sel) {
    const rows = c.attempts.filter(a => a.bench);
    const ok = rows.filter(a => a.bench.correct);
    if (!rows.length) return c.performance ? `<section class="perfblock"><p class="eyebrow">Performance</p><div class="why">${c.performance}</div></section>` : '';
    const fast = ok.reduce((m, a) => (!m || a.bench.median < m.bench.median ? a : m), null) || rows[0];
    const slow = ok.reduce((m, a) => (!m || a.bench.median > m.bench.median ? a : m), null) || rows[0];
    const ratio = slow.bench.median / fast.bench.median;
    const x = r => (r < 10 ? r.toFixed(1) : Math.round(r)) + '×';
    const finding = rows.length === 1 ? `${esc(fast.name)} runs in ${fmtTime(fast.bench.median)} per call.`
      : ratio < 1.15 ? `${rows.length === 2 ? 'Both' : `All ${rows.length}`} submissions run at the same speed.`
      : `${esc(fast.name)} is ${x(ratio)} faster than ${esc(slow.name)}.`;
    const wrong = rows.filter(a => !a.bench.correct);
    const figs = [
      [fmtTime(fast.bench.median), rows.length > 1 ? `per call, ${esc(fast.name)} (fastest)` : 'per call'],
      rows.length > 1 ? (ratio < 1.15 ? ['Same', `speed for ${rows.length === 2 ? 'both' : `all ${rows.length}`} submissions, within 15%`] : [x(ratio), `slower: ${esc(slow.name)}, ${fmtTime(slow.bench.median).replace(' ', '\u00a0')} per call`]) : null,
      [fmtMem(fast.bench.peak_kb), 'memory the fastest version allocates'],
    ].filter(Boolean);
    return `<section class="perfblock"><p class="eyebrow">Performance</p><h2 class="finding">${finding}</h2>
      ${wrong.length ? `<p class="warnline">${icon('alert', 16)} ${wrong.map(a => esc(a.name)).join(', ')} returned different answers from the others.</p>` : ''}
      <div class="figs">${figs.map(([v, l]) => `<div class="fig"><b>${v}</b><span>${l}</span></div>`).join('')}</div>
      ${perfChart(c, sel)}
      ${c.performance ? `<div class="why"><h3>Why</h3>${c.performance}</div>` : ''}</section>`;
  }
  function subsView(c, read) {
    const atts = c.attempts, i = subIndex(c, read), a = atts[i];
    const hasChart = atts.some(x => x.bench); // chart rows select a submission, so the buttons are only for problems without one
    const runs = a.neetcode && a.neetcode.length ? `<div class="ncruns">${icon('target', 16)}<div><b>NeetCode runs you recorded</b>${a.neetcode.map(r => `<span>${r.ms != null ? `${r.ms} ms, beats ${r.msBeats}%` : ''}${r.ms != null && r.mb != null ? ' · ' : ''}${r.mb != null ? `${r.mb} MB, beats ${r.mbBeats}%` : ''}</span>`).join('')}<small>Noted in the next submission's comments</small></div></div>` : '';
    return `${perfBlock(c, i)}
      <section class="subsel"><div class="subsel-h"><h2>${esc(a.name)}</h2><span>${a.byHand ? 'added by hand · ' : ''}exactly as submitted to NeetCode</span></div>
      <div class="subchips" role="group" aria-label="Choose a submission" ${hasChart ? 'hidden' : ''}>${atts.map((x, j) => [x, j]).reverse().map(([x, j]) => `<button class="chip${j === i ? ' on' : ''}" data-sub="${j}" aria-pressed="${j === i}">${esc(x.name)}</button>`).join('')}</div>
      ${runs}
      ${a.notes.length ? `<div class="notes-code"><div class="nc-h">${icon('pen', 14)} Your comments in this submission</div><pre>${a.notes.map(esc).join('\n')}</pre></div>` : ''}
      <div class="code"><pre><code>${a.code}</code></pre></div></section>`;
  }
  function layer(c, i) {
    if (i === 0) return `<p class="answer-name">${esc(c.pattern)}</p><p class="lede">${c.generic}</p>
      ${c.diagram ? `<figure>${c.diagram}<figcaption>${c.caption}</figcaption></figure>` : ''}
      ${c.fit ? `<h3>Why it fits</h3>${c.fit}` : ''}${c.recognise ? `<h3>Spot it next time</h3>${c.recognise}` : ''}`;
    if (i === 1) return `<h3>The plan</h3>${c.solution}${c.complexity ? `<h3>Complexity</h3>${c.complexity}` : ''}`;
    if (i === 2) return c.code;
    return `<div class="traps">${c.traps}</div>`;
  }

  function rightProblem(c, read) {
    const unlocked = read ? LAYERS.length : S.unlocked, tab = read ? readTab : S.tab;
    const subsOpen = read || unlocked >= 3;
    const subsTab = c.attempts.length ? `<span class="tabsep" aria-hidden="true"></span><button class="tab" role="tab" data-tab="4" aria-selected="${tab === 4}" ${subsOpen ? '' : 'disabled'} title="${subsOpen ? 'Your submissions' : 'Opens with the Code layer'}">${icon(subsOpen ? 'history' : 'lock', 15)}Submissions</button>` : '';
    const tabs = `<div class="tabs" role="tablist">${LAYERS.map(([t], i) => {
      const open = i < unlocked, next = !read && i === unlocked;
      return `<button class="tab" role="tab" data-tab="${i}" aria-selected="${open && i === tab}" ${open || next ? '' : 'disabled'} title="${open ? t : next ? `Reveal ${t}` : 'Reveal the earlier layers first'}">${open ? `<span class="n">${icon('check', 12)}</span>` : icon('lock', 15)}${t}</button>`;
    }).join('')}${subsTab}</div>`;
    if (!unlocked) {
      return `<section class="rp collapsed"><div class="sheet-handle"></div>${tabs}<div class="pane"><div class="prompt">
        <h2>What pattern solves this?</h2><p>Say it out loud, or write it on the left. The answer opens one layer at a time, so you can stop as soon as you are sure.</p>
        <ol class="layers">${LAYERS.map(([t, ic, d]) => `<li>${icon(ic, 18)}${d}<span>${t}</span></li>`).join('')}</ol>
        <div><button class="btn primary" data-act="reveal">${icon('eye', 18)} Reveal the pattern <kbd>Space</kbd></button></div></div></div>
        <div class="foot phone-only"><button class="btn primary" data-act="reveal">${icon('eye', 18)} Reveal the pattern</button></div></section>`;
    }
    const next = !read && tab !== 4 && unlocked < LAYERS.length && tab === unlocked - 1
      ? `<button class="btn small nextlayer" data-act="reveal">Next layer: ${LAYERS[unlocked][0]} ${icon('arrowRight', 15)} <kbd>Space</kbd></button>` : '';
    const foot = read
      ? `<div class="foot"><span class="q">Reading mode: nothing is scored.</span><button class="btn small" data-practise="${esc(c.id)}">Practise this card</button></div>`
      : `<div class="foot"><span class="q">Did you name the pattern before revealing?</span>
         <button class="btn again" data-rate="0">${icon('again', 17)} Again <kbd>1</kbd></button><button class="btn got" data-rate="1">${icon('check', 17)} Got it <kbd>2</kbd></button></div>`;
    return `<section class="rp${peek ? ' peek' : ''}"><button class="sheet-handle" data-act="sheet" aria-label="${peek ? 'Show the answer' : 'Hide the answer to reread the problem'}"></button>${tabs}<div class="pane" id="pane">${tab === 4 ? subsView(c, read) : layer(c, tab)}${next}</div>${foot}</section>`;
  }

  function rightDrill(c, read) {
    const picked = read ? -1 : S.picked, L = 'ABCDEF';
    const answered = picked !== null;
    const opts = problems.map((p, i) => {
      let cls = '';
      if (answered) { if (p === c.parent) cls = 'right'; else if (i === picked) cls = 'wrong'; }
      return `<button class="opt ${cls}" data-pick="${i}" ${answered ? 'disabled' : ''}><span class="l">${L[i] || i + 1}</span>${esc(p.title)}</button>`;
    }).join('');
    const tabs = `<div class="tabs"><button class="tab" aria-selected="true">${answered ? `<span class="n">${icon('check', 12)}</span>` : icon('target', 16)}Match it</button></div>`;
    if (!answered) {
      return `<section class="rp inline">${tabs}<div class="pane"><div class="prompt">
        <h2>Pick the problem it matches</h2><p>All ${problems.length} are ${esc(SEC.name.toLowerCase())}. The test is spotting which one is underneath the story.</p>
        <div class="opts">${opts}</div><div><button class="btn" data-act="reveal">Not sure, show me <kbd>Space</kbd></button></div></div></div></section>`;
    }
    const right = picked >= 0 && problems[picked] === c.parent;
    const verdict = `<div class="verdict ${right || read || picked < 0 ? '' : 'miss'}">${icon(right ? 'check' : 'target', 20)}<div><b>${right ? 'Right: it is' : 'It is'} ${esc(c.parent.title)}.</b><p>${c.why}</p></div></div>`;
    const foot = read
      ? `<div class="foot"><span class="q">Reading mode: nothing is scored.</span><button class="btn small" data-practise="${esc(c.id)}">Practise this drill</button></div>`
      : `<div class="foot"><span class="q">${right ? 'Right first time.' : picked < 0 ? 'You asked to see it.' : `You picked <b>${esc(problems[picked].title)}</b>.`}</span>
         <button class="btn again" data-rate="0">${icon('again', 17)} Again <kbd>1</kbd></button><button class="btn got" data-rate="1">${icon('check', 17)} Got it <kbd>2</kbd></button></div>`;
    return `<section class="rp inline">${tabs}<div class="pane">${verdict}
      <p class="answer-name" style="font-size:28px">${esc(c.parent.pattern)}</p><p class="lede">${c.parent.generic}</p>
      <div class="opts">${opts}</div><a class="link" href="#card/${encodeURIComponent(c.parent.id)}">Open ${esc(c.parent.title)} ${icon('arrowRight', 15)}</a></div>${foot}</section>`;
  }

  function studyView(c, read) {
    return `<div class="split${c.type === 'drill' ? ' drill' : ''}">${leftPane(c, read)}${c.type === 'drill' ? rightDrill(c, read) : rightProblem(c, read)}</div>`;
  }

  // ---------- summary
  function summary() {
    if (!S) return home();
    const missed = [...S.missed].map(id => byId.get(id));
    const got = [...S.done].filter(id => !S.missed.has(id)).length;
    return `<div class="summary"><p class="eyebrow">${esc(SEC.name)}</p><h1>Session done</h1>
      <p class="lede" style="color:var(--ink2)">${missed.length ? 'Redo the cards you marked Again while they are still fresh.' : 'Nothing to redo. Come back tomorrow, or run it again.'}</p>
      <div class="stats"><div><b>${got}</b><span>Got it</span></div><div><b>${missed.length}</b><span>Again</span></div></div>
      ${missed.length ? `<ul>${missed.map(c => `<li>${esc(c.type === 'drill' ? `Drill: ${c.label}` : c.title)}</li>`).join('')}</ul>` : ''}
      <div class="btns">${missed.length ? `<button class="btn accent" data-redo>Redo the ${missed.length} missed</button>` : ''}
        <button class="btn" data-start="all">Study everything again</button><a class="btn ghost" href="#home">Home</a></div></div>`;
  }

  // ---------- library
  function library() {
    const n = counts();
    return `<div class="page"><p class="eyebrow">Library · ${esc(SEC.name)}</p><h1>Every card</h1>
      <p class="sub">${problems.length} problems and ${drills.length} drills. Each drill is one of these problems, retold; drills stay face down here.</p>
      <div class="libtools"><label class="search">${icon('search', 18)}<input id="lq" type="search" placeholder="Search problems, patterns, traps" aria-label="Search the library" value="${esc(q)}"></label>
        <div class="seg" role="group" aria-label="Show">${[['all', 'All'], ['problems', 'Problems'], ['drills', 'Drills'], ['review', `Needs review${n.again ? ` · ${n.again}` : ''}`]].map(([k, t]) => `<button data-filter="${k}" aria-pressed="${libFilter === k}">${t}</button>`).join('')}</div></div>
      <div id="libbody"></div></div>`;
  }
  function matches(c) {
    if (!q.trim()) return true;
    const s = q.trim().toLowerCase();
    const text = c.type === 'drill' ? `${c.label} ${strip(c.story)}` : `${c.title} ${c.pattern} ${strip(c.problem)} ${strip(c.fit)} ${strip(c.traps)} ${strip(c.solution)}`;
    return text.toLowerCase().includes(s);
  }
  function drillRow(d, showParent) {
    return `<button class="drow" data-practise="${esc(d.id)}"><span class="tag">Drill</span>${esc(d.label)}${showParent ? '' : ''}${status(d)}</button>`;
  }
  function renderLibraryBody() {
    const el = document.getElementById('libbody');
    if (!el) return;
    let html = '';
    if (libFilter === 'drills' || libFilter === 'review') {
      const list = (libFilter === 'drills' ? shuffled : ALL.filter(c => state(c) === 'again')).filter(matches);
      html = list.length ? `<div class="table"><div class="drows" style="padding:10px">${list.map(c => c.type === 'drill' ? drillRow(c)
        : `<a class="drow" href="#card/${encodeURIComponent(c.id)}" style="text-decoration:none"><span class="tag" style="color:var(--accent-ink);background:var(--accent-tint)">Problem</span>${esc(c.title)}${status(c)}</a>`).join('')}</div></div>`
        : `<div class="table"><p class="empty">${libFilter === 'review' ? 'Nothing marked Again. Cards you miss will collect here.' : 'No drills match.'}</p></div>`;
    } else {
      const rows = problems.filter(p => matches(p) || p.looks.some(l => matches(byId.get(l.id))));
      html = rows.length ? `<div class="table"><div class="thead"><span>#</span><span>Problem</span><span>Pattern</span><span>Drills</span><span>Status</span><span></span></div>
        ${rows.map(p => {
          const open = openRows.has(p.id) || (q.trim() && libFilter === 'all');
          const ds = libFilter === 'problems' ? [] : drills.filter(d => d.parent === p && matches(d));
          return `<div class="trow ${open ? 'open' : ''}"><button class="trow-h" data-row="${esc(p.id)}" aria-expanded="${!!open}">
            <span class="num">${p.idx + 1}</span><span class="t">${esc(p.title)}</span><span class="p">${esc(p.pattern)}</span><span class="dr">${plural(p.looks.length, 'drill')}</span><span class="stc">${status(p)}</span><span class="chev">${icon('chevronRight', 18)}</span></button>
            ${open ? `<div class="rowacts"><a class="btn small" href="#card/${encodeURIComponent(p.id)}">${icon('book', 16)} Read the card</a><button class="btn small" data-practise="${esc(p.id)}">Practise it</button></div>
              ${ds.length ? `<div class="drows">${ds.map(d => drillRow(d)).join('')}</div>` : ''}` : ''}</div>`;
        }).join('')}</div>` : `<div class="table"><p class="empty">No cards match “${esc(q)}”.</p></div>`;
    }
    el.innerHTML = html;
  }

  // ---------- jump dialog
  function openJump() {
    const dlg = document.getElementById('jump');
    dlg.innerHTML = `<div class="dlg-h"><h2>Jump to a card</h2><button class="iconbtn" data-close aria-label="Close">${icon('x', 18)}</button></div>
      <div class="dlg-list">${S.queue.map((c, i) => `<button data-jump="${i}" aria-current="${i === S.pos}"><span class="n">${i + 1}</span>${c.type === 'drill' ? `<span class="tag">Drill</span>${esc(c.label)}` : esc(c.title)}${status(c)}</button>`).join('')}</div>`;
    dlg.showModal();
    dlg.querySelector('[aria-current=true]')?.focus();
  }

  // ---------- render
  const app = document.getElementById('app');
  function render(scrollTop = false) {
    const r = route();
    header(r);
    let html;
    if (r.name === 'guide') html = guide();
    else if (r.name === 'library') html = library();
    else if (r.name === 'card' && byId.has(r.arg)) html = studyView(byId.get(r.arg), true);
    else if (r.name === 'study') { if (!S) { start('all'); return; } html = studyView(cur(), false); }
    else if (r.name === 'done') html = summary();
    else html = home();
    app.innerHTML = html;
    if (r.name === 'library') {
      renderLibraryBody();
      const lq = document.getElementById('lq');
      lq.oninput = () => { q = lq.value; document.getElementById('hq').value = q; renderLibraryBody(); };
    }
    const ta = document.getElementById('approach');
    if (ta) { ta.value = notes[cur().id] || ''; ta.oninput = () => { notes[cur().id] = ta.value; save(K.notes, notes); }; }
    for (const box of app.querySelectorAll('.pane .code')) {
      const pre = box.querySelector('pre');
      const lines = pre.textContent.replace(/\n$/, '').split('\n').length;
      const gutter = document.createElement('pre');
      gutter.className = 'gutter'; gutter.setAttribute('aria-hidden', 'true');
      gutter.textContent = Array.from({ length: lines }, (_, k) => k + 1).join('\n');
      box.classList.add('numbered'); box.insertBefore(gutter, pre);
      const b = document.createElement('button');
      b.className = 'copy'; b.innerHTML = `${icon('copy', 14)} Copy`;
      b.onclick = async () => { try { await navigator.clipboard.writeText(pre.textContent); b.innerHTML = `${icon('check', 14)} Copied`; } catch { b.textContent = 'Select to copy'; } };
      box.prepend(b);
    }
    if (scrollTop) { window.scrollTo(0, 0); app.querySelector('.left')?.scrollTo(0, 0); }
    app.querySelector('.tab[aria-selected=true]')?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const pane = document.getElementById('pane');
    if (pane && !scrollTop) pane.scrollTo(0, 0);
  }

  // ---------- events (one delegated handler)
  document.addEventListener('click', e => {
    const t = e.target.closest('button, a');
    if (!t) return;
    const d = t.dataset;
    if (d.start) { start(d.start); }
    else if (d.practise !== undefined) { start('pick', [d.practise]); }
    else if (d.redo !== undefined) { start('pick', [...S.missed]); }
    else if (d.rate !== undefined) { rate(d.rate === '1'); }
    else if (d.pick !== undefined) { pick(+d.pick); }
    else if (d.sub !== undefined) {
      if (route().name === 'card') { readTab = 4; readSub = +d.sub; render(); }
      else if (S && S.unlocked >= 3) { S.tab = 4; S.sub = +d.sub; render(); }
    }
    else if (d.tab !== undefined) {
      const i = +d.tab;
      if (route().name === 'card') { readTab = i; render(); }
      else if (i === 4) { if (S.unlocked >= 3) { S.tab = 4; render(); } }
      else if (i < S.unlocked) { S.tab = i; render(); }
      else if (i === S.unlocked) revealNext();
    }
    else if (d.act === 'reveal') revealNext();
    else if (d.act === 'sheet') { peek = !peek; render(); }
    else if (d.act === 'exit') go('#home');
    else if (d.act === 'jump') openJump();
    else if (d.row) { openRows.has(d.row) ? openRows.delete(d.row) : openRows.add(d.row); renderLibraryBody(); }
    else if (d.filter) { libFilter = d.filter; render(); }
    else if (d.jump !== undefined) { document.getElementById('jump').close(); S.pos = +d.jump; resetCard(); render(true); }
    else if (d.close !== undefined) { document.getElementById('jump').close(); }
  });

  document.addEventListener('keydown', e => {
    const tag = e.target.tagName;
    const typing = tag === 'INPUT' || tag === 'TEXTAREA';
    if (e.key === '/' && !typing) { e.preventDefault(); document.getElementById('hq')?.focus(); return; }
    if (typing || e.altKey || e.ctrlKey || e.metaKey || document.getElementById('jump').open) return;
    if (route().name !== 'study' || !S || !cur()) return;
    const c = cur(), answered = c.type === 'drill' ? S.picked !== null : S.unlocked > 0;
    const onButton = tag === 'BUTTON' || tag === 'A';
    if (e.key === ' ' || (e.key === 'Enter' && !onButton)) { e.preventDefault(); revealNext(); }
    else if (answered && e.key === '1') rate(false);
    else if (answered && e.key === '2') rate(true);
    else if (c.type === 'drill' && /^[a-f]$/i.test(e.key)) pick('abcdef'.indexOf(e.key.toLowerCase()));
    else if (e.key === 'ArrowLeft') move(-1);
    else if (e.key === 'ArrowRight') move(1);
    else if (e.key === 'j' || e.key === 'J') openJump();
  });

  window.addEventListener('hashchange', () => { readTab = 0; readSub = null; peek = false; render(true); });
  render();
}
