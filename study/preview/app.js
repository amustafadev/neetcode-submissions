{
  const $ = id => document.getElementById(id);
  const pairs = [...document.querySelectorAll('.pair')];
  const overviews = [...document.querySelectorAll('.overview')];
  const KEY_DONE = 'nc-reviewed-v2', KEY_THEME = 'nc-theme-v1';

  // Marks are keyed by card ID, so adding cards later does not shift them.
  let reviewed = new Set(), savedTheme = null;
  try {
    reviewed = new Set(JSON.parse(localStorage.getItem(KEY_DONE) || '[]'));
    savedTheme = localStorage.getItem(KEY_THEME);
  } catch {}

  function setTheme(t) {
    document.documentElement.dataset.theme = t;
    for (const c of document.querySelectorAll('.card')) c.classList.toggle('nightMode', t === 'dark');
    try { localStorage.setItem(KEY_THEME, t); } catch {}
  }
  setTheme(savedTheme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'));
  $('theme').onclick = () => setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');

  let current = 0, revealed = false, browse = false, overviewSection = null;
  const info = pairs.map(p => ({ id: p.dataset.id, type: p.dataset.type, label: p.dataset.label, section: p.dataset.section }));
  const sections = [...new Set(info.map(c => c.section))];

  // Side list (desktop) and jump menu (phone).
  const nav = $('nav'), jump = $('jump');
  const button = (label, fn, cls = '') => {
    const b = document.createElement('button');
    b.className = cls; b.onclick = fn; b.append(label);
    return b;
  };
  const navButtons = [], ovButtons = {};
  for (const s of sections) {
    if (sections.length > 1) {
      const g = document.createElement('div');
      g.className = 'eyebrow group'; g.textContent = s; nav.append(g);
    }
    ovButtons[s] = button('▤  Section overview', () => { overviewSection = s; browse = false; render(true); });
    nav.append(ovButtons[s]);
    const og = document.createElement('optgroup'); og.label = s; jump.append(og);
    const o = document.createElement('option'); o.value = 'ov:' + s; o.textContent = 'Section overview'; og.append(o);
    info.forEach((c, i) => {
      if (c.section !== s) return;
      const num = document.createElement('span');
      num.className = 'num'; num.textContent = String(i + 1).padStart(2, '0');
      const done = document.createElement('span'); done.className = 'done';
      const b = button(num, () => go(i), c.type === 'spot' ? 'spot' : '');
      b.append(document.createTextNode(c.label), done);
      nav.append(b); navButtons[i] = b;
      const opt = document.createElement('option'); opt.value = i; opt.textContent = (i + 1) + '. ' + c.label; og.append(opt);
    });
  }
  jump.onchange = () => {
    const v = jump.value;
    if (v.startsWith('ov:')) { overviewSection = v.slice(3); browse = false; render(true); }
    else go(+v);
  };

  function eligible() {
    const f = $('filter').value;
    return info.map((_, i) => i).filter(i => f === 'all' || info[i].type === f);
  }
  function go(i) {
    if (!eligible().includes(i)) $('filter').value = 'all';
    current = i; overviewSection = null; browse = false; revealed = false; render(true);
  }

  function render(scroll = false) {
    const ids = eligible();
    if (!ids.includes(current)) current = ids[0];
    const c = info[current], onOverview = overviewSection !== null;
    $('grid').classList.toggle('browse', browse);
    overviews.forEach(o => { o.hidden = !(browse || o.dataset.section === overviewSection); });
    pairs.forEach((p, i) => {
      p.hidden = onOverview || !ids.includes(i) || (!browse && i !== current);
      p.children[1].hidden = !browse && !revealed;
    });
    $('actions').hidden = onOverview || browse;
    document.querySelector('.hint').hidden = onOverview || browse;
    $('heading').textContent = onOverview ? 'Section overview' : browse ? 'Card library' : `Card ${ids.indexOf(current) + 1} of ${ids.length}`;
    $('context').textContent = onOverview ? 'Reference' : browse ? 'Browse deck' : c.type === 'solve' ? 'Solve a problem' : 'Recognize the pattern';
    $('mode').textContent = browse ? 'Study mode' : 'Browse all';
    $('reveal').hidden = revealed; $('again').hidden = !revealed; $('known').hidden = !revealed;
    $('prev').disabled = ids.indexOf(current) === 0;
    $('next').disabled = ids.indexOf(current) === ids.length - 1;

    const deck = onOverview ? overviewSection : c.section;
    const inDeck = info.filter(x => x.section === deck);
    $('deck').textContent = deck;
    $('meta').textContent = `${inDeck.filter(x => x.type === 'solve').length} problems · ${inDeck.filter(x => x.type === 'spot').length} recognition cards`;
    for (const s in ovButtons) ovButtons[s].classList.toggle('active', overviewSection === s);
    navButtons.forEach((b, i) => {
      b.classList.toggle('active', !browse && !onOverview && i === current);
      b.querySelector('.done').textContent = reviewed.has(info[i].id) ? '✓' : '';
    });
    jump.value = onOverview ? 'ov:' + overviewSection : String(current);
    const n = info.filter(x => reviewed.has(x.id)).length;
    $('bar').style.width = (100 * n / info.length) + '%';
    $('progress').textContent = `${n} / ${info.length} reviewed`;
    if (scroll) window.scrollTo({ top: 0, behavior: 'instant' });
  }

  function move(d) {
    const ids = eligible(), n = ids.indexOf(current) + d;
    if (n < 0 || n >= ids.length) return;
    current = ids[n]; revealed = false; render(true);
  }
  function reveal() {
    revealed = true; render();
    pairs[current].children[1].scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function rate(known) {
    if (known) reviewed.add(info[current].id); else reviewed.delete(info[current].id);
    try { localStorage.setItem(KEY_DONE, JSON.stringify([...reviewed])); } catch {}
    if ($('next').disabled) { revealed = false; render(true); } else move(1);
  }

  $('reveal').onclick = reveal;
  $('prev').onclick = () => move(-1);
  $('next').onclick = () => move(1);
  $('again').onclick = () => rate(false);
  $('known').onclick = () => rate(true);
  $('mode').onclick = () => { browse = !browse; overviewSection = null; revealed = false; render(true); };
  $('filter').onchange = () => { overviewSection = null; revealed = false; render(true); };
  document.addEventListener('keydown', e => {
    if (browse || overviewSection !== null || /BUTTON|SELECT|INPUT|TEXTAREA/.test(e.target.tagName) || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.code === 'Space' && !revealed) { e.preventDefault(); reveal(); }
    if (e.key === 'ArrowLeft') move(-1);
    if (e.key === 'ArrowRight') move(1);
  });

  // Copy button on every code block.
  for (const c of document.querySelectorAll('.code')) {
    const head = document.createElement('div');
    head.className = 'code-head'; head.textContent = 'PYTHON';
    const b = document.createElement('button');
    b.textContent = 'Copy code';
    b.onclick = async () => {
      try {
        await navigator.clipboard.writeText(c.querySelector('pre').textContent);
        b.textContent = 'Copied'; setTimeout(() => (b.textContent = 'Copy code'), 1200);
      } catch { b.textContent = 'Select the code to copy'; }
    };
    head.append(b); c.prepend(head);
  }
  render();
}
