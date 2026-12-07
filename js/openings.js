// Opening lines: a step-through viewer that explains every move, and a drill where you play one side from memory.
import { Chess } from '../vendor/chess.js';
import { h, loadJSON, sleep, uciToMove, toast } from './util.js';
import { store, touchToday } from './store.js';
import { Board } from './board.js';

export const loadOpenings = () => loadJSON('data/opening_lines.json');

const DAY = 86400000;
const today = () => new Date().toISOString().slice(0, 10);
const key = (lineId, side) => `op.${lineId}.${side}`;
export const sideName = s => (s === 'w' ? 'White' : 'Black');

export function progress(lineId, side) { return store.get(key(lineId, side), null); }
export function learned(lineId, side) { const p = progress(lineId, side); return !!p && p.clean >= 2; }
export function isDue(lineId, side) {
  const p = progress(lineId, side);
  return !p || !p.due || p.due <= today();
}
export function recordRun(lineId, side, mode, mistakes) {
  if (mode === 'learn') { store.update(key(lineId, side), p => ({ runs: 0, clean: 0, interval: 0, ...(p || {}), learnt: true }), null); touchToday('opening'); return; }
  record(lineId, side, mistakes);
  store.update(key(lineId, side), p => ({ ...p, learnt: true }), null);
}
function record(lineId, side, mistakes) {
  store.update(key(lineId, side), p => {
    p = p || { runs: 0, clean: 0, interval: 0 };
    p.runs++;
    if (mistakes === 0) { p.clean++; p.interval = Math.min(32, Math.max(1, (p.interval || 0) * 2 || 1)); }
    else p.interval = 0;
    p.last = today();
    p.due = new Date(Date.now() + p.interval * DAY).toISOString().slice(0, 10);
    p.lastMistakes = mistakes;
    return p;
  }, null);
  touchToday('opening');
}

/** Which sides make sense to drill: in a trap line, only the side that springs the trap. */
export function drillSides(line) {
  if (!line.trap) return ['w', 'b'];
  if (line.victim) return [line.victim === 'w' ? 'b' : 'w'];
  let worst = null;
  line.main.forEach(p => { if (p.mark && (!worst || p.loss > worst.loss)) worst = p; });
  if (!worst) return ['w', 'b'];
  return [worst.t === 'w' ? 'b' : 'w'];
}

const fmtEval = e => {
  if (!e) return '';
  if (e.mate != null) return (e.mate > 0 ? '+' : '−') + 'M' + Math.abs(e.mate);
  const v = e.cp / 100;
  return (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1);
};
const evalWord = e => {
  if (!e) return '';
  if (e.mate != null) return e.mate > 0 ? 'White mates' : 'Black mates';
  const v = e.cp;
  if (Math.abs(v) < 35) return 'equal';
  if (Math.abs(v) < 90) return v > 0 ? 'slightly better for White' : 'slightly better for Black';
  if (Math.abs(v) < 200) return v > 0 ? 'better for White' : 'better for Black';
  return v > 0 ? 'winning for White' : 'winning for Black';
};
const label = p => `${p.n}${p.t === 'w' ? '.' : '…'} ${p.san}${p.mark || ''}`;

