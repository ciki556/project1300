// Interactive boards used inside chapters: a step-through line viewer and a "find the move" board.
import { Chess } from '../vendor/chess.js';
import { h, sleep, uciToMove } from './util.js';
import { Board } from './board.js';

/* ---------------------------------------------------------------- line viewer */
// block: { fen, line:[node…], orient, intro, arrows } ; node: { s, u, f, m, t, c?, v?:[line…] }
export function lineViewer(container, block) {
  const root = h('div', { class: 'board-side' });
  container.append(root);
  const board = new Board(root, { fen: block.fen, orientation: block.orient || 'white' });
  const panel = h('div', { class: 'panel' });
  root.append(panel);
  const movesEl = h('div', { class: 'moves' });
  const comment = h('div', { class: 'line-comment' });
  const nodes = [];
  let cur = null;

  const index = (line, parent) => {
    line.forEach((n, i) => {
      n.parent = i === 0 ? parent : line[i - 1];
      n.next = line[i + 1] || null;
      n.id = nodes.length; nodes.push(n);
      (n.v || []).forEach(v => index(v, n.parent));
    });
  };
  index(block.line, null);

  const renderLine = (line, into, isVar) => {
    line.forEach((n, i) => {
      const prev = line[i - 1];
      const needNo = n.t === 'w' || i === 0 || (prev && (prev.c || (prev.v && prev.v.length)));
      if (needNo) into.append(h('span', { class: 'num' }, n.m + (n.t === 'w' ? '.' : '…')));
      n.el = h('span', { class: 'mv', onclick: () => go(n) }, n.s);
      into.append(n.el, ' ');
      if (n.c && !isVar) into.append(h('span', { class: 'cm' }, n.c + ' '));
      (n.v || []).forEach(v => {
        const span = h('span', { class: 'var' }, '(');
        renderLine(v, span, true);
        span.append(') ');
        into.append(span);
      });
    });
  };
  renderLine(block.line, movesEl, false);

  function go(n) {
    cur = n;
    board.setPosition(n ? n.f : block.fen, { lastMove: n ? [n.u.slice(0, 2), n.u.slice(2, 4)] : null });
    board.setArrows(n ? (n.a || []) : (block.arrows || []));
    nodes.forEach(x => x.el.classList.toggle('on', x === n));
    comment.innerHTML = n ? (n.c ? `<b>${n.m}${n.t === 'w' ? '.' : '…'} ${n.s}</b> — ${n.c}` : `<b>${n.m}${n.t === 'w' ? '.' : '…'} ${n.s}</b>`) : (block.intro || 'Step through the moves with the buttons or the ← → keys.');
    if (n?.el) n.el.scrollIntoView({ block: 'nearest' });
  }
  const next = () => { const n = cur ? cur.next : block.line[0]; if (n) go(n); };
  const prev = () => { if (cur) go(cur.parent); };
  const controls = h('div', { class: 'controls' },
    h('button', { class: 'btn sec sm', onclick: () => go(null) }, '⏮'),
    h('button', { class: 'btn sec sm', onclick: prev }, '◀ Back'),
    h('button', { class: 'btn sm', onclick: next }, 'Next ▶'),
    h('button', { class: 'btn sec sm', onclick: () => board.flip() }, '⇅ Flip'));
  panel.append(comment, controls, movesEl);
  root.tabIndex = 0;
  root.style.outline = 'none';
  root.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight') { next(); e.preventDefault(); }
    if (e.key === 'ArrowLeft') { prev(); e.preventDefault(); }
  });
  go(null);
  return { board };
}

