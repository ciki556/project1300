// Blunder Check: three short drills that train the pre-move safety habit.
import { Chess } from '../../vendor/chess.js';
import { h, loadJSON, pick, uciToMove, pieceName } from '../util.js';
import { store, touchToday } from '../store.js';
import { Board } from '../board.js';
import { getEngine, lineScore } from '../engine.js';

const TABS = [
  { id: 'safe', name: 'Safe or blunder?', blurb: 'A move is proposed. Decide whether it is safe before you would play it — then prove it.' },
  { id: 'loose', name: 'Loose pieces', blurb: 'Click every piece (not pawns, not kings) that is undefended by its own side. Loose pieces are what tactics feed on.' },
  { id: 'count', name: 'Checks & captures', blurb: 'Count every check and every capture available to the side to move. This is the scan to run before each move, for both sides.' },
  { id: 'routine', name: 'Think it through', blurb: 'The five-question routine from the chapter, on real game positions: what did his move do, what are the forcing moves, then choose your move and check it is safe.' },
];

function score(id, ok) {
  store.update('safety.' + id, s => ({ n: (s?.n || 0) + 1, ok: (s?.ok || 0) + (ok ? 1 : 0) }), null);
  touchToday('safety');
}
const scoreText = id => { const s = store.get('safety.' + id); return s ? `${s.ok}/${s.n} correct` : 'not tried yet'; };

/* ------------------------------------------------------------ 1. safe or blunder */
function safeOrBlunder(stage, data, redraw) {
  const [fen, blunder, safe, refute, rating, pid] = pick(data.items);
  const showBlunder = Math.random() < 0.5;
  const shown = showBlunder ? blunder : safe;
  const chess = new Chess(fen);
  const me = chess.turn();
  const san = new Chess(fen).move(uciToMove(shown)).san;
  const side = h('div', { class: 'board-side' });
  const board = new Board(side, { fen, orientation: me === 'w' ? 'white' : 'black' });
  board.setArrows([{ from: shown.slice(0, 2), to: shown.slice(2, 4), color: 'orange' }]);
  const fb = h('div', { class: 'feedback info' }, 'Check what the move leaves behind: every check, capture and threat the opponent has after it.');
  const btns = h('div', { class: 'controls' });
  const panel = h('div', { class: 'panel' },
    h('div', { class: 'label' }, (me === 'w' ? 'White' : 'Black') + ' to move'),
    h('div', { style: { fontSize: '1.25rem', fontWeight: 800, margin: '4px 0 8px' } }, `You are about to play ${san}.`),
    fb, btns);
  side.append(panel);
  stage.append(side);
  const say = (t, c) => { fb.className = 'feedback ' + c; fb.innerHTML = t; };
  const nextBtn = () => h('button', { class: 'btn', onclick: redraw }, 'Next ▶');
  const link = h('a', { class: 'small', href: 'https://lichess.org/training/' + pid, target: '_blank', rel: 'noopener' }, 'source position on Lichess');

  function answer(saysBlunder) {
    btns.textContent = '';
    const right = saysBlunder === showBlunder;
    if (!showBlunder) {
      score('safe', right);
      const bl = new Chess(fen).move(uciToMove(blunder)).san;
      say(right ? `Correct — <b>${san}</b> is fine here. (In the game, <b>${bl}</b> was played instead and lost material.)`
        : `<b>${san}</b> is actually safe; Stockfish prefers it. The move that loses here is <b>${bl}</b>. Seeing ghosts costs time — check concretely.`, right ? 'ok' : 'warn');
      btns.append(nextBtn()); panel.append(link);
      return;
    }
    if (!right) {
      score('safe', false);
      prove(`It is a blunder. <b>${san}</b> was played in a real game and punished.`, 'no');
    } else prove(`Right, it is a blunder. Now prove it:`, 'ok', true);
  }
  function prove(msg, cls, scored) {
    // the user now plays the opponent's punishing reply
    chess.move(uciToMove(blunder));
    board.setArrows([]);
    board.setPosition(chess.fen(), { lastMove: [blunder.slice(0, 2), blunder.slice(2, 4)] });
    board.flip();
    const want = refute.split(' ')[0];
    say(`${msg} play the reply that punishes it (you are now the other side).`, cls);
    let tries = 0;
    board.enableMoves(chess, {
      color: chess.turn(),
      onMove: mv => {
        const uci = mv.from + mv.to + (mv.promotion || '');
        if (uci === want || chess.isCheckmate()) {
          if (scored) score('safe', tries === 0);
          board.disableMoves(); board.mark(mv.to, 'good');
          say(`<b>${mv.san}</b> — that is the punishment. Before every move, ask what the opponent's forcing replies are.`, 'ok');
          btns.textContent = ''; btns.append(nextBtn()); panel.append(link);
        } else {
          tries++;
          chess.undo(); board.sync([blunder.slice(0, 2), blunder.slice(2, 4)]);
          if (tries >= 2) {
            const s = new Chess(chess.fen()).move(uciToMove(want));
            board.setArrows([{ from: s.from, to: s.to, color: 'green' }]);
            say(`The punishing move is <b>${s.san}</b>. Play it.`, 'warn');
          } else say(`Not that one. Look at checks, captures and threats.`, 'no');
        }
      },
    });
    btns.textContent = '';
    btns.append(h('button', { class: 'btn sec sm', onclick: redraw }, 'Skip'));
  }
  btns.append(h('button', { class: 'btn', onclick: () => answer(false) }, '✓ Safe'),
    h('button', { class: 'btn', style: { background: '#c9402f', boxShadow: '0 4px 0 #8a2a1f' }, onclick: () => answer(true) }, '✗ Blunder'));
  panel.append(h('div', { class: 'small dim' }, `Lichess puzzle rating ${rating}`));
}

