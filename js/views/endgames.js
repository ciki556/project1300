// Endgame Trainer: theoretical positions to play out against perfect defence.
import { h, loadJSON } from '../util.js';
import { store, touchToday } from '../store.js';
import { PlaySession } from '../play.js';
import { loadBook, citeChip } from './book.js';

export async function render(main, args) {
  const [data, book] = await Promise.all([loadJSON('data/endgames.json'), loadBook()]);
  const all = data.groups.flatMap(g => g.items);
  let session = null;
  const wrap = h('div', { class: 'wrap' });
  const done = () => all.filter(it => store.get('eg.' + it.id, 0) === 2).length;
  const head = h('div', { class: 'hero' });
  const list = h('div', { class: 'list' });
  const stage = h('div');
  const layout = h('div', { style: { display: 'grid', gridTemplateColumns: 'minmax(230px, 290px) minmax(0, 1fr)', gap: '18px', alignItems: 'start' } }, list, stage);
  wrap.append(head, layout);
  main.append(wrap);
  if (window.matchMedia('(max-width: 900px)').matches) layout.style.gridTemplateColumns = '1fr';

  function drawHead() {
    head.textContent = '';
    head.append(h('h1', null, 'Endgame Trainer'),
      h('p', { class: 'muted', style: { marginBottom: '10px' } }, 'Each position is a piece of endgame theory from the book. You play it out; the other side defends with the tablebase (perfect play, needs internet) or Stockfish. A position counts as mastered after a clean run — no slips, no hints.'),
      h('div', { class: 'bar' }, h('i', { style: { width: (100 * done() / all.length) + '%' } })),
      h('div', { class: 'small muted', style: { marginTop: '6px' } }, `${done()} of ${all.length} mastered`));
  }
  function drawList(activeId) {
    list.textContent = '';
    for (const g of data.groups) {
      list.append(h('div', { class: 'grp' }, g.title));
      for (const it of g.items) {
        const st = store.get('eg.' + it.id, 0);
        list.append(h('div', { class: 'it' + (it.id === activeId ? ' on' : ''), onclick: () => { location.hash = '#/endgames/' + it.id; } },
          h('span', { class: 'st' + (st === 2 ? ' done' : st === 1 ? ' part' : '') }, st === 2 ? '✓' : st === 1 ? '~' : ''),
          h('span', null, it.title), h('span', { class: 'spacer' }),
          h('span', { class: 'pill ' + (it.goal === 'draw' ? 'b' : 'g') }, it.goal === 'draw' ? 'hold' : it.goal === 'mate' ? 'mate' : 'win')));
      }
    }
  }
  function open(it) {
    session?.destroy();
    stage.textContent = '';
    const card = h('div', { class: 'card' });
    const cap = h('div', { class: 'cap muted small', style: { marginBottom: '12px' } });
    if (it.about) cap.append(h('span', { html: it.about + ' ' }));
    (it.cites || []).forEach(c => cap.append(citeChip(book, c)));
    if (it.chapter) cap.append(' · ', h('a', { href: '#/book/' + it.chapter }, 'Read the chapter'));
    card.append(h('h2', { style: { marginTop: 0 } }, it.title), cap);
    stage.append(card);
    session = new PlaySession(card, it, {
      onDone: r => {
        store.set('eg.' + it.id, r.clean ? 2 : Math.max(1, store.get('eg.' + it.id, 0)));
        touchToday('endgame');
        drawHead(); drawList(it.id);
        const i = all.indexOf(it);
        if (all[i + 1] && !card.querySelector('.nextbtn')) card.append(h('div', { class: 'controls' }, h('a', { class: 'btn nextbtn', href: '#/endgames/' + all[i + 1].id }, 'Next position ▶')));
      },
    });
    drawList(it.id);
  }
  drawHead();
  const first = all.find(it => it.id === args[0]) || all.find(it => store.get('eg.' + it.id, 0) !== 2) || all[0];
  open(first);
  return () => session?.destroy();
}
