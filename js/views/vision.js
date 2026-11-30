// Board Vision: short sprints that make the board itself familiar, so calculation has something to stand on.
import { h, rand, pick, FILES, sqColor } from '../util.js';
import { store, touchToday } from '../store.js';
import { Board } from '../board.js';

const randSq = () => FILES[rand(8)] + (1 + rand(8));
const xy = sq => [FILES.indexOf(sq[0]), Number(sq[1]) - 1];

function knightDistance(a, b) {
  const [tx, ty] = xy(b);
  const seen = new Set([a]);
  let frontier = [a], d = 0;
  while (frontier.length) {
    const next = [];
    for (const s of frontier) {
      const [x, y] = xy(s);
      if (x === tx && y === ty) return d;
      for (const [dx, dy] of [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]]) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || nx > 7 || ny < 0 || ny > 7) continue;
        const t = FILES[nx] + (ny + 1);
        if (!seen.has(t)) { seen.add(t); next.push(t); }
      }
    }
    frontier = next; d++;
  }
  return -1;
}
function queenSees(a, b) {
  const [x1, y1] = xy(a), [x2, y2] = xy(b);
  return a !== b && (x1 === x2 || y1 === y2 || Math.abs(x1 - x2) === Math.abs(y1 - y2));
}
function bishopSees(a, b) { const [x1, y1] = xy(a), [x2, y2] = xy(b); return a !== b && Math.abs(x1 - x2) === Math.abs(y1 - y2); }

const DRILLS = [
  { id: 'colour', name: 'Light or dark?', secs: 30, blurb: 'Name the colour of the square without looking at a board. Keys: L and D.' },
  { id: 'find', name: 'Find the square', secs: 30, blurb: 'Click the named square on a board with no coordinates. Switch sides so it works from Black\'s seat too.' },
  { id: 'knight', name: 'Knight hops', secs: 45, blurb: 'What is the smallest number of knight moves from one square to the other?' },
  { id: 'lines', name: 'Lines in your head', secs: 40, blurb: 'No board. Does the piece on the first square attack the second square on an empty board? Keys: Y and N.' },
];

function runSprint(stage, drill, opts, onEnd) {
  stage.textContent = '';
  let score = 0, wrong = 0, over = false, current = null, lock = false;
  const t0 = Date.now();
  const bar = h('i', { style: { width: '100%' } });
  const q = h('div', { class: 'big-q' });
  const sub = h('div', { class: 'center muted', style: { minHeight: '1.6em' } });
  const answers = h('div', { class: 'controls', style: { justifyContent: 'center' } });
  const boardHolder = h('div', { style: { display: 'flex', justifyContent: 'center' } });
  const tally = h('div', { class: 'center', style: { fontWeight: 800, marginTop: '8px' } });
  stage.append(h('div', { class: 'timerbar' }, bar), q, sub, boardHolder, answers, tally);
  let board = null;
  if (drill.id === 'find' || (drill.id === 'knight' && opts.board)) {
    board = new Board(boardHolder, { coords: drill.id !== 'find', orientation: opts.side || 'white', fen: '8/8/8/8/8/8/8/8' });
    boardHolder.firstChild.style.maxWidth = '440px';
  }
  const flash = ok => { tally.textContent = `${score} correct${wrong ? ` · ${wrong} wrong` : ''}`; q.style.color = ok ? 'var(--green-hi)' : 'var(--red)'; setTimeout(() => { q.style.color = ''; }, 180); };
  const answer = val => {
    if (over || lock || !current) return;
    const ok = current.check(val);
    if (ok) score++; else wrong++;
    flash(ok);
    if (!ok && current.reveal) { lock = true; current.reveal(); setTimeout(() => { lock = false; ask(); }, 900); } else ask();
  };
  const btn = (label, val) => h('button', { class: 'btn sec', onclick: () => answer(val) }, label);

  function ask() {
    answers.textContent = ''; sub.textContent = '';
    if (drill.id === 'colour') {
      const s = randSq();
      q.textContent = s;
      current = { check: v => v === sqColor(s), reveal: () => { sub.textContent = `${s} is a ${sqColor(s)} square`; } };
      answers.append(btn('Light (L)', 'light'), btn('Dark (D)', 'dark'));
    } else if (drill.id === 'find') {
      const s = randSq();
      q.textContent = s;
      board.clearMarks();
      current = { check: v => v === s, reveal: () => board.setMarks({ [s]: 'good' }) };
      board.onSquareClick = sq => { if (!lock) { board.setMarks({ [sq]: sq === s ? 'good' : 'bad' }); answer(sq); } };
    } else if (drill.id === 'knight') {
      let a, b, d;
      do { a = randSq(); b = randSq(); d = knightDistance(a, b); } while (d < 1);
      q.textContent = `${a} → ${b}`;
      if (board) { board.setPosition(fenWith(a, 'N'), { animate: false }); board.setMarks({ [b]: 'mark' }); }
      current = { check: v => v === d, reveal: () => { sub.textContent = `${a} → ${b} takes ${d} move${d === 1 ? '' : 's'}`; } };
      for (let i = 1; i <= 6; i++) answers.append(btn(String(i), i));
    } else {
      const piece = pick(['Queen', 'Bishop', 'Knight']);
      let a, b, yes;
      const want = Math.random() < 0.5;
      for (let i = 0; i < 200; i++) {
        a = randSq(); b = randSq();
        if (a === b) continue;
        yes = piece === 'Queen' ? queenSees(a, b) : piece === 'Bishop' ? bishopSees(a, b) : knightDistance(a, b) === 1;
        if (yes === want) break;
      }
      q.textContent = `${piece[0] === 'K' ? 'N' : piece[0]}${a} → ${b}?`;
      sub.textContent = `${piece} on ${a}: does it attack ${b}?`;
      current = { check: v => v === yes, reveal: () => { sub.textContent = yes ? `Yes — ${piece.toLowerCase()} on ${a} attacks ${b}` : `No — ${piece.toLowerCase()} on ${a} does not attack ${b}`; } };
      answers.append(btn('Yes (Y)', true), btn('No (N)', false));
    }
  }
  const onKey = e => {
    const k = e.key.toLowerCase();
    if (drill.id === 'colour') { if (k === 'l') answer('light'); if (k === 'd') answer('dark'); }
    else if (drill.id === 'lines') { if (k === 'y') answer(true); if (k === 'n') answer(false); }
    else if (drill.id === 'knight' && /^[1-6]$/.test(k)) answer(Number(k));
  };
  window.addEventListener('keydown', onKey);
  const timer = setInterval(() => {
    const left = drill.secs * 1000 - (Date.now() - t0);
    bar.style.width = Math.max(0, (100 * left) / (drill.secs * 1000)) + '%';
    if (left <= 0) stop();
  }, 100);
  function stop() {
    if (over) return;
    over = true;
    clearInterval(timer);
    window.removeEventListener('keydown', onKey);
    if (board) board.onSquareClick = null;
    onEnd?.({ score, wrong });
  }
  ask();
  return stop;
}

