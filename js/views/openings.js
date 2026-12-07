// Openings hub: every opening and line, what you have learned, and a review queue of lines that are due.
import { h } from '../util.js';
import { loadOpenings, LineDrill, drillSides, progress, learned, isDue, sideName } from '../openings.js';

function dot(lineId, s) {
  const p = progress(lineId, s);
  const cls = learned(lineId, s) ? 'learned' : p ? 'started' : '';
  const due = p && isDue(lineId, s) ? ' due' : '';
  const title = !p ? 'not drilled yet' : learned(lineId, s) ? `learned · next review ${p.due}` : `${p.clean} clean runs of ${p.runs}`;
  return h('a', { class: `lp-dot ${cls}${due}`, href: `#/train/${lineId}/${s}`, title: `${sideName(s)}: ${title}` }, s === 'w' ? 'W' : 'B');
}

function queue(data) {
  const all = Object.values(data.lines).flatMap(l => drillSides(l).map(s => ({ l, s })));
  const due = all.filter(({ l, s }) => progress(l.id, s) && isDue(l.id, s));
  const fresh = all.filter(({ l, s }) => !progress(l.id, s));
  return { all, due, fresh };
}

function hub(main, data) {
  const wrap = h('div', { class: 'wrap' });
  const q = queue(data);
  const nLearned = q.all.filter(({ l, s }) => learned(l.id, s)).length;
  wrap.append(h('div', { class: 'hero' },
    h('div', { class: 'row' },
      h('div', { style: { flex: '1 1 420px' } }, h('h1', null, 'Openings'),
        h('p', { class: 'muted', style: { margin: 0 } }, `${Object.keys(data.openings).length} openings, ${Object.keys(data.lines).length} lines. Click W or B next to a line to practise it move by move: in Learn mode each move is explained before you play it; in Practice mode you play from memory, and a mistake shows the right move with an arrow and the reason. The chapters have the full move-by-move explanations. A line counts as learned after two clean runs; after that it comes back for review at growing intervals.`)),
      h('div', { class: 'center' }, h('div', { class: 'stat' }, nLearned, h('small', null, ' / ' + q.all.length)), h('div', { class: 'label' }, 'line-sides learned'))),
    h('div', { class: 'row', style: { marginTop: '14px' } },
      h('a', { class: 'btn' + (q.due.length ? '' : ' sec'), href: '#/train/review' }, q.due.length ? `Review ${q.due.length} due line${q.due.length === 1 ? '' : 's'}` : 'Nothing due — review anyway'),
      q.fresh.length ? h('a', { class: 'btn sec', href: `#/train/${q.fresh[0].l.id}/${q.fresh[0].s}` }, 'Learn a new line') : null,
      h('span', { class: 'small muted' }, 'W / B = drill as White / Black. Green = learned, brown = started, gold ring = due.'))));
  const yoursText = y => [y.w.n ? `as White ${y.w.n} (${y.w.w}–${y.w.l})` : '', y.b.n ? `as Black ${y.b.n} (${y.b.w}–${y.b.l})` : ''].filter(Boolean).join(' · ');
  const ops = Object.values(data.openings);
  const sections = [['⭐ From your games', 'The openings you meet most in your own chess.com games, most frequent first. Start here.', ops.filter(o => o.featured)],
    ['More openings', '', ops.filter(o => !o.featured)]];
  for (const [title, blurb, list] of sections) {
    if (!list.length) continue;
    wrap.append(h('h2', { style: { margin: '22px 0 4px' } }, title), blurb ? h('p', { class: 'muted', style: { margin: '0 0 12px' } }, blurb) : null);
  for (const op of list) {
    const card = h('div', { class: 'op-card' + (op.featured ? ' featured' : '') },
      h('div', { class: 'row' }, h('h2', { style: { margin: 0 } }, op.name), h('span', { class: 'muted' }, op.movesText), h('span', { class: 'spacer' }),
        h('span', { class: 'pill ' + (op.side === 'w' ? '' : 'b') }, op.side === 'w' ? 'played by White' : 'played by Black'),
        h('a', { class: 'btn sm', href: '#/book/' + op.chapter }, 'Study the chapter')));
    if (op.yours && op.yours.n) card.append(h('div', { class: 'yours-tag' + (op.featured ? ' featured' : '') }, (op.featured ? '⭐ From your games: ' : 'In your games: ') + `${op.yours.n} games — ` + yoursText(op.yours)));
    const lines = h('div', { class: 'lines' });
    for (const id of op.lines) {
      const l = data.lines[id];
      const sides = drillSides(l);
      lines.append(h('div', { class: 'op-line' },
        h('a', { class: 'nm', href: `#/book/${op.chapter}`, onclick: () => setTimeout(() => document.getElementById('line-' + id)?.scrollIntoView({ block: 'start' }), 400) }, l.name),
        l.trap ? h('span', { class: 'pill r' }, 'trap') : null,
        h('span', { class: 'small dim' }, `${Math.ceil(l.main.length / 2)} moves`),
        ...sides.map(s => dot(id, s))));
    }
    card.append(lines);
    wrap.append(card);
  }
  }
  main.append(wrap);
}