/* ----------------------------------------------------------------- shared */
function randomPosition(pz) {
  const cats = ['hanging', 'fork', 'pin', 'discovered', 'mate2', 'removedefender', 'trapped'].filter(c => pz.puzzles[c]);
  const p = pick(pz.puzzles[pick(cats)]);
  const chess = new Chess(p[1]);
  chess.move(uciToMove(p[2].split(' ')[0]));
  return chess;
}

/* ------------------------------------------------------------ 2. loose pieces */
function loosePieces(stage, pz, redraw) {
  let chess, loose;
  for (let i = 0; i < 30; i++) {
    chess = randomPosition(pz);
    loose = [];
    for (const row of chess.board()) for (const p of row) {
      if (!p || p.type === 'k' || p.type === 'p') continue;
      if (chess.attackers(p.square, p.color).length === 0) loose.push(p.square);
    }
    if (loose.length >= 1 && loose.length <= 6) break;
  }
  const side = h('div', { class: 'board-side' });
  const chosen = new Set();
  let checked = false;
  const board = new Board(side, {
    fen: chess.fen(), orientation: chess.turn() === 'w' ? 'white' : 'black',
    onSquareClick: sq => {
      if (checked) return;
      const p = chess.get(sq);
      if (!p || p.type === 'k' || p.type === 'p') return;
      if (chosen.has(sq)) chosen.delete(sq); else chosen.add(sq);
      board.setMarks(Object.fromEntries([...chosen].map(s => [s, 'mark'])));
    },
  });
  const fb = h('div', { class: 'feedback info' }, 'Click the undefended pieces of both colours, then press Check.');
  const btn = h('button', { class: 'btn', onclick: () => {
    if (checked) return redraw();
    checked = true;
    const marks = {};
    let missed = 0, wrong = 0;
    for (const s of loose) { if (chosen.has(s)) marks[s] = 'good'; else { marks[s] = 'hint'; missed++; } }
    for (const s of chosen) if (!loose.includes(s)) { marks[s] = 'bad'; wrong++; }
    board.setMarks(marks);
    const ok = !missed && !wrong;
    score('loose', ok);
    const attacked = loose.filter(s => chess.attackers(s, chess.get(s).color === 'w' ? 'b' : 'w').length > 0);
    const hang = attacked.length ? ` Loose <b>and attacked right now</b>: ${attacked.map(s => `${pieceName[chess.get(s).type]} on ${s}`).join(', ')}.` : '';
    fb.className = 'feedback ' + (ok ? 'ok' : 'no');
    fb.innerHTML = (ok ? `All ${loose.length} found.` : `${missed} missed (blue), ${wrong} wrong (red). Green = found.`) + hang;
    btn.textContent = 'Next ▶';
  } }, 'Check');
  side.append(h('div', { class: 'panel' }, h('div', { class: 'label' }, (chess.turn() === 'w' ? 'White' : 'Black') + ' to move'),
    h('div', { style: { fontSize: '1.2rem', fontWeight: 800, margin: '4px 0 8px' } }, 'Which pieces are loose?'), fb, h('div', { class: 'controls' }, btn)));
  stage.append(side);
}

