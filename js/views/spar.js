// Sparring: play a game against a Stockfish-based bot that steers into a chosen opening.
import { Chess } from '../../vendor/chess.js';
import { h, loadJSON, sleep, uciToMove, fmtClock, toast } from '../util.js';
import { store, touchToday } from '../store.js';
import { Board } from '../board.js';
import { botMove, BOT_LEVELS, getEngine, lineScore, fmtScore } from '../engine.js';
import { loadBook, citeChip } from './book.js';

const key = fen => fen.split(' ').slice(0, 4).join(' ');

function lobby(main, data, book) {
  const wrap = h('div', { class: 'wrap' });
  wrap.append(h('div', { class: 'hero' }, h('h1', null, 'Sparring'),
    h('p', { class: 'muted', style: { margin: 0, maxWidth: '720px' } }, 'Pick what the opponent plays and practise meeting it. The bot follows the opening, then plays on with Stockfish at the level you choose. Turn on the blunder alarm to be stopped whenever a move drops material — the same check you should be running yourself.')));
  const level = h('select', null, BOT_LEVELS.map(l => h('option', { value: l.id }, l.name)));
  level.value = store.get('spar.level', 2);
  level.addEventListener('change', () => store.set('spar.level', Number(level.value)));
  const clock = h('select', null, h('option', { value: '0' }, 'No clock'), h('option', { value: '600' }, '10 minutes each'), h('option', { value: '900' }, '15 minutes each'));
  clock.value = store.get('spar.clock', '600');
  clock.addEventListener('change', () => store.set('spar.clock', clock.value));
  const alarm = h('input', { type: 'checkbox' });
  alarm.checked = store.get('spar.alarm', true);
  alarm.addEventListener('change', () => store.set('spar.alarm', alarm.checked));
  wrap.append(h('div', { class: 'card row', style: { marginBottom: '18px' } },
    h('div', null, h('div', { class: 'label' }, 'Opponent'), level),
    h('div', null, h('div', { class: 'label' }, 'Clock'), clock),
    h('label', { class: 'chk' }, alarm, 'Blunder alarm (asks "are you sure?" when a move loses material)')));
  for (const g of data.groups) {
    wrap.append(h('h2', null, g.title), g.blurb ? h('p', { class: 'muted', style: { marginTop: '-6px' } }, g.blurb) : null);
    const grid = h('div', { class: 'grid g3' });
    for (const o of g.items) {
      const rec = store.get('spar.rec.' + o.id);
      grid.append(h('a', { class: 'tile', href: '#/spar/' + o.id },
        h('h3', null, o.name),
        h('div', { class: 'muted small' }, o.moves || 'Starting position'),
        h('div', { class: 'small', style: { marginTop: '6px' } }, h('span', { class: 'pill ' + (o.you === 'w' ? '' : 'b') }, 'You are ' + (o.you === 'w' ? 'White' : 'Black')),
          o.freq ? h('span', { class: 'pill o' }, o.freq) : null,
          rec ? h('span', { class: 'pill g' }, `+${rec.w} =${rec.d} −${rec.l}`) : null)));
    }
    wrap.append(grid);
  }
  main.append(wrap);
}

