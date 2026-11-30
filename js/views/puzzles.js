// Puzzles from the Lichess puzzle database (CC0), grouped by what they train.
import { h, loadJSON, pick } from '../util.js';
import { store, touchToday } from '../store.js';
import { solveBoard } from '../widgets.js';

const START_RATING = 1000;

export function puzzleRating() { return Math.round(store.get('pz.rating', START_RATING)); }

function choose(list, target, seen) {
  const fresh = list.filter(p => seen[p[0]] === undefined);
  const pool = (fresh.length >= 8 ? fresh : list).slice().sort((a, b) => Math.abs(a[3] - target) - Math.abs(b[3] - target));
  return pick(pool.slice(0, 10));
}

function record(p, catId, firstTry) {
  const r = store.get('pz.rating', START_RATING);
  const n = store.get('pz.n', 0);
  const exp = 1 / (1 + 10 ** ((p[3] - r) / 400));
  const k = n < 30 ? 40 : 24;
  const nr = r + k * ((firstTry ? 1 : 0) - exp);
  store.set('pz.rating', nr);
  store.set('pz.n', n + 1);
  store.set('pz.seen.' + p[0], firstTry ? 1 : 0);
  store.update('pz.cat.' + catId, c => ({ n: (c?.n || 0) + 1, ok: (c?.ok || 0) + (firstTry ? 1 : 0) }), null);
  touchToday('puzzle');
  return Math.round(nr - r);
}

function menu(main, data) {
  const wrap = h('div', { class: 'wrap' });
  const n = store.get('pz.n', 0);
  wrap.append(h('div', { class: 'hero' },
    h('div', { class: 'row' },
      h('div', null, h('h1', null, 'Puzzles'),
        h('p', { class: 'muted', style: { margin: 0, maxWidth: '640px' } }, 'Real positions from real games, taken from the open Lichess puzzle database. Solve the whole line in your head before you touch a piece — accuracy first, speed later. Blind mode freezes the board after the first move so you have to visualise.')),
      h('div', { class: 'spacer' }),
      h('div', { class: 'center' }, h('div', { class: 'stat' }, puzzleRating()), h('div', { class: 'label' }, `puzzle rating · ${n} solved`)))));
  for (const g of data.groups) {
    wrap.append(h('h2', null, g.title), g.blurb ? h('p', { class: 'muted', style: { marginTop: '-6px' } }, g.blurb) : null);
    const grid = h('div', { class: 'grid g3' });
    for (const cid of g.cats) {
      const c = data.cats[cid]; if (!c || !data.puzzles[cid]) continue;
      const st = store.get('pz.cat.' + cid);
      grid.append(h('div', { class: 'tile', style: { cursor: 'default' } },
        h('h3', null, c.name),
        h('div', { class: 'muted small', style: { minHeight: '3.1em' } }, c.desc || ''),
        h('div', { class: 'small dim', style: { margin: '6px 0 10px' } }, st ? `${st.ok}/${st.n} first try` : `${data.puzzles[cid].length} puzzles`),
        h('div', { class: 'row' },
          h('a', { class: 'btn sm', href: `#/puzzles/${cid}` }, 'Solve'),
          h('a', { class: 'btn sec sm', href: `#/puzzles/${cid}/blind`, title: 'The board stays frozen after the first move' }, 'Blind'))));
    }
    wrap.append(grid);
  }
  wrap.append(h('p', { class: 'small dim', style: { marginTop: '24px' } }, 'Puzzle data: Lichess puzzle database (database.lichess.org), released under CC0. Ratings shown are Lichess puzzle ratings, which are not the same scale as chess.com.'));
  main.append(wrap);
}

function session(main, data, catId, blind) {
  const cat = data.cats[catId];
  const list = data.puzzles[catId];
  const wrap = h('div', { class: 'wrap' });
  const head = h('div', { class: 'row', style: { marginBottom: '14px' } });
  const stage = h('div', { class: 'card' });
  wrap.append(head, stage);
  main.append(wrap);
  let widget = null, streakN = 0, solved = 0, tried = 0;

  function drawHead(delta) {
    head.textContent = '';
    head.append(h('a', { class: 'btn ghost sm', href: '#/puzzles' }, '← All themes'),
      h('h2', { style: { margin: 0 } }, cat.name + (blind ? ' — blind' : '')),
      h('div', { class: 'spacer' }),
      h('span', { class: 'pill g' }, `streak ${streakN}`), h('span', { class: 'pill' }, `${solved}/${tried} this session`),
      h('span', { class: 'pill b' }, `rating ${puzzleRating()}${delta != null ? ` (${delta >= 0 ? '+' : ''}${delta})` : ''}`));
  }
  function next() {
    widget?.destroy();
    stage.textContent = '';
    const p = choose(list, puzzleRating(), store.get('pz.seen', {}));
    const meta = h('div', { class: 'small muted', style: { marginTop: '10px' } });
    widget = solveBoard(stage, { fen: p[1], moves: p[2].split(' '), lead: true, blind }, {
      onResult: r => {
        tried++;
        if (r.firstTry) { solved++; streakN++; } else streakN = 0;
        const d = record(p, catId, r.firstTry);
        drawHead(d);
        meta.textContent = '';
        meta.append(`Puzzle rating ${p[3]} · themes: ${p[4].replace(/([a-z])([A-Z0-9])/g, '$1 $2').toLowerCase()} · `,
          h('a', { href: 'https://lichess.org/training/' + p[0], target: '_blank', rel: 'noopener' }, 'open on Lichess'));
      },
      onNext: next,
    });
    stage.append(meta);
  }
  drawHead();
  next();
  return () => widget?.destroy();
}

export async function render(main, args) {
  const data = await loadJSON('data/puzzles.json');
  if (args[0] && data.puzzles[args[0]]) return session(main, data, args[0], args[1] === 'blind');
  menu(main, data);
  return null;
}
