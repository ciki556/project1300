// Opening trainer: you play one side of a line move by move. Learn mode tells you each move and why; Practice mode
// asks you to play it from memory. A wrong move gets an arrow to the right square and an explanation.
import { Chess } from '../../vendor/chess.js';
import { h, sleep, uciToMove, modal, setPieceSet, pieceImg } from '../util.js';
import { store, touchToday } from '../store.js';
import { Board } from '../board.js';
import { getEngine, lineScore } from '../engine.js';
import { loadOpenings, drillSides, progress, isDue, sideName, recordRun } from '../openings.js';

const NAMES = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };
const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };

/** "Play knight to f6." style wording for a chess.js move. */
export function words(m) {
  let w;
  if (m.flags.includes('k')) w = 'castle kingside';
  else if (m.flags.includes('q')) w = 'castle queenside';
  else if (m.captured) w = `${NAMES[m.piece]} takes ${NAMES[m.captured]} on ${m.to}`;
  else w = `${NAMES[m.piece]} to ${m.to}`;
  if (m.promotion) w += `, promoting to a ${NAMES[m.promotion]}`;
  if (m.san.includes('#')) w += ' — checkmate';
  else if (m.san.includes('+')) w += ', giving check';
  return w;
}
const cap = s => s[0].toUpperCase() + s.slice(1);

function plain(htmlText, max = 420) {
  const d = document.createElement('div');
  d.innerHTML = htmlText.replace(/<\/p>\s*<p>/g, '</p> <p>');
  let t = d.innerText.replace(/\s+\n/g, '\n').trim();
  if (t.length > max) {
    const cut = t.lastIndexOf('. ', max);
    t = t.slice(0, cut > 80 ? cut + 1 : max) + (cut > 80 ? '' : '…');
  }
  return t;
}

function material(fen) {
  const count = { w: { p: 0, n: 0, b: 0, r: 0, q: 0 }, b: { p: 0, n: 0, b: 0, r: 0, q: 0 } };
  for (const ch of fen.split(' ')[0]) {
    if (!/[pnbrq]/i.test(ch)) continue;
    count[ch === ch.toUpperCase() ? 'w' : 'b'][ch.toLowerCase()]++;
  }
  const start = { p: 8, n: 2, b: 2, r: 2, q: 1 };
  const lost = c => Object.entries(start).flatMap(([t, n]) => Array(Math.max(0, n - count[c][t])).fill(t));
  const score = c => Object.entries(count[c]).reduce((a, [t, n]) => a + VAL[t] * n, 0);
  return { lostW: lost('w'), lostB: lost('b'), diff: score('w') - score('b') };
}

function evalHeight(e) {
  if (!e) return 50;
  if (e.mate != null) return e.mate > 0 ? 100 : 0;
  return Math.max(3, Math.min(97, 50 + 50 * (2 / (1 + Math.exp(-0.004 * e.cp)) - 1)));
}
const fmtEval = e => !e ? '' : e.mate != null ? 'M' + Math.abs(e.mate) : (Math.abs(e.cp) / 100).toFixed(1);

function stars(host) {
  const box = h('div', { class: 'tr-stars' });
  for (let i = 0; i < 70; i++) {
    const s = h('span', null, '★');
    s.style.left = Math.random() * 100 + '%';
    s.style.top = Math.random() * 100 + '%';
    s.style.color = ['#f7c631', '#ffa459', '#ffe08a', '#d98c2b'][i % 4];
    s.style.fontSize = (10 + Math.random() * 14) + 'px';
    s.style.animationDelay = (Math.random() * 0.6) + 's';
    box.append(s);
  }
  host.append(box);
  setTimeout(() => box.remove(), 2600);
}

