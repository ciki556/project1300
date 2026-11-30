// "Play this position out" component: you against the strongest defence available
// (Lichess tablebase when online and ≤7 pieces, otherwise Stockfish). Used by the endgame
// trainer and by "play it out" boards inside chapters.
import { Chess } from '../vendor/chess.js';
import { h, sleep, uciToMove, rand, FILES } from './util.js';
import { Board } from './board.js';
import { judge, bestReply, getEngine } from './engine.js';

const GOAL_TEXT = {
  mate: 'Checkmate the king.',
  win: 'Win: promote a pawn safely (or checkmate).',
  draw: 'Hold the draw.',
};

/** Random legal positions for the basic mates, so the drill is different every time. */
export function randomMatePosition(kind) {
  const pieces = { KQK: ['Q'], KRK: ['R'], KRRK: ['R', 'R'], KBBK: ['B', 'B'] }[kind] || ['Q'];
  for (let tries = 0; tries < 500; tries++) {
    const used = new Set();
    const sq = () => { let s; do { s = FILES[rand(8)] + (1 + rand(8)); } while (used.has(s)); used.add(s); return s; };
    const board = {};
    const bk = FILES[2 + rand(4)] + (3 + rand(4)); used.add(bk); board[bk] = 'k';   // defender starts near the centre
    board[sq()] = 'K';
    for (const p of pieces) board[sq()] = p;
    if (kind === 'KBBK') {
      const bs = Object.entries(board).filter(([, p]) => p === 'B').map(([s]) => (FILES.indexOf(s[0]) + Number(s[1])) % 2);
      if (bs[0] === bs[1]) continue;
    }
    let fen = '';
    for (let r = 8; r >= 1; r--) {
      let empty = 0;
      for (const f of FILES) {
        const p = board[f + r];
        if (p) { if (empty) { fen += empty; empty = 0; } fen += p; } else empty++;
      }
      if (empty) fen += empty;
      if (r > 1) fen += '/';
    }
    fen += ' w - - 0 1';
    try {
      const c = new Chess(fen);
      if (c.isGameOver() || c.inCheck()) continue;
      // Black must not be able to capture a piece at once, and must not be in check with White to move
      const flipped = new Chess(fen.replace(' w ', ' b '));
      if (flipped.inCheck()) continue;
      if (flipped.moves({ verbose: true }).some(m => m.captured)) continue;
      return fen;
    } catch { /* illegal set-up, try again */ }
  }
  return '8/8/8/4k3/8/8/8/4K2Q w - - 0 1';
}

export class PlaySession {
  /**
   * spec: { fen | gen, side:'w'|'b', goal:'mate'|'win'|'draw', title, hint, hold (moves to survive for a draw) }
   */
  constructor(container, spec, { onDone } = {}) {
    this.spec = spec;
    this.onDone = onDone;
    this.dead = false;
    this.root = h('div', { class: 'board-side' });
    container.append(this.root);
    this.board = new Board(this.root, { orientation: spec.side === 'b' ? 'black' : 'white' });
    this.panel = h('div', { class: 'panel' });
    this.root.append(this.panel);
    this.goalEl = h('div', { class: 'label' }, 'Your task');
    this.goalText = h('div', { style: { fontWeight: 800, fontSize: '1.1rem', marginBottom: '6px' } });
    this.fb = h('div', { class: 'feedback info' });
    this.movesEl = h('div', { class: 'moves small', style: { maxHeight: '120px' } });
    this.btnBack = h('button', { class: 'btn sec sm', onclick: () => this.takeBack() }, '↶ Take back');
    this.btnHint = h('button', { class: 'btn sec sm', onclick: () => this.hint() }, '💡 Show best move');
    this.btnRestart = h('button', { class: 'btn sec sm', onclick: () => this.start() }, '⟲ Restart');
    this.srcEl = h('div', { class: 'small muted', style: { marginTop: '10px' } });
    this.panel.append(this.goalEl, this.goalText, this.fb, this.movesEl,
      h('div', { class: 'controls' }, this.btnBack, this.btnHint, this.btnRestart), this.srcEl);
    if (spec.hint) this.srcEl.append(h('div', { html: spec.hint }));
    this.start();
  }
  destroy() { this.dead = true; }

  say(text, cls = 'info') { this.fb.className = 'feedback ' + cls; this.fb.innerHTML = text; }