/* --------------------------------------------------------- 3. checks & captures */
function countForcing(stage, pz, redraw) {
  let chess, checks, caps;
  for (let i = 0; i < 30; i++) {
    chess = randomPosition(pz);
    const ms = chess.moves({ verbose: true });
    checks = ms.filter(m => /[+#]/.test(m.san));
    caps = ms.filter(m => m.captured);
    if (checks.length + caps.length >= 2 && checks.length <= 7 && caps.length <= 9) break;
  }
  const side = h('div', { class: 'board-side' });
  const board = new Board(side, { fen: chess.fen(), orientation: chess.turn() === 'w' ? 'white' : 'black' });
  const who = chess.turn() === 'w' ? 'White' : 'Black';
  const picker = (max, onPick) => {
    const row = h('div', { class: 'controls' });
    for (let i = 0; i <= max; i++) row.append(h('button', { class: 'btn sec sm', onclick: e => { row.querySelectorAll('button').forEach(b => b.classList.add('sec')); e.target.classList.remove('sec'); onPick(i); } }, String(i)));
    return row;
  };
  let a = null, b = null;
  const fb = h('div', { class: 'feedback info' }, 'Count without moving the pieces.');
  const btn = h('button', { class: 'btn', disabled: true, onclick: () => {
    if (btn.dataset.done) return redraw();
    const ok = a === checks.length && b === caps.length;
    score('count', ok);
    fb.className = 'feedback ' + (ok ? 'ok' : 'no');
    fb.innerHTML = `${who} has <b>${checks.length}</b> check${checks.length === 1 ? '' : 's'}${checks.length ? ' (' + checks.map(m => m.san).join(', ') + ')' : ''} and <b>${caps.length}</b> capture${caps.length === 1 ? '' : 's'}${caps.length ? ' (' + caps.map(m => m.san).join(', ') + ')' : ''}.`;
    board.setArrows([...checks.map(m => ({ from: m.from, to: m.to, color: 'red' })), ...caps.filter(m => !/[+#]/.test(m.san)).map(m => ({ from: m.from, to: m.to, color: 'orange' }))]);
    btn.textContent = 'Next ▶'; btn.dataset.done = '1';
  } }, 'Check');
  const enable = () => { if (a != null && b != null) btn.removeAttribute('disabled'); };
  side.append(h('div', { class: 'panel' }, h('div', { class: 'label' }, who + ' to move'),
    h('div', { style: { fontWeight: 800, marginTop: '6px' } }, `How many checks can ${who} give?`), picker(7, v => { a = v; enable(); }),
    h('div', { style: { fontWeight: 800 } }, `How many captures can ${who} make?`), picker(9, v => { b = v; enable(); }),
    fb, h('div', { class: 'controls' }, btn), h('div', { class: 'small dim' }, 'Red arrows = checks, orange = captures.')));
  stage.append(side);
}

/* ------------------------------------------------------- 4. think it through */
const VALUE = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 100 };
const nm = (c, sq) => `${pieceName[c.get(sq).type]} on ${sq}`;

function routine(stage, pz, redraw) {
  const cats = ['hanging', 'fork', 'pin', 'mate1', 'mate2', 'backrank', 'discovered', 'removedefender', 'skewer', 'trapped', 'f2f7'].filter(c => pz.puzzles[c]);
  let p;
  for (let i = 0; i < 50; i++) { p = pick(pz.puzzles[pick(cats)]); if (p[3] <= 1450) break; }
  const before = new Chess(p[1]);
  const moves = p[2].split(' ');
  const pos = new Chess(p[1]);
  const opp = pos.move(uciToMove(moves[0]));
  const me = pos.turn(), him = me === 'w' ? 'b' : 'w';
  let dead = false;

  // ---- what his move did (computed from the two positions)
  const attackedNow = [], leftLoose = [];
  for (const row of pos.board()) for (const q of row) {
    if (!q) continue;
    if (q.color === me && q.type !== 'k') {
      const a1 = pos.attackers(q.square, him).length;
      const a0 = before.get(q.square)?.type === q.type && before.get(q.square)?.color === me ? before.attackers(q.square, him).length : 0;
      if (a1 > a0) {
        const def = pos.attackers(q.square, me).length;
        const cheapest = Math.min(...pos.attackers(q.square, him).map(s => VALUE[pos.get(s).type]));
        attackedNow.push({ sq: q.square, note: !def ? 'undefended' : cheapest < VALUE[q.type] ? 'by a cheaper piece' : '' });
      }
    }
    if (q.color === him && q.type !== 'k' && q.square !== opp.to) {
      const d0 = before.get(q.square) ? before.attackers(q.square, him).length : 0;
      const d1 = pos.attackers(q.square, him).length;
      if (d1 < d0 && d1 === 0) leftLoose.push(q.square);
    }
  }
  const side = h('div', { class: 'board-side' });
  const board = new Board(side, { fen: pos.fen(), orientation: me === 'w' ? 'white' : 'black' });
  board.setLastMove([opp.from, opp.to]);
  const panel = h('div', { class: 'panel' });
  side.append(panel);
  stage.append(side);
  const steps = h('ol', { class: 'routine-steps' });
  const body = h('div');
  panel.append(h('div', { class: 'label' }, `You are ${me === 'w' ? 'White' : 'Black'} · he just played ${opp.san}`), steps, body);
  const titles = ['What does his move do?', 'Forcing moves, both sides', 'Choose your move', 'Is it safe?', 'Last look'];
  const setStep = k => {
    steps.textContent = '';
    titles.forEach((t, i) => steps.append(h('li', { class: i === k ? 'on' : i < k ? 'done' : '' }, t)));
    body.textContent = '';
  };
  const fb = (t, c) => h('div', { class: 'feedback ' + c, html: t });
  let firstTry = true;

  // ---- step 1: click the pieces his move attacks
  function step1() {
    setStep(0);
    const chosen = new Set();
    board.onSquareClick = sq => {
      const q = pos.get(sq);
      if (!q || q.type === 'k') return;
      if (chosen.has(sq)) chosen.delete(sq); else chosen.add(sq);
      board.setMarks(Object.fromEntries([...chosen].map(s => [s, 'mark'])));
    };
    body.append(h('p', null, `Click every piece of yours that <b>${opp.san}</b> attacks now — and any of <i>his</i> pieces it left without a defender. Then check.`.replace(/<[^>]+>/g, '')),
      h('div', { class: 'controls' }, h('button', { class: 'btn', onclick: () => {
        board.onSquareClick = null;
        const want = new Set([...attackedNow.map(a => a.sq), ...leftLoose]);
        const marks = {};
        let miss = 0, wrong = 0;
        for (const s of want) { if (chosen.has(s)) marks[s] = 'good'; else { marks[s] = 'hint'; miss++; } }
        for (const s of chosen) if (!want.has(s)) { marks[s] = 'bad'; wrong++; }
        board.setMarks(marks);
        if (miss || wrong) firstTry = false;
        const lines = [];
        if (pos.inCheck()) lines.push('It gives <b>check</b>.');
        if (opp.captured) lines.push(`It took your ${pieceName[opp.captured]} on ${opp.to}.`);
        if (attackedNow.length) lines.push('It attacks your ' + attackedNow.map(a => `${nm(pos, a.sq)}${a.note ? ' (' + a.note + ')' : ''}`).join(', ') + '.');
        if (leftLoose.length) lines.push('It left his ' + leftLoose.map(s => nm(pos, s)).join(', ') + ' without a defender.');
        if (!lines.length) lines.push('Nothing new is attacked and nothing was left loose — a quiet move. Then ask what he is preparing.');
        body.append(fb((miss || wrong ? `${miss} missed (blue), ${wrong} wrong (red). ` : 'Exactly right. ') + lines.join(' '), miss || wrong ? 'warn' : 'ok'),
          h('div', { class: 'controls' }, h('button', { class: 'btn', onclick: step2 }, 'Next: forcing moves ▶')));
      } }, 'Check'), h('button', { class: 'btn sec sm', onclick: redraw }, 'Skip position')));
  }
  // ---- step 2: forcing moves for both sides
  function step2() {
    setStep(1); board.clearMarks();
    const mine = pos.moves({ verbose: true });
    const checks = mine.filter(m => /[+#]/.test(m.san)), caps = mine.filter(m => m.captured && !/[+#]/.test(m.san));
    let his = [];
    if (!pos.inCheck()) {
      try {
        const f = pos.fen().split(' '); f[1] = him; f[3] = '-';
        const flip = new Chess(f.join(' '));
        his = flip.moves({ verbose: true }).filter(m => /[+#]/.test(m.san) || (m.captured && (VALUE[m.captured] > VALUE[m.piece] || flip.attackers(m.to, me).length === 0)));
      } catch { /* position cannot be flipped */ }
    }
    board.setArrows([...checks.map(m => ({ from: m.from, to: m.to, color: 'green' })), ...caps.map(m => ({ from: m.from, to: m.to, color: 'yellow' })),
      ...his.map(m => ({ from: m.from, to: m.to, color: 'red' }))]);
    body.append(h('p', null, 'Before choosing, list them. Green: your checks · yellow: your captures · red: what he threatens if you ignore it (checks and captures that win material).'),
      fb(`<b>Your checks:</b> ${checks.map(m => m.san).join(', ') || 'none'}<br><b>Your captures:</b> ${caps.map(m => m.san).join(', ') || 'none'}<br><b>His threats:</b> ${pos.inCheck() ? 'you are in check — deal with it first' : his.map(m => m.san).join(', ') || 'none'}`, 'info'),
      h('div', { class: 'controls' }, h('button', { class: 'btn', onclick: step3 }, 'Next: choose your move ▶')));
  }
  // ---- step 3 + 4: play a move, then the engine checks it
  function step3() {
    setStep(2); board.setArrows([]);
    body.append(h('p', null, 'Pick two or three candidates in your head — forcing moves first — and play the one you would play in a game.'));
    const scan = getEngine().search(pos.fen(), { depth: 13, multipv: 3 });
    const game = new Chess(pos.fen());
    board.enableMoves(game, { color: me, onMove: async mv => {
      board.disableMoves();
      setStep(3);
      body.append(fb('Checking your move…', 'info'));
      const [b0, a] = game.isGameOver() ? [await scan, { lines: [], best: null }] : await Promise.all([scan, getEngine().search(game.fen(), { depth: 13 })]);
      if (dead) return;
      const best = lineScore(b0.lines[0]);
      const after = game.isGameOver() ? (game.isCheckmate() ? 100000 : 0) : -lineScore(a.lines[0]);
      const loss = best - after;
      const isSolution = mv.from + mv.to + (mv.promotion || '') === moves[1];
      const ok = isSolution || loss < 80;
      if (!ok) firstTry = false;
      body.textContent = '';
      const reply = a.best ? new Chess(game.fen()).move(uciToMove(a.best)) : null;
      if (reply) board.setArrows([{ from: reply.from, to: reply.to, color: ok ? 'blue' : 'red' }]);
      const cands = b0.lines.map(l => { const c = new Chess(pos.fen()); const s = c.move(uciToMove(l.pv[0])).san; return l.mate != null ? `${s} (mate in ${Math.abs(l.mate)})` : `${s} (${(l.cp / 100).toFixed(1)})`; });
      body.append(fb(ok ? `<b>${mv.san}</b> is safe and good${isSolution ? ' — it is the move that wins here' : ''}.${reply ? ` His best answer is ${reply.san}.` : ''}`
        : `<b>${mv.san}</b> ${b0.lines[0]?.mate > 0 ? `misses a forced mate (mate in ${b0.lines[0].mate} was there)` : loss > 250 ? `loses material or worse — about ${(loss / 100).toFixed(1)} pawns worse than the best move` : `is not the best — about ${(loss / 100).toFixed(1)} pawns worse than the best move`}.${reply ? ` His answer: <b>${reply.san}</b> (red arrow).` : ''}`, ok ? 'ok' : 'no'),
        h('p', { class: 'small muted' }, `Stockfish's top candidates: ${cands.join(' · ')} (pawns, from your side).`),
        h('div', { class: 'controls' }, h('button', { class: 'btn', onclick: () => step5(ok) }, 'Next: last look ▶')));
    } });
  }
  function step5(ok) {
    setStep(4);
    const sol = new Chess(pos.fen()).move(uciToMove(moves[1]));
    score('routine', firstTry && ok);
    body.append(fb(`The key move in this position was <b>${sol.san}</b>. `
      + 'In a game, step 5 is the moment before you let go: mate in one against you? Anything simply hanging?', firstTry && ok ? 'ok' : 'warn'),
      h('div', { class: 'controls' }, h('button', { class: 'btn', onclick: redraw }, 'Next position ▶')),
      h('p', { class: 'small dim' }, `Position from the Lichess puzzle database (rating ${p[3]}).`));
  }
  step1();
  return () => { dead = true; board.onSquareClick = null; };
}

export async function render(main, args) {
  const [data, pz, prof] = await Promise.all([loadJSON('data/safety.json'), loadJSON('data/puzzles.json'), loadJSON('data/profile.json').catch(() => null)]);
  const tab = TABS.find(t => t.id === args[0]) || TABS[0];
  const wrap = h('div', { class: 'wrap' });
  wrap.append(h('div', { class: 'hero' }, h('h1', null, 'Blunder Check'),
    h('p', { class: 'muted', style: { margin: 0, maxWidth: '700px' } }, (prof ? `${prof.facts.lossesUnder25} of your ${prof.facts.losses} rapid losses were over inside 25 moves — ` : 'Most games below 1300 are decided early — ') + 'decided by pieces left hanging and threats that were not looked at. These drills build the habit the book describes: before you let go of a piece, check that the move is safe.'),
    h('p', { style: { margin: '10px 0 0' } }, h('a', { href: '#/book/safety-check' }, 'Read the chapter: The safety check →'))));
  const tabs = h('div', { class: 'tabs' });
  TABS.forEach(t => tabs.append(h('button', { class: t.id === tab.id ? 'on' : '', onclick: () => { location.hash = '#/safety/' + t.id; } }, t.name)));
  const stage = h('div', { class: 'card' });
  const info = h('div', { class: 'row', style: { marginBottom: '12px' } });
  wrap.append(tabs, info, stage);
  main.append(wrap);
  let cleanup = null;
  const draw = () => {
    cleanup?.(); cleanup = null;
    stage.textContent = '';
    info.textContent = '';
    info.append(h('span', { class: 'muted' }, tab.blurb), h('span', { class: 'spacer' }), h('span', { class: 'pill b' }, scoreText(tab.id)));
    if (tab.id === 'safe') safeOrBlunder(stage, data, draw);
    else if (tab.id === 'loose') loosePieces(stage, pz, draw);
    else if (tab.id === 'count') countForcing(stage, pz, draw);
    else cleanup = routine(stage, pz, draw);
  };
  draw();
  return () => cleanup?.();
}