/* ------------------------------------------------------------------ viewer */
export function lineBlock(container, line, data, opts = {}) {
  const root = h('div', { class: 'oline' });
  container.append(root);
  let drill = null;
  const draw = () => {
    drill?.destroy(); drill = null;
    root.textContent = '';
    const nodes = [];      // flat list with parent links for navigation
    const start = { fen: new Chess().fen(), id: -1 };
    const addLine = (plies, parent) => plies.map((p, i, arr) => {
      const node = { ...p, parent: i === 0 ? parent : null, id: nodes.length };
      nodes.push(node);
      return node;
    });
    const main = addLine(line.main, start);
    main.forEach((n, i) => { n.parent = i ? main[i - 1] : start; n.next = main[i + 1] || null; });
    const vars = (line.vars || []).map(v => {
      const parent = v.after ? main[v.after - 1] : start;
      const vn = addLine(v.plies, parent);
      vn.forEach((n, i) => { n.parent = i ? vn[i - 1] : parent; n.next = vn[i + 1] || null; });
      return { after: v.after, nodes: vn };
    });

    const side = h('div', { class: 'board-side' });
    const orient = opts.orient || (data.openings[line.opening]?.side === 'b' ? 'black' : 'white');
    const board = new Board(side, { fen: start.fen, orientation: orient });
    const panel = h('div', { class: 'panel' });
    side.append(panel);
    const card = h('div', { class: 'move-card' });
    const movesEl = h('div', { class: 'moves small' });
    let cur = start;

    const renderMoves = () => {
      movesEl.textContent = '';
      const put = (n, into, first) => {
        if (n.t === 'w' || first) into.append(h('span', { class: 'num' }, n.n + (n.t === 'w' ? '.' : '…')));
        n.el = h('span', { class: 'mv' + (n.mark ? ' marked' : ''), onclick: () => go(n) }, n.san + (n.mark || ''));
        into.append(n.el, ' ');
      };
      main.forEach((n, i) => {
        put(n, movesEl, i === 0);
        vars.filter(v => v.after === i + 1 && v.nodes.length).forEach(v => {
          const span = h('span', { class: 'var' }, '(');
          v.nodes.forEach((vn, j) => put(vn, span, j === 0));
          span.append(') ');
          movesEl.append(span);
        });
      });
      // variations that start before the first move of the main line
      vars.filter(v => v.after === 0).forEach(v => {
        const span = h('span', { class: 'var' }, '(');
        v.nodes.forEach((vn, j) => put(vn, span, j === 0));
        span.append(') ');
        movesEl.prepend(span);
      });
    };

    function go(n) {
      cur = n;
      board.setPosition(n.fen, { lastMove: n.uci ? [n.uci.slice(0, 2), n.uci.slice(2, 4)] : null });
      nodes.forEach(x => x.el?.classList.toggle('on', x === n));
      n.el?.scrollIntoView({ block: 'nearest' });
      card.textContent = '';
      if (n === start) {
        card.append(h('div', { class: 'mc-head' }, h('b', null, line.name)),
          h('p', { class: 'muted small', style: { margin: '6px 0 0' } }, 'Step through with ▶ or the → key. For every move you get what it does on the board, the explanation from the opening literature where there is one, and Stockfish\'s verdict.'));
        board.setArrows([]);
        return;
      }
      const head = h('div', { class: 'mc-head' }, h('b', { style: { fontSize: '1.15rem' } }, label(n)));
      if (n.eval) head.append(h('span', { class: 'pill ' + (Math.abs(n.eval.cp ?? 999) < 35 ? '' : ((n.eval.cp ?? n.eval.mate) > 0 ? 'g' : 'b')), title: 'Stockfish evaluation after this move (+ = better for White)' }, `${fmtEval(n.eval)} · ${evalWord(n.eval)}`));
      card.append(head);
      if (n.mark) {
        card.append(h('div', { class: 'feedback ' + (n.mark === '?!' ? 'warn' : 'no'), style: { margin: '8px 0' } },
          `${n.mark === '??' ? 'A blunder' : n.mark === '?' ? 'A mistake' : 'A dubious move'} — Stockfish rates it about ${(n.loss / 100).toFixed(1)} pawns worse than ${n.best}.`));
      }
      const facts = h('ul', { class: 'facts' });
      n.facts.forEach(f => facts.append(h('li', null, f)));
      if (n.threat) facts.append(h('li', { class: 'threat' }, n.threat));
      card.append(h('div', { class: 'label', style: { marginTop: '8px' } }, 'What the move does'), facts);
      if (n.expl) {
        const q = h('blockquote', { class: 'src wb' }, h('div', { html: n.expl.html }));
        q.append(h('div', { class: 'by' }, n.expl.earlier ? 'From an earlier page in this line — ' : '— ', h('a', { href: n.expl.url, target: '_blank', rel: 'noopener' }, n.expl.title), ' · ', n.expl.license));
        card.append(q);
      }
      board.setArrows(n.threatUci ? [{ from: n.threatUci.slice(0, 2), to: n.threatUci.slice(2, 4), color: 'red' }] : []);
    }
    const next = () => { if (cur === start) go(main[0]); else if (cur.next) go(cur.next); };
    const prev = () => { if (cur !== start) go(cur.parent || start); };

    const sidesOk = drillSides(line);
    const progressRow = h('div', { class: 'row small', style: { margin: '6px 0' } });
    for (const s of ['w', 'b']) {
      if (!sidesOk.includes(s)) continue;
      const p = progress(line.id, s);
      progressRow.append(h('span', { class: 'pill ' + (learned(line.id, s) ? 'g' : p ? 'o' : '') },
        `${sideName(s)}: ${learned(line.id, s) ? 'learned' : p ? `${p.clean} clean of ${p.runs}` : 'not drilled'}`));
    }
    const drills = h('div', { class: 'controls' });
    for (const s of sidesOk) {
      drills.append(h('a', { class: 'btn sm', href: `#/train/${line.id}/${s}` }, `Practise as ${sideName(s)} ▶`));
    }

    board.root.parentElement.append(h('div', { class: 'controls', style: { marginTop: '10px' } },
        h('button', { class: 'btn sec sm', onclick: () => go(start) }, '⏮'),
        h('button', { class: 'btn sec sm', onclick: prev }, '◀ Back'),
        h('button', { class: 'btn sm', onclick: next }, 'Next ▶'),
        h('button', { class: 'btn sec sm', onclick: () => go(main.at(-1)) }, '⏭'),
        h('button', { class: 'btn sec sm', onclick: () => board.flip() }, '⇅')));
    panel.append(card, movesEl, progressRow, drills);
    root.append(side);
    side.tabIndex = 0;
    side.style.outline = 'none';
    side.addEventListener('keydown', e => {
      if (e.key === 'ArrowRight') { next(); e.preventDefault(); }
      if (e.key === 'ArrowLeft') { prev(); e.preventDefault(); }
    });
    renderMoves();
    go(start);
  };
  function startDrill(s) {
    root.textContent = '';
    drill = new LineDrill(root, line, s, { onExit: draw, onDone: () => {} });
  }
  draw();
  return { destroy: () => drill?.destroy() };
}