function fenWith(sq, piece) {
  const [x, y] = xy(sq);
  const rows = [];
  for (let r = 7; r >= 0; r--) rows.push(r === y ? (x ? x : '') + piece + (7 - x ? 7 - x : '') : '8');
  return rows.join('/');
}

export async function render(main, args) {
  const drill = DRILLS.find(d => d.id === args[0]) || DRILLS[0];
  const wrap = h('div', { class: 'wrap' });
  wrap.append(h('div', { class: 'hero' }, h('h1', null, 'Board Vision'),
    h('p', { class: 'muted', style: { margin: 0, maxWidth: '700px' } }, 'Timed sprints. The aim is to know the board so well that square colours, diagonals and knight jumps cost you no effort during a game. A minute or two a day is enough.'),
    h('p', { style: { margin: '10px 0 0' } }, h('a', { href: '#/book/visualisation' }, 'Read the chapter: Visualisation →'), ' · ', h('a', { href: '#/puzzles' }, 'Blind puzzles →'))));
  const tabs = h('div', { class: 'tabs' });
  DRILLS.forEach(d => tabs.append(h('button', { class: d.id === drill.id ? 'on' : '', onclick: () => { location.hash = '#/vision/' + d.id; } }, d.name)));
  const stage = h('div', { class: 'card' });
  wrap.append(tabs, stage);
  main.append(wrap);
  let stop = null;
  const opts = { side: 'white', board: true };

  function lobby(last) {
    stop = null;
    stage.textContent = '';
    const best = store.get('vision.best.' + drill.id, 0);
    const history = store.get('vision.hist.' + drill.id, []);
    stage.append(h('h2', { style: { marginTop: 0 } }, drill.name), h('p', { class: 'muted' }, drill.blurb));
    if (last) stage.append(h('div', { class: 'feedback ' + (last.score >= best && last.score > 0 ? 'ok' : 'info') }, `${last.score} correct, ${last.wrong} wrong in ${drill.secs} seconds.` + (last.score >= best && last.score > 0 ? ' New best!' : '')));
    const row = h('div', { class: 'row' });
    if (drill.id === 'find') {
      const sel = h('select', { onchange: e => { opts.side = e.target.value; } }, h('option', { value: 'white' }, 'From White\'s side'), h('option', { value: 'black' }, 'From Black\'s side'));
      sel.value = opts.side; row.append(sel);
    }
    if (drill.id === 'knight') {
      const sel = h('select', { onchange: e => { opts.board = e.target.value === '1'; } }, h('option', { value: '1' }, 'Show the board'), h('option', { value: '0' }, 'No board (harder)'));
      sel.value = opts.board ? '1' : '0'; row.append(sel);
    }
    row.append(h('button', { class: 'btn big', onclick: start }, `Start ${drill.secs}s sprint`));
    stage.append(row, h('p', { class: 'small muted', style: { marginTop: '14px' } }, `Best: ${best}` + (history.length ? ` · last runs: ${history.slice(-8).join(', ')}` : '')));
  }
  function start() {
    stop = runSprint(stage, drill, opts, r => {
      store.update('vision.best.' + drill.id, b => Math.max(b || 0, r.score), 0);
      store.push('vision.hist.' + drill.id, r.score, 40);
      touchToday('vision');
      lobby(r);
    });
  }
  lobby();
  return () => stop?.();
}