function drillPage(main, data, items, title) {
  const wrap = h('div', { class: 'wrap' });
  const head = h('div', { class: 'row', style: { marginBottom: '12px' } });
  const stage = h('div', { class: 'card' });
  wrap.append(head, stage);
  main.append(wrap);
  let i = 0, cur = null, clean = 0;
  const show = () => {
    cur?.destroy();
    stage.textContent = '';
    head.textContent = '';
    if (i >= items.length) {
      head.append(h('a', { class: 'btn ghost sm', href: '#/openings' }, '← Openings'), h('h2', { style: { margin: 0 } }, title));
      stage.append(h('h2', { style: { marginTop: 0 } }, 'Done'), h('p', null, `${items.length} line${items.length === 1 ? '' : 's'}, ${clean} without a mistake.`),
        h('a', { class: 'btn', href: '#/openings' }, 'Back to Openings'));
      return;
    }
    const { l, s } = items[i];
    const op = data.openings[l.opening];
    head.append(h('a', { class: 'btn ghost sm', href: '#/openings' }, '← Openings'), h('h2', { style: { margin: 0 } }, title),
      h('span', { class: 'spacer' }), items.length > 1 ? h('span', { class: 'pill' }, `${i + 1} / ${items.length}`) : null,
      h('a', { class: 'btn sec sm', href: '#/book/' + op.chapter }, 'Study ' + op.name));
    stage.append(h('div', { class: 'label', style: { marginBottom: '8px' } }, op.name));
    cur = new LineDrill(stage, l, s, {
      onExit: () => { location.hash = '#/book/' + op.chapter; },
      nextLabel: items.length > 1 ? 'Next line ▶' : null,
      onDone: m => { if (m === 0) clean++; if (items.length > 1) { i++; show(); } },
    });
  };
  show();
  return () => cur?.destroy();
}

export async function render(main, args) {
  const data = await loadOpenings();
  if (args[0] === 'drill' && data.lines[args[1]]) {
    const l = data.lines[args[1]];
    const s = drillSides(l).includes(args[2]) ? args[2] : drillSides(l)[0];
    return drillPage(main, data, [{ l, s }], `Drill · ${l.name}`);
  }
  if (args[0] === 'review') {
    const q = queue(data);
    const items = (q.due.length ? q.due : q.all.filter(({ l, s }) => progress(l.id, s))).slice(0, 10);
    if (items.length) return drillPage(main, data, items, 'Review');
  }
  if (args[0] === 'new') {
    const q = queue(data);
    if (q.fresh.length) return drillPage(main, data, q.fresh.slice(0, 1), 'New line');
  }
  hub(main, data);
  return null;
}