/* ------------------------------------------------------------------- drill */
export class LineDrill {
  constructor(container, line, side, { onExit, onDone, nextLabel } = {}) {
    this.line = line; this.side = side; this.onExit = onExit; this.onDone = onDone; this.nextLabel = nextLabel;
    this.dead = false;
    this.root = h('div', { class: 'board-side' });
    container.append(this.root);
    this.board = new Board(this.root, { orientation: side === 'w' ? 'white' : 'black' });
    this.panel = h('div', { class: 'panel' });
    this.root.append(this.panel);
    this.title = h('div', { style: { fontWeight: 800, fontSize: '1.05rem' } }, `${line.name}`);
    this.fb = h('div', { class: 'feedback info' });
    this.info = h('div', { class: 'small' });
    this.bar = h('div', { class: 'bar', style: { margin: '8px 0' } }, this.barIn = h('i', { style: { width: '0%' } }));
    this.btns = h('div', { class: 'controls' });
    this.panel.append(h('div', { class: 'label' }, `Drill · you play ${sideName(side)}`), this.title, this.bar, this.fb, this.info, this.btns);
    this.start();
  }
  destroy() { this.dead = true; }
  say(t, c = 'info') { this.fb.className = 'feedback ' + c; this.fb.innerHTML = t; }

  start() {
    this.chess = new Chess();
    this.i = 0; this.mistakes = 0; this.tries = 0;
    this.board.setArrows([]); this.board.clearMarks();
    this.board.setPosition(this.chess.fen(), { animate: false, lastMove: null });
    this.board.enableMoves(this.chess, { color: this.side, onMove: m => this.onMove(m) });
    this.info.textContent = '';
    this.btns.textContent = '';
    this.btns.append(h('button', { class: 'btn sec sm', onclick: () => this.hint() }, '💡 Hint'),
      h('button', { class: 'btn sec sm', onclick: () => this.start() }, '⟲ Restart'),
      h('button', { class: 'btn sec sm', onclick: () => this.onExit?.() }, '✕ Back to the line'));
    this.say(`Play the line's moves for ${sideName(this.side)}. The other side is played for you.`);
    this.advance();
  }
  progressBar() { this.barIn.style.width = (100 * this.i / this.line.main.length) + '%'; }