/* ------------------------------------------------------------------ solve board */
// block: { fen, moves:[uci…], lead (true: moves[0] is the opponent's move that is played first),
//          prompt, explain, alts:{ply:[uci…]} , blind }
// Calls onResult({ok, firstTry}) once.
export function solveBoard(container, block, { onResult, onNext } = {}) {
  const root = h('div', { class: 'board-side' });
  container.append(root);
  const chess = new Chess(block.fen);
  const lead = !!block.lead;
  const solver = lead ? (chess.turn() === 'w' ? 'b' : 'w') : chess.turn();
  const board = new Board(root, { fen: block.fen, orientation: solver === 'w' ? 'white' : 'black' });
  const panel = h('div', { class: 'panel' });
  root.append(panel);
  const prompt = h('div', { style: { fontWeight: 800, fontSize: '1.08rem', marginBottom: '6px' } });
  const fb = h('div', { class: 'feedback info' });
  const extra = h('div', { class: 'small muted' });
  const btnShow = h('button', { class: 'btn sec sm', onclick: () => reveal() }, 'Show solution');
  const btnRetry = h('button', { class: 'btn sec sm', onclick: () => reset() }, '⟲ Again');
  const btnPeek = h('button', { class: 'btn sec sm', onclick: () => { peeked = true; board.setPosition(chess.fen()); } }, '👁 Peek at the real position');
  const controls = h('div', { class: 'controls' }, btnShow, btnRetry);
  if (block.blind) controls.append(btnPeek);
  if (onNext) controls.append(h('button', { class: 'btn sm', onclick: () => onNext() }, 'Next ▶'));
  panel.append(prompt, fb, controls, extra);

  let ply = 0, failed = false, done = false, reported = false, peeked = false, dead = false;
  const say = (t, cls = 'info') => { fb.className = 'feedback ' + cls; fb.innerHTML = t; };
  const report = ok => { if (!reported) { reported = true; onResult?.({ ok, firstTry: ok && !failed && !peeked }); } };
  const sideName = solver === 'w' ? 'White' : 'Black';

  async function reset() {
    chess.load(block.fen);
    ply = 0; done = false;
    board.disableMoves(); board.setArrows([]); board.clearMarks();
    board.setPosition(block.fen, { animate: false, lastMove: null });
    prompt.textContent = block.prompt || `${sideName} to move — find the best move.`;
    extra.textContent = '';
    if (lead) {
      say('Watch the opponent\'s move…');
      await sleep(550);
      if (dead) return;
      const mv = chess.move(uciToMove(block.moves[0]));
      ply = 1;
      if (block.blind) {
        say(`The opponent plays <b>${mv.san}</b>. The board is frozen — picture the new position and play your answer.`);
        board.setArrows([{ from: mv.from, to: mv.to, color: 'orange' }]);
      } else {
        board.setPosition(chess.fen(), { lastMove: [mv.from, mv.to] });
        say(`The opponent played <b>${mv.san}</b>. Your move.`);
      }
    } else say(block.blind ? 'The board will not update — keep the position in your head.' : 'Your move.');
    board.enableMoves(chess, { color: solver, onMove: m => onMove(m), blind: !!block.blind });
  }

  async function onMove(move) {
    if (done) return;
    const uci = move.from + move.to + (move.promotion || '');
    const want = block.moves[ply];
    const alts = (block.alts && block.alts[ply]) || [];
    const ok = uci === want || alts.includes(uci) || chess.isCheckmate();
    if (!ok) {
      failed = true;
      report(false);
      if (!block.blind) board.mark(move.to, 'bad');
      say(`<b>${move.san}</b> is not it. Look at every check, capture and threat — then try again.`, 'no');
      await sleep(650);
      if (dead) return;
      chess.undo();
      if (!block.blind) { board.clearMarks(); board.setPosition(chess.fen()); }
      return;
    }
    if (!block.blind) board.mark(move.to, 'good');
    ply++;
    if (ply >= block.moves.length || chess.isCheckmate()) return finish();
    say(`<b>${move.san}</b> — correct. Keep going.`, 'ok');
    board.setMoveColor('none');
    await sleep(450);
    if (dead) return;
    const reply = chess.move(uciToMove(block.moves[ply]));
    ply++;
    if (block.blind) say(`Correct. The opponent replies <b>${reply.san}</b> (not shown). Your move.`, 'ok');
    else { board.clearMarks(); board.setPosition(chess.fen(), { lastMove: [reply.from, reply.to] }); }
    board.setMoveColor(solver);
    if (ply >= block.moves.length) finish();
  }

  function finish() {
    done = true;
    board.disableMoves();
    board.setPosition(chess.fen());
    say(failed ? 'Solved — after a miss. Run it again until it is automatic.' : (peeked ? 'Solved (with a peek).' : 'Solved!'), 'ok');
    if (block.explain) extra.innerHTML = block.explain;
    report(true);
  }

  async function reveal() {
    failed = true; report(false);
    done = true; board.disableMoves(); board.clearMarks();
    const c = new Chess(block.fen);
    board.setPosition(block.fen, { animate: false, lastMove: null });
    const sans = [];
    for (const u of block.moves) {
      await sleep(600);
      if (dead) return;
      const mv = c.move(uciToMove(u));
      sans.push(mv.san);
      board.setPosition(c.fen(), { lastMove: [mv.from, mv.to] });
    }
    say('Solution: <b>' + sans.join(' ') + '</b>', 'warn');
    if (block.explain) extra.innerHTML = block.explain;
  }

  reset();
  return { board, destroy: () => { dead = true; } };
}