function game(main, data, book, o) {
  const you = o.you;
  const levelId = store.get('spar.level', 2);
  const useAlarm = store.get('spar.alarm', true);
  const base = Number(store.get('spar.clock', '600')) * 1000;
  const chess = new Chess();
  let dead = false, over = false, evalBefore = null, lastStamp = Date.now();
  const time = { w: base, b: base };
  const wrap = h('div', { class: 'wrap' });
  const side = h('div', { class: 'board-side' });
  const left = h('div', { style: { flex: '1 1 380px', maxWidth: '560px' } });
  const barTop = h('div', { class: 'player-bar' }), barBot = h('div', { class: 'player-bar' });
  const clockTop = h('span', { class: 'clock' }), clockBot = h('span', { class: 'clock' });
  barTop.append(h('img', { src: `img/pieces/${you === 'w' ? 'b' : 'w'}K.svg`, width: 22, alt: '' }), 'Bot · ' + BOT_LEVELS.find(l => l.id === levelId).name.split(' — ')[0], clockTop);
  barBot.append(h('img', { src: `img/pieces/${you}K.svg`, width: 22, alt: '' }), 'You', clockBot);
  left.append(barTop);
  const board = new Board(left, { orientation: you === 'w' ? 'white' : 'black', fen: chess.fen(), wrap: false });
  left.append(barBot);
  const fb = h('div', { class: 'feedback info' });
  const movesEl = h('div', { class: 'moves' });
  const tips = h('div', { class: 'card', style: { background: 'var(--card-2)', marginTop: '12px' } });
  const panel = h('div', { class: 'panel' });
  const say = (t, c = 'info') => { fb.className = 'feedback ' + c; fb.innerHTML = t; };
  panel.append(h('div', { class: 'row' }, h('a', { class: 'btn ghost sm', href: '#/spar' }, '← Openings'), h('h2', { style: { margin: 0 } }, o.name)), fb, movesEl,
    h('div', { class: 'controls' },
      h('button', { class: 'btn sec sm', onclick: () => takeBack() }, '↶ Take back'),
      h('button', { class: 'btn sec sm', onclick: () => resign() }, '⚑ Resign'),
      h('button', { class: 'btn sec sm', onclick: () => { navigator.clipboard?.writeText(pgn()); toast('PGN copied — paste it into your analysis tool'); } }, 'Copy PGN'),
      h('button', { class: 'btn sec sm', onclick: () => { location.hash = '#/spar/' + o.id + '/' + Date.now(); } }, 'New game')), tips);
  side.append(left, panel);
  wrap.append(side);
  main.append(wrap);

  if (o.tips?.length) {
    tips.append(h('div', { class: 'label', style: { marginBottom: '6px' } }, 'What the sources say about meeting this'));
    const ul = h('ul', { style: { margin: 0, paddingLeft: '18px' }, class: 'small' });
    for (const t of o.tips) { const li = h('li', { html: t.html, style: { marginBottom: '6px' } }); (t.cites || []).forEach(c => li.append(citeChip(book, c))); ul.append(li); }
    tips.append(ul);
    if (o.chapter) tips.append(h('p', { class: 'small', style: { margin: '8px 0 0' } }, h('a', { href: '#/book/' + o.chapter }, 'Read the chapter →')));
  } else tips.remove();

  const pgn = () => {
    const c = new Chess();
    c.setHeader?.('Event', 'Project 1300 sparring'); c.setHeader?.('White', you === 'w' ? 'You' : 'Bot'); c.setHeader?.('Black', you === 'b' ? 'You' : 'Bot');
    for (const m of chess.history()) c.move(m);
    return c.pgn();
  };
  function renderMoves() {
    movesEl.textContent = '';
    chess.history().forEach((san, i) => {
      if (i % 2 === 0) movesEl.append(h('span', { class: 'num' }, (i / 2 + 1) + '.'));
      movesEl.append(h('span', { class: 'mv' }, san), ' ');
    });
    movesEl.scrollTop = 1e6;
  }
  function drawClocks() {
    if (!base) { clockTop.textContent = clockBot.textContent = '–'; return; }
    const opp = you === 'w' ? 'b' : 'w';
    clockTop.textContent = fmtClock(time[opp]); clockBot.textContent = fmtClock(time[you]);
    clockTop.classList.toggle('on', !over && chess.turn() === opp); clockBot.classList.toggle('on', !over && chess.turn() === you);
  }
  const tick = setInterval(() => {
    if (over || !base || chess.history().length < 2) { lastStamp = Date.now(); drawClocks(); return; }
    const now = Date.now(); time[chess.turn()] -= now - lastStamp; lastStamp = now;
    if (time[chess.turn()] <= 0) end(chess.turn() === you ? 'l' : 'w', chess.turn() === you ? 'You ran out of time.' : 'The bot ran out of time — you win.');
    drawClocks();
  }, 200);

  function end(res, text) {
    if (over) return;
    over = true;
    board.disableMoves(); drawClocks();
    store.update('spar.rec.' + o.id, r => ({ w: (r?.w || 0) + (res === 'w' ? 1 : 0), d: (r?.d || 0) + (res === 'd' ? 1 : 0), l: (r?.l || 0) + (res === 'l' ? 1 : 0) }), null);
    touchToday('spar');
    say(text + ' Copy the PGN and run it through your analysis tool — then log the mistakes under My Games.', res === 'w' ? 'ok' : res === 'l' ? 'no' : 'warn');
  }
  function checkEnd() {
    if (chess.isCheckmate()) { end(chess.turn() === you ? 'l' : 'w', chess.turn() === you ? 'Checkmate — you lost.' : 'Checkmate — you won!'); return true; }
    if (chess.isDraw() || chess.isStalemate() || chess.isThreefoldRepetition()) { end('d', chess.isStalemate() ? 'Stalemate — draw.' : 'Draw.'); return true; }
    return false;
  }
  function resign() { if (!over) end('l', 'You resigned.'); }
  function takeBack() {
    if (over || chess.turn() !== you || chess.history().length < 2) return;
    chess.undo(); chess.undo();
    board.sync(null); board.setArrows([]); renderMoves();
    prepare();
    say('Move taken back.');
  }

  // Look the position over before the user moves, so the alarm can compare afterwards.
  function prepare() {
    evalBefore = useAlarm ? getEngine().search(chess.fen(), { depth: 10 }) : null;
    board.setMoveColor(you);
  }

  async function botTurn() {
    if (dead || over) return;
    board.setMoveColor('none');
    const fen = chess.fen();
    const bookMove = o.book?.[key(fen)];
    const [uci] = await Promise.all([bookMove ? Promise.resolve(bookMove) : botMove(fen, levelId), sleep(bookMove ? 500 : 350)]);
    if (dead || over || chess.fen() !== fen || !uci) return;
    let mv;
    try { mv = chess.move(uciToMove(uci)); } catch { mv = chess.move(uciToMove(await botMove(fen, levelId))); }
    board.setPosition(chess.fen(), { lastMove: [mv.from, mv.to] });
    renderMoves(); lastStamp = Date.now();
    if (checkEnd()) return;
    if (bookMove && o.notes?.[key(chess.fen())]) say(o.notes[key(chess.fen())]);
    prepare();
  }

  async function userMove(mv) {
    renderMoves(); lastStamp = Date.now();
    board.setArrows([]);
    if (checkEnd()) return;
    if (useAlarm && evalBefore) {
      board.setMoveColor('none');
      const before = await evalBefore;
      const after = await getEngine().search(chess.fen(), { depth: 10 });
      if (dead) return;
      const b = lineScore(before.lines[0]), a = -lineScore(after.lines[0]);
      if (b - a >= 250 && b > -500 && before.best !== mv.from + mv.to + (mv.promotion || '')) {
        const reply = after.best ? new Chess(chess.fen()).move(uciToMove(after.best)) : null;
        const bestSan = new Chess(mv.before).move(uciToMove(before.best)).san;
        const mated = after.lines[0]?.mate != null && after.lines[0].mate > 0;
        const cost = mated ? 'allows a forced checkmate' : `drops about ${Math.round((b - a) / 100)} pawns' worth`;
        say(`<b>Blunder alarm:</b> ${mv.san} ${cost}${reply ? ` (the bot has <b>${reply.san}</b>)` : ''}. A better move was <b>${bestSan}</b>.<br>` +
          '<button class="btn sm" id="tb">Take it back and think again</button> <button class="btn sec sm" id="go">Play it anyway</button>', 'no');
        if (reply) board.setArrows([{ from: reply.from, to: reply.to, color: 'red' }]);
        store.update('spar.alarms', n => (n || 0) + 1, 0);
        fb.querySelector('#tb').onclick = () => { chess.undo(); board.sync(null); board.setArrows([]); renderMoves(); say('Run the check first: what are the opponent\'s checks, captures and threats after your move?'); prepare(); };
        fb.querySelector('#go').onclick = () => { board.setArrows([]); say('Played.'); botTurn(); };
        return;
      }
    }
    if (chess.history().length === 24) {
      getEngine().search(chess.fen(), { depth: 12 }).then(r => { if (!dead && !over) say(`After 12 moves Stockfish rates the position ${fmtScore(r.lines[0], chess.turn())} (plus = good for White). Keep playing.`); });
    }
    botTurn();
  }

  async function intro() {
    board.enableMoves(chess, { color: 'none', onMove: userMove });
    renderMoves(); drawClocks();
    if (o.line?.length) {
      say('Setting up the opening…');
      for (const san of o.line) {
        await sleep(420);
        if (dead) return;
        const mv = chess.move(san);
        board.setPosition(chess.fen(), { lastMove: [mv.from, mv.to] });
        renderMoves();
      }
    }
    lastStamp = Date.now();
    say(o.start || 'Your move.');
    if (chess.turn() === you) prepare(); else botTurn();
  }
  intro();
  return () => { dead = true; clearInterval(tick); };
}

export async function render(main, args) {
  const [data, book] = await Promise.all([loadJSON('data/openings.json'), loadBook()]);
  if (args[0] === 'line' && args[1]) {
    const od = await loadJSON('data/opening_lines.json');
    const l = od.lines[args[1]];
    if (l) {
      const op = od.openings[l.opening];
      const o = { id: `line/${l.id}/${args[2] || op.side}`, name: `${op.name}: ${l.name}`, you: args[2] === 'b' ? 'b' : args[2] === 'w' ? 'w' : op.side,
        line: l.main.map(p => p.san), chapter: op.chapter, tips: [],
        start: 'The line is finished — now play the position out. The bot takes over from here.' };
      return game(main, data, book, o);
    }
  }
  const o = data.groups.flatMap(g => g.items).find(x => x.id === args[0]);
  if (o) return game(main, data, book, o);
  lobby(main, data, book);
  return null;
}