  async advance() {
    this.progressBar();
    while (this.i < this.line.main.length && this.line.main[this.i].t !== this.side) {
      this.board.setMoveColor('none');
      await sleep(this.i === 0 ? 300 : 450);
      if (this.dead) return;
      const p = this.line.main[this.i];
      const mv = this.chess.move(uciToMove(p.uci));
      this.board.setPosition(this.chess.fen(), { lastMove: [mv.from, mv.to] });
      this.i++;
      this.progressBar();
    }
    if (this.i >= this.line.main.length) return this.finish();
    this.tries = 0;
    this.board.setMoveColor(this.side);
  }

  onMove(mv) {
    const want = this.line.main[this.i];
    const uci = mv.from + mv.to + (mv.promotion || '');
    if (uci !== want.uci) {
      this.mistakes++; this.tries++;
      this.chess.undo();
      this.board.mark(mv.to, 'bad');
      setTimeout(() => { if (!this.dead) { this.board.clearMarks(); this.board.setPosition(this.chess.fen()); } }, 350);
      if (this.tries >= 2) {
        this.board.setArrows([{ from: want.uci.slice(0, 2), to: want.uci.slice(2, 4), color: 'blue' }]);
        this.say(`The line plays <b>${label(want)}</b>. ${want.facts[0] || ''}`, 'warn');
      } else this.say(`<b>${mv.san}</b> is not the move in this line. Think about what the position needs and try again.`, 'no');
      return;
    }
    this.board.setArrows([]);
    this.board.mark(mv.to, 'good');
    setTimeout(() => this.board.clearMarks(), 300);
    this.say(`✓ <b>${label(want)}</b> — ${want.facts.slice(0, 2).join(' ')}`, 'ok');
    this.i++;
    this.advance();
  }
  hint() {
    const want = this.line.main[this.i];
    if (!want || want.t !== this.side) return;
    this.mistakes++;
    this.board.setArrows([{ from: want.uci.slice(0, 2), to: want.uci.slice(2, 4), color: 'blue' }]);
  }
  finish() {
    this.board.disableMoves();
    record(this.line.id, this.side, this.mistakes);
    const p = progress(this.line.id, this.side);
    this.say(this.mistakes === 0 ? `Line complete with no mistakes. Next review in ${p.interval} day${p.interval === 1 ? '' : 's'}.`
      : `Line complete — ${this.mistakes} mistake${this.mistakes === 1 ? '' : 's'}. It will come up again tomorrow; run it now until it is clean.`, this.mistakes ? 'warn' : 'ok');
    this.btns.textContent = '';
    this.btns.append(h('button', { class: 'btn sm', onclick: () => this.start() }, '⟲ Again'));
    if (this.onDone && this.nextLabel) this.btns.append(h('button', { class: 'btn sm', onclick: () => this.onDone(this.mistakes) }, this.nextLabel));
    else this.btns.append(h('button', { class: 'btn sec sm', onclick: () => this.onExit?.() }, '✕ Back to the line'));
    if (!this.nextLabel) this.onDone?.(this.mistakes);
  }
}

export function toastDue(data) {
  const due = Object.values(data.lines).flatMap(l => drillSides(l).filter(s => progress(l.id, s) && isDue(l.id, s)));
  if (due.length) toast(`${due.length} opening line${due.length === 1 ? '' : 's'} due for review`);
}