  start() {
    const spec = this.spec;
    this.fen0 = spec.gen ? randomMatePosition(spec.gen) : spec.fen;
    this.chess = new Chess(this.fen0);
    this.side = spec.side || this.chess.turn();
    this.goal = spec.goal || 'win';
    this.mistakes = 0; this.hints = 0; this.userMoves = 0; this.over = false;
    this.history = [];   // fen before each user move
    this.goalText.textContent = spec.task || GOAL_TEXT[this.goal];
    this.board.setArrows([]); this.board.clearMarks();
    this.board.setPosition(this.chess.fen(), { animate: false, lastMove: null });
    this.board.enableMoves(this.chess, { color: this.side, onMove: m => this.userMove(m) });
    this.renderMoves();
    this.say(this.goal === 'draw' ? 'You are defending. Find the moves that hold.' : 'Your move. Every move is checked: if you let the result slip, you will be told.');
    this.pending = judge(this.chess.fen());
    if (this.chess.turn() !== this.side) this.engineMove();
  }

  renderMoves() {
    const hist = this.chess.history();
    this.movesEl.textContent = hist.length ? '' : '—';
    const startNo = Number(this.fen0.split(' ')[5]) || 1;
    const blackFirst = this.fen0.split(' ')[1] === 'b';
    hist.forEach((san, i) => {
      const ply = i + (blackFirst ? 1 : 0);
      if (ply % 2 === 0) this.movesEl.append(h('span', { class: 'num' }, (startNo + ply / 2) + '.'));
      else if (i === 0) this.movesEl.append(h('span', { class: 'num' }, startNo + '…'));
      this.movesEl.append(h('span', { class: 'mv' }, san));
    });
    this.movesEl.scrollTop = 1e6;
  }

  async userMove(move) {
    if (this.over) return;
    const uci = move.from + move.to + (move.promotion || '');
    this.board.setArrows([]); this.board.clearMarks();
    this.history.push(move.before);
    this.userMoves++;
    this.renderMoves();
    this.board.setMoveColor('none');
    const before = await this.pending;
    if (this.dead) return;
    // how good is the position for me after my move?
    let after, slower = null;
    if (before.exact && before.moves[uci]) {
      after = before.moves[uci].verdict;
      const best = before.moves[before.best];
      if (after === 'win' && best && best.dtm != null && before.moves[uci].dtm != null) {
        const diff = Math.abs(before.moves[uci].dtm) - Math.abs(best.dtm);
        if (diff >= 8) slower = best.san;
      }
    } else {
      const j = await judge(this.chess.fen());
      if (this.dead) return;
      after = j.verdict === 'win' ? 'loss' : j.verdict === 'loss' ? 'win' : 'draw';
    }
    const need = this.goal === 'draw' ? ['draw', 'win'] : ['win'];
    const hadIt = need.includes(before.verdict);
    if (hadIt && !need.includes(after) && !this.chess.isCheckmate()) {
      this.mistakes++;
      let bestSan = '';
      if (before.best) { const c = new Chess(move.before); try { bestSan = c.move(uciToMove(before.best)).san; } catch { /* ignore */ } }
      const what = this.chess.isStalemate() ? 'Stalemate! The king has no legal move and is not in check, so the game is drawn.'
        : this.goal === 'draw' ? `<b>${move.san}</b> loses — the position was still a draw.`
        : `<b>${move.san}</b> lets the win slip — the position is now a ${after === 'draw' ? 'draw' : 'loss'}.`;
      this.say(`${what}${bestSan ? ` The move was <b>${bestSan}</b>.` : ''} ${before.exact ? '' : '<span class="small">(engine estimate)</span>'} Take it back and try again.`, 'no');
      this.board.mark(move.to, 'bad');
      if (before.best) this.board.setArrows([{ from: before.best.slice(0, 2), to: before.best.slice(2, 4), color: 'green' }]);
      this.board.setMoveColor('none');
      this.awaitingTakeBack = true;
      return;
    }
    if (this.checkEnd()) return;
    if (slower) this.say(`<b>${move.san}</b> still wins, but <b>${slower}</b> was quicker.`, 'warn');
    else this.say(`<b>${move.san}</b> — good.`, 'ok');
    await this.engineMove();
  }