export async function render(main, args) {
  const data = await loadOpenings();
  document.body.classList.add('focus');
  let queue = null, lineId = args[0], side = args[1];
  if (args[0] === 'review') {
    const all = Object.values(data.lines).flatMap(l => drillSides(l).map(s => ({ id: l.id, s })));
    const due = all.filter(x => progress(x.id, x.s) && isDue(x.id, x.s));
    queue = (due.length ? due : all.filter(x => !progress(x.id, x.s))).slice(0, 10);
    if (!queue.length) queue = all.slice(0, 1);
    lineId = queue[0].id; side = queue[0].s;
  }
  let line = data.lines[lineId] || Object.values(data.lines)[0];
  if (!drillSides(line).includes(side)) side = drillSides(line)[0];
  let op = data.openings[line.opening];
  let mode = store.get('train.mode', 'learn');
  let dead = false, game, i, mistakes, tries, busy = false, completed = false, prevLast = null;

  // ---------------------------------------------------------------- layout
  const page = h('div', { class: 'tr-page' });
  const topbar = h('div', { class: 'tr-top' },
    h('a', { class: 'tr-back', href: '#/openings' }, '← Openings'),
    h('div', { class: 'tr-progress' }, h('i')),
    h('div', { class: 'tr-streak', title: 'lines completed today' }, '🔥 ', h('b')));
  const capTop = h('div', { class: 'tr-cap' }), capBot = h('div', { class: 'tr-cap' });
  const evalBar = h('div', { class: 'tr-eval' }, h('i'), h('span'));
  const boardHost = h('div', { class: 'tr-board' });
  const boardCol = h('div', { class: 'tr-boardcol' }, capTop, h('div', { class: 'tr-boardrow' }, evalBar, boardHost), capBot);
  const head = h('div', { class: 'tr-head' });
  const chat = h('div', { class: 'tr-chat' });
  const menu = h('div', { class: 'tr-menu' });
  const bottom = h('div', { class: 'tr-bottom' });
  const panel = h('div', { class: 'tr-panel' }, head, chat, menu, bottom);
  page.append(topbar, h('div', { class: 'tr-main' }, boardCol, panel));
  main.append(page);
  const board = new Board(boardHost, { orientation: side === 'w' ? 'white' : 'black', wrap: false });
  const badges = h('div', { class: 'tr-badges' });
  board.root.append(badges);

  const badge = (sq, kind) => {
    const [x, y] = board.xy(sq);
    const b = h('div', { class: 'tr-badge ' + kind }, kind === 'ok' ? '✓' : kind === 'no' ? '✕' : kind === 'mate' ? '#' : '!');
    b.style.left = `calc(${(x + 1) * 12.5}% - 14px)`;
    b.style.top = `calc(${y * 12.5}% - 8px)`;
    badges.append(b);
  };
  const clearBadges = () => { badges.textContent = ''; };

  const say = (html, { who = 'coach' } = {}) => {
    chat.textContent = '';
    chat.append(h('div', { class: 'tr-msg ' + who }, h('div', { class: 'tr-avatar' }, h('img', { src: 'img/pieces/wK.svg', alt: '' })),
      h('div', { class: 'tr-bubble', html })));
  };

  const drawHead = () => {
    head.textContent = '';
    const idx = op.lines.indexOf(line.id) + 1;
    const pick = h('button', { class: 'tr-pick', onclick: () => {
      const m = modal(h('div', null, h('h3', { style: { marginTop: 0 } }, op.name),
        ...op.lines.map((id, k) => {
          const l = data.lines[id];
          const sides = drillSides(l);
          return h('div', { class: 'tr-pickrow' }, h('span', { class: 'dim' }, '#' + (k + 1)), h('span', { style: { flex: 1 } }, l.name),
            ...sides.map(s => h('a', { class: 'btn sm' + (id === line.id && s === side ? '' : ' sec'), href: `#/train/${id}/${s}`, onclick: () => m.close() }, sideName(s))));
        })));
    } }, `#${idx} ▾`);
    head.append(h('span', { class: 'tr-mode' }, mode === 'learn' ? '📖 Learn' : '🎯 Practice'), h('span', { class: 'tr-title' }, line.name), pick);
  };

  const drawBottom = () => {
    bottom.textContent = '';
    bottom.append(
      h('button', { class: 'tr-btn', title: 'Settings', onclick: settings }, '⚙'),
      h('button', { class: 'tr-btn', onclick: () => { mode = mode === 'learn' ? 'practice' : 'learn'; store.set('train.mode', mode); restart(); } }, '🎮 Mode'),
      completed ? h('button', { class: 'tr-btn', onclick: restart }, '⟲ Restart') : h('button', { class: 'tr-btn', onclick: hint }, '💡 Hint'),
      h('span', { class: 'spacer' }),
      h('button', { class: 'tr-btn', title: 'Previous line', onclick: () => step(-1) }, '‹'),
      h('button', { class: 'tr-btn', title: 'Next line', onclick: () => step(1) }, '›'));
  };
  function step(d) {
    const ids = op.lines;
    const k = (ids.indexOf(line.id) + d + ids.length) % ids.length;
    location.hash = `#/train/${ids[k]}/${side}`;
  }
  function settings() {
    const cur = store.get('boardTheme', 'brown');
    const m = modal(h('div', null, h('h3', { style: { marginTop: 0 } }, 'Settings'),
      h('div', { class: 'label' }, 'Board'),
      h('div', { class: 'row', style: { margin: '6px 0 14px' } },
        ...[['brown', 'Brown'], ['green', 'Green']].map(([v, l]) => h('button', { class: 'btn sm' + (cur === v ? '' : ' sec'), onclick: () => { store.set('boardTheme', v); applyTheme(); m.close(); } }, l))),
      h('div', { class: 'label' }, 'Pieces'),
      h('div', { class: 'row', style: { margin: '6px 0 14px' } },
        ...[['staunty', 'Staunty'], ['classic', 'Classic']].map(([v, l]) => h('button', { class: 'btn sm' + (store.get('pieceSet', 'staunty') === v ? '' : ' sec'), onclick: () => { store.set('pieceSet', v); setPieceSet(v); m.close(); const fen = game.fen(); board.setPosition('8/8/8/8/8/8/8/8', { animate: false }); board.setPosition(fen, { animate: false, lastMove: prevLast }); updateBoardInfo(); } },
          h('img', { src: `img/pieces/${v === 'classic' ? '' : v + '/'}wN.svg`, style: { width: '22px', height: '22px' } }), ' ' + l))),
      h('label', { class: 'chk' }, (() => { const c = h('input', { type: 'checkbox' }); c.checked = store.get('train.eval', true); c.onchange = () => { store.set('train.eval', c.checked); evalBar.style.display = c.checked ? '' : 'none'; }; return c; })(), 'Show the evaluation bar')));
  }

  // ---------------------------------------------------------------- state
  const updateBoardInfo = () => {
    const fen = game.fen();
    const mat = material(fen);
    const capRow = (pieces, color, lead) => {
      const row = h('div', { class: 'tr-capped' });
      pieces.forEach(t => row.append(h('img', { src: pieceImg(color, t), alt: '' })));
      if (lead > 0) row.append(h('span', null, '+' + lead));
      return row;
    };
    // pieces captured BY the side shown at the top are the other colour's lost pieces
    const topColor = side === 'w' ? 'b' : 'w';
    capTop.textContent = ''; capBot.textContent = '';
    capTop.append(capRow(topColor === 'w' ? mat.lostB : mat.lostW, topColor === 'w' ? 'b' : 'w', topColor === 'w' ? mat.diff : -mat.diff));
    capBot.append(capRow(side === 'w' ? mat.lostB : mat.lostW, side === 'w' ? 'b' : 'w', side === 'w' ? mat.diff : -mat.diff));
    setEval(i > 0 ? line.main[i - 1].eval : { cp: 20 });
    topbar.querySelector('.tr-progress i').style.width = (100 * i / line.main.length) + '%';
    topbar.querySelector('.tr-streak b').textContent = store.get('train.today.' + new Date().toISOString().slice(0, 10), 0);
  };

  function setEval(e, bad) {
    const hgt = evalHeight(e);
    evalBar.querySelector('i').style.height = hgt + '%';
    evalBar.classList.toggle('flip', side === 'b');
    evalBar.classList.toggle('bad', !!bad);
    evalBar.querySelector('span').textContent = fmtEval(e);
    evalBar.title = e ? (e.mate != null ? (e.mate > 0 ? 'White mates' : 'Black mates') : `Stockfish: ${(e.cp / 100).toFixed(1)} (+ is good for White)`) : '';
  }
  const pov = e => !e ? 0 : e.mate != null ? (e.mate > 0 ? 1 : -1) * 100000 : e.cp;
  const delta = (before, after) => {
    const d = (pov(after) - pov(before)) * (side === 'w' ? 1 : -1);
    if (Math.abs(pov(after)) >= 50000 || Math.abs(pov(before)) >= 50000) return '';
    const v = (d / 100).toFixed(1);
    return ` <span class="tr-delta ${d < -40 ? 'neg' : d > 40 ? 'pos' : ''}">eval ${d >= 0 ? '+' : ''}${v} for you</span>`;
  };

  function explain(p) {
    if (p.expl) return `${plain(p.expl.html)}<div class="tr-src">— <a href="${p.expl.url}" target="_blank" rel="noopener">Wikibooks</a>, CC BY-SA</div>`;
    return p.facts.join(' ');
  }

  function prompt(prevMove) {
    const want = line.main[i];
    const m = new Chess(game.fen()).move(uciToMove(want.uci));
    const intro = prevMove ? `<p class="tr-opp">${sideName(prevMove.color)} played <b>${prevMove.san}</b>.</p>` : '';
    if (mode === 'learn') say(`${intro}<p>${explain(want)}</p><p class="tr-play">Play ${words(m)}.</p>`);
    else say(`${intro}<p class="tr-play">Your move. ${i === 0 || line.main[i - 1].t !== side ? '' : ''}What does the line play here?</p>`);
  }

  async function opponent() {
    while (i < line.main.length && line.main[i].t !== side) {
      board.setMoveColor('none');
      await sleep(i === 0 ? 350 : 550);
      if (dead) return;
      const p = line.main[i];
      const mv = game.move(uciToMove(p.uci));
      prevLast = [mv.from, mv.to];
      board.setPosition(game.fen(), { lastMove: prevLast });
      clearBadges();
      i++;
      updateBoardInfo();
      if (i >= line.main.length) return finish(mv);
      if (line.main[i].t === side) { prompt(mv); break; }
    }
    if (i >= line.main.length) return finish();
    tries = 0;
    busy = false;
    board.setMoveColor(side);
  }

  async function onMove(mv) {
    if (busy) return;
    const want = line.main[i];
    const uci = mv.from + mv.to + (mv.promotion || '');
    if (uci === want.uci) {
      busy = true;
      prevLast = [mv.from, mv.to];
      board.setArrows([]);
      clearBadges();
      badge(mv.to, mv.san.includes('#') ? 'mate' : 'ok');
      i++;
      updateBoardInfo();
      const dl = delta(i > 1 ? line.main[i - 2].eval : { cp: 20 }, want.eval);
      if (mode === 'practice' || tries > 0) say(`<p>✓ <b>${mv.san}</b>${dl} — ${want.facts.slice(0, 2).join(' ')}</p>`);
      else say(`<p>✓ <b>${mv.san}</b>${dl}. ${want.facts[0]}</p>`);
      if (i >= line.main.length) return finish();
      await sleep(250);
      return opponent();
    }
    // ---- a mistake: show where the piece should go and why
    busy = true;
    mistakes++; tries++;
    game.undo();
    const fenBefore = game.fen();
    clearBadges();
    badge(mv.to, 'no');
    const right = new Chess(fenBefore).move(uciToMove(want.uci));
    board.setArrows([{ from: want.uci.slice(0, 2), to: want.uci.slice(2, 4), color: 'green' }]);
    say(`<p class="tr-wrong">✕ <b>${mv.san}</b> is not the move here.</p><p class="tr-why">Checking…</p><p class="tr-play">Play ${words(right)}.</p>`);
    await sleep(350);
    if (dead) return;
    board.setPosition(game.fen(), { lastMove: prevLast });
    board.setArrows([{ from: want.uci.slice(0, 2), to: want.uci.slice(2, 4), color: 'green' }]);
    // compare the two moves with Stockfish
    let why = '';
    try {
      const a = new Chess(fenBefore); a.move(uciToMove(uci));
      const b2 = new Chess(fenBefore); b2.move(uciToMove(want.uci));
      const eng = getEngine();
      const [ra, rb] = await Promise.all([a.isGameOver() ? null : eng.search(a.fen(), { depth: 11 }), b2.isGameOver() ? null : eng.search(b2.fen(), { depth: 11 })]);
      if (dead) return;
      const sa = ra ? -lineScore(ra.lines[0]) : (a.isCheckmate() ? 100000 : 0);
      const sb = rb ? -lineScore(rb.lines[0]) : (b2.isCheckmate() ? 100000 : 0);
      const loss = sb - sa;
      const reply = ra?.best ? new Chess(a.fen()).move(uciToMove(ra.best)) : null;
      const eWrong = ra ? (ra.lines[0].mate != null ? { mate: ra.lines[0].mate * (side === 'w' ? -1 : 1) } : { cp: sa * (side === 'w' ? 1 : -1) }) : null;
      if (eWrong) { setEval(eWrong, loss >= 150); setTimeout(() => { if (!dead && !completed) setEval(i > 0 ? line.main[i - 1].eval : { cp: 20 }); }, 2600); }
      if (loss >= 150) why = `Stockfish: your move loses about ${(Math.min(loss, 9900) / 100).toFixed(1)} pawns${reply ? ` — the answer would be <b>${reply.san}</b>` : ''}.`;
      else if (loss >= 50) why = `Stockfish: playable, but about ${(loss / 100).toFixed(1)} pawns worse than ${right.san}.`;
      else why = `Stockfish: not a mistake as such — but it is not this line. The line plays ${right.san}.`;
    } catch { why = ''; }
    say(`<p class="tr-wrong">✕ <b>${mv.san}</b> is not the move here.</p>${why ? `<p class="tr-why">${why}</p>` : ''}<p><b>${right.san}</b>: ${explain(want)}</p><p class="tr-play">Play ${words(right)}.</p>`);
    busy = false;
  }

  function hint() {
    if (completed || i >= line.main.length || line.main[i].t !== side) return;
    const want = line.main[i];
    mistakes++;
    tries++;
    board.setArrows([{ from: want.uci.slice(0, 2), to: want.uci.slice(2, 4), color: 'blue' }]);
  }

  function finish(lastMv) {
    completed = true;
    board.disableMoves();
    const last = line.main[line.main.length - 1];
    if (lastMv) { clearBadges(); badge(lastMv.to, lastMv.san.includes('#') ? 'mate' : 'ok'); }
    recordRun(line.id, side, mode, mistakes);
    const dayKey = 'train.today.' + new Date().toISOString().slice(0, 10);
    store.update(dayKey, n => (n || 0) + 1, 0);
    touchToday('opening');
    updateBoardInfo();
    stars(boardCol);
    say(`<p>${mistakes === 0 ? 'Line complete — no mistakes!' : `Line complete — ${mistakes} mistake${mistakes === 1 ? '' : 's'}. Go again until it is clean.`}</p>${last.facts.length ? `<p class="dim">Final position: ${fmtEval(last.eval) ? 'Stockfish ' + (last.eval.mate != null ? (last.eval.mate > 0 ? 'White mates' : 'Black mates') : ((last.eval.cp > 0 ? '+' : '') + (last.eval.cp / 100).toFixed(1))) : ''}</p>` : ''}`);
    // learn / practice summary
    const lines = op.lines.flatMap(id => drillSides(data.lines[id]).map(s => ({ id, s })));
    const discovered = lines.filter(x => progress(x.id, x.s)?.learnt).length;
    const perfected = lines.filter(x => (progress(x.id, x.s)?.clean || 0) >= 1).length;
    menu.textContent = '';
    menu.append(
      h('button', { class: 'tr-card' + (mode === 'learn' ? ' on' : ''), onclick: () => { mode = 'learn'; store.set('train.mode', mode); restart(); } },
        h('div', null, h('b', null, '📖 Learn'), h('small', null, 'see each move explained')), h('div', { class: 'num' }, h('b', null, `${discovered}/${lines.length}`), h('small', null, 'discovered'))),
      h('button', { class: 'tr-card' + (mode === 'practice' ? ' on' : ''), onclick: () => { mode = 'practice'; store.set('train.mode', mode); restart(); } },
        h('div', null, h('b', null, '🎯 Practice'), h('small', null, 'play it from memory')), h('div', { class: 'num' }, h('b', null, `${perfected}/${lines.length}`), h('small', null, 'perfected'))),
      queue && queue.length > 1 ? h('button', { class: 'btn', onclick: () => {
        const k = queue.findIndex(x => x.id === line.id && x.s === side);
        const nx = queue[k + 1];
        if (nx) load(nx.id, nx.s); else location.hash = '#/openings';
      } }, 'Next line in review ▶') : h('button', { class: 'btn', onclick: () => step(1) }, 'Next line ▶'));
    drawBottom();
  }

  function restart() {
    game = new Chess();
    i = 0; mistakes = 0; tries = 0; busy = false; completed = false; prevLast = null;
    menu.textContent = '';
    clearBadges();
    board.setOrientation(side === 'w' ? 'white' : 'black');
    board.setArrows([]); board.clearMarks();
    board.setPosition(game.fen(), { animate: false, lastMove: null });
    board.enableMoves(game, { color: 'none', onMove });
    drawHead(); drawBottom(); updateBoardInfo();
    say(`<p><b>${op.name}</b> — ${line.name}.</p><p>You play <b>${sideName(side)}</b>. ${mode === 'learn' ? 'Each move is explained before you play it.' : 'Play every move from memory. A mistake shows you the right move and why.'}</p>`);
    if (line.main[0].t === side) { prompt(null); board.setMoveColor(side); } else opponent();
  }
  function load(id, s) {
    line = data.lines[id]; side = s; op = data.openings[line.opening];
    restart();
  }

  evalBar.style.display = store.get('train.eval', true) ? '' : 'none';
  restart();
  return () => { dead = true; document.body.classList.remove('focus'); };
}

export function applyTheme() {
  document.body.classList.toggle('board-green', store.get('boardTheme', 'brown') === 'green');
}