  async engineMove() {
    this.board.setMoveColor('none');
    const fen = this.chess.fen();
    const [uci] = await Promise.all([bestReply(fen), sleep(350)]);
    if (this.dead || this.chess.fen() !== fen || !uci) return;
    const mv = this.chess.move(uciToMove(uci));
    this.board.setPosition(this.chess.fen(), { lastMove: [mv.from, mv.to] });
    this.renderMoves();
    if (this.checkEnd()) return;
    this.pending = judge(this.chess.fen());
    this.board.setMoveColor(this.side);
  }

  material(color) {
    let n = 0;
    for (const row of this.chess.board()) for (const p of row) if (p && p.color === color && p.type !== 'k') n += { p: 1, n: 3, b: 3, r: 5, q: 9 }[p.type];
    return n;
  }

  checkEnd() {
    const c = this.chess, me = this.side, opp = me === 'w' ? 'b' : 'w';
    let result = null, text = '';
    if (c.isCheckmate()) {
      const iWon = c.turn() !== me;
      result = iWon ? 'ok' : 'no';
      text = iWon ? 'Checkmate. Done!' : 'You were checkmated.';
      if (this.goal === 'draw' && iWon) result = 'ok';
    } else if (c.isStalemate() || c.isInsufficientMaterial() || c.isThreefoldRepetition() || c.isDraw()) {
      const why = c.isStalemate() ? 'Stalemate' : c.isInsufficientMaterial() ? 'Not enough material left to mate' : c.isThreefoldRepetition() ? 'Threefold repetition' : 'Fifty-move rule';
      if (this.goal === 'draw') { result = 'ok'; text = `${why} — draw. You held it.`; }
      else { result = 'no'; text = `${why} — only a draw. ${c.isStalemate() ? 'Always leave the lone king a move unless it is mate.' : ''}`; }
    } else if (this.goal === 'win' && this.promoted() ) {
      result = 'ok'; text = 'Your pawn has queened and the queen is safe — the rest is the basic queen mate. Done!';
    } else if (this.goal === 'draw' && c.turn() === me && (this.material(opp) === 0 || this.userMoves >= (this.spec.hold || 14))) {
      result = 'ok';
      text = this.material(opp) === 0 ? 'The danger is gone — draw.' : `You have held the position for ${this.userMoves} moves against best play. That is the drawing method.`;
    }
    if (!result) return false;
    this.finish(result, text);
    return true;
  }

  // "win" boards end once you have safely made a queen (the mate itself is a separate drill)
  promoted() {
    if (this.chess.turn() !== this.side) return false;      // wait for the opponent's reply first
    const start = new Chess(this.fen0);
    const hadPawn = start.board().flat().some(p => p && p.color === this.side && p.type === 'p');
    const hadHeavy = start.board().flat().some(p => p && p.color === this.side && (p.type === 'q'));
    const hasQueen = this.chess.board().flat().some(p => p && p.color === this.side && p.type === 'q');
    if (!hadPawn || hadHeavy || !hasQueen) return false;
    const opp = this.side === 'w' ? 'b' : 'w';
    return this.material(this.side) - this.material(opp) >= 8;
  }

  finish(result, text) {
    this.over = true;
    this.board.setMoveColor('none');
    const clean = result === 'ok' && this.mistakes === 0 && this.hints === 0;
    const extra = result === 'ok' ? (clean ? ' <b>Clean run.</b>' : ` (${this.mistakes} slip${this.mistakes === 1 ? '' : 's'}, ${this.hints} hint${this.hints === 1 ? '' : 's'} — repeat it until it is clean.)`) : ' Press Restart to try again.';
    this.say(text + extra, result);
    if (result === 'ok') this.onDone?.({ clean, mistakes: this.mistakes, hints: this.hints });
  }

  takeBack() {
    if (!this.history.length) return;
    const fen = this.history.pop();
    this.chess.load(fen);
    this.userMoves = Math.max(0, this.userMoves - 1);
    this.over = false; this.awaitingTakeBack = false;
    this.board.setArrows([]); this.board.clearMarks();
    this.board.setPosition(fen, { lastMove: null });
    this.board.setMoveColor(this.side);
    this.renderMoves();
    this.pending = judge(fen);
    this.say('Try again from here.');
  }

  async hint() {
    if (this.over || this.chess.turn() !== this.side) return;
    this.hints++;
    const j = await this.pending;
    if (this.dead || !j.best) return;
    this.board.setArrows([{ from: j.best.slice(0, 2), to: j.best.slice(2, 4), color: 'blue' }]);
  }
}

// warm the engine up as soon as any play board exists
getEngine();
