// Chessboard widget: renders any position, animates changes, and (optionally) lets the user
// move pieces by click-click or drag, with legality supplied by a chess.js instance.
import { h, FILES, pieceImg } from './util.js';

const SVGNS = 'http://www.w3.org/2000/svg';
const ARROW_COLORS = { green: 'rgba(129,182,76,.9)', red: 'rgba(250,65,45,.85)', blue: 'rgba(82,176,220,.9)', orange: 'rgba(255,170,0,.9)', yellow: 'rgba(247,198,49,.9)' };

export function parsePlacement(fen) {
  const map = new Map();
  const rows = fen.split(' ')[0].split('/');
  rows.forEach((row, i) => {
    let file = 0;
    for (const ch of row) {
      if (/\d/.test(ch)) file += Number(ch);
      else {
        map.set(FILES[file] + (8 - i), { color: ch === ch.toUpperCase() ? 'w' : 'b', type: ch.toLowerCase() });
        file++;
      }
    }
  });
  return map;
}

export class Board {
  constructor(parent, opts = {}) {
    this.orientation = opts.orientation || 'white';
    this.coords = opts.coords !== false;
    this.pieces = new Map();   // square -> {color,type,el}
    this.marks = new Map();    // square -> css class
    this.arrows = [];
    this.lastMove = null;
    this.chess = null;         // set by enableMoves
    this.moveOpts = null;
    this.selected = null;
    this.onSquareClick = opts.onSquareClick || null;

    this.root = h('div', { class: 'board' });
    this.squaresEl = h('div', { class: 'squares' });
    this.piecesEl = h('div', { class: 'pieces' });
    this.svg = document.createElementNS(SVGNS, 'svg');
    this.svg.setAttribute('class', 'arrows');
    this.svg.setAttribute('viewBox', '0 0 8 8');
    this.root.append(this.squaresEl, this.piecesEl, this.svg);
    (opts.wrap === false ? parent : parent.appendChild(h('div', { class: 'board-wrap' }))).append(this.root);

    this.buildSquares();
    this.root.addEventListener('pointerdown', e => this.pointerDown(e));
    this.root.addEventListener('contextmenu', e => e.preventDefault());
    if (opts.fen) this.setPosition(opts.fen, { animate: false });
  }

  // ---------- geometry ----------
  xy(sq) {
    const f = FILES.indexOf(sq[0]), r = Number(sq[1]) - 1;
    return this.orientation === 'white' ? [f, 7 - r] : [7 - f, r];
  }
  squareAt(clientX, clientY) {
    const rect = this.root.getBoundingClientRect();
    const x = Math.floor(((clientX - rect.left) / rect.width) * 8);
    const y = Math.floor(((clientY - rect.top) / rect.height) * 8);
    if (x < 0 || x > 7 || y < 0 || y > 7) return null;
    return this.orientation === 'white' ? FILES[x] + (8 - y) : FILES[7 - x] + (y + 1);
  }

  buildSquares() {
    this.squaresEl.textContent = '';
    this.sqEls = new Map();
    for (let y = 0; y < 8; y++) {
      for (let x = 0; x < 8; x++) {
        const sq = this.orientation === 'white' ? FILES[x] + (8 - y) : FILES[7 - x] + (y + 1);
        const light = (FILES.indexOf(sq[0]) + Number(sq[1])) % 2 === 0;   // a1 (0 + 1) is dark, h1 (7 + 1) is light
        const el = h('div', { class: 'sq ' + (light ? 'l' : 'd') });
        if (this.coords && x === 0) el.append(h('span', { class: 'cr' }, sq[1]));
        if (this.coords && y === 7) el.append(h('span', { class: 'cf' }, sq[0]));
        this.squaresEl.append(el);
        this.sqEls.set(sq, el);
      }
    }
    this.paintMarks();
  }

  setCoords(on) { this.coords = on; this.buildSquares(); }
  setOrientation(o) {
    if (o === this.orientation) return;
    this.orientation = o;
    this.buildSquares();
    for (const [sq, p] of this.pieces) this.place(p.el, sq);
    this.drawArrows();
  }
  flip() { this.setOrientation(this.orientation === 'white' ? 'black' : 'white'); }

  // ---------- position ----------
  place(el, sq) {
    const [x, y] = this.xy(sq);
    el.style.transform = `translate(${x * 100}%, ${y * 100}%)`;
  }
  makePiece(p, sq) {
    const el = h('div', { class: 'piece' });
    el.style.backgroundImage = `url(${pieceImg(p.color, p.type)})`;
    this.place(el, sq);
    this.piecesEl.append(el);
    return el;
  }

  /** Show a position (FEN or just the placement field). Pieces slide to their new squares. */
  setPosition(fen, { animate = true, lastMove } = {}) {
    const next = parsePlacement(fen);
    const removed = [];
    for (const [sq, p] of this.pieces) {
      const n = next.get(sq);
      if (n && n.color === p.color && n.type === p.type) next.delete(sq);
      else { removed.push([sq, p]); this.pieces.delete(sq); }
    }
    for (const [sq, n] of next) {
      // reuse the nearest piece of the same kind so it slides instead of popping
      let best = -1, bestD = 99;
      removed.forEach(([rsq, rp], i) => {
        if (rp && rp.color === n.color && rp.type === n.type) {
          const d = Math.abs(rsq.charCodeAt(0) - sq.charCodeAt(0)) + Math.abs(rsq[1] - sq[1]);
          if (d < bestD) { bestD = d; best = i; }
        }
      });
      if (best >= 0 && animate) {
        const [, rp] = removed[best];
        removed[best] = [null, null];
        this.place(rp.el, sq);
        this.pieces.set(sq, rp);
      } else {
        const el = this.makePiece(n, sq);
        if (animate) { el.classList.add('fade'); requestAnimationFrame(() => el.classList.remove('fade')); }
        this.pieces.set(sq, { ...n, el });
      }
    }
    for (const [, rp] of removed) {
      if (!rp) continue;
      if (animate) { rp.el.classList.add('fade'); setTimeout(() => rp.el.remove(), 170); }
      else rp.el.remove();
    }
    if (lastMove !== undefined) this.lastMove = lastMove;
    this.select(null);
    this.paintMarks();
  }

  // ---------- marks & arrows ----------
  setMarks(obj) { this.marks = new Map(Object.entries(obj || {})); this.paintMarks(); }
  mark(sq, cls) { if (cls) this.marks.set(sq, cls); else this.marks.delete(sq); this.paintMarks(); }
  clearMarks() { this.marks.clear(); this.paintMarks(); }
  setLastMove(lm) { this.lastMove = lm; this.paintMarks(); }
  paintMarks() {
    if (!this.sqEls) return;
    for (const [sq, el] of this.sqEls) {
      el.classList.remove('last', 'sel', 'good', 'bad', 'hint', 'check', 'mark');
      el.querySelectorAll('.dot,.ring').forEach(d => d.remove());
      if (this.lastMove && this.lastMove.includes(sq)) el.classList.add('last');
      const m = this.marks.get(sq);
      if (m) el.classList.add(m);
      if (sq === this.selected) el.classList.add('sel');
    }
    if (this.selected && this.dests) {
      for (const d of this.dests) {
        const el = this.sqEls.get(d);
        el.append(h('div', { class: this.pieces.has(d) ? 'ring' : 'dot' }));
      }
    }
    if (this.chess && !this.moveOpts?.blind && this.chess.inCheck()) {
      const turn = this.chess.turn();
      for (const [sq, p] of this.pieces) if (p.type === 'k' && p.color === turn) this.sqEls.get(sq).classList.add('check');
    }
  }
  setArrows(list) { this.arrows = list || []; this.drawArrows(); }
  drawArrows() {
    this.svg.textContent = '';
    for (const a of this.arrows) {
      const [x1, y1] = this.xy(a.from), [x2, y2] = this.xy(a.to);
      const color = ARROW_COLORS[a.color || 'green'] || a.color;
      const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy) || 1;
      const ux = dx / len, uy = dy / len;
      const sx = x1 + .5 + ux * .3, sy = y1 + .5 + uy * .3;
      const ex = x2 + .5 - ux * .32, ey = y2 + .5 - uy * .32;
      const line = document.createElementNS(SVGNS, 'line');
      line.setAttribute('x1', sx); line.setAttribute('y1', sy); line.setAttribute('x2', ex); line.setAttribute('y2', ey);
      line.setAttribute('stroke', color); line.setAttribute('stroke-width', '.17'); line.setAttribute('stroke-linecap', 'round');
      const head = document.createElementNS(SVGNS, 'polygon');
      const hx = x2 + .5 - ux * .08, hy = y2 + .5 - uy * .08, px = -uy, py = ux;
      head.setAttribute('points', `${hx},${hy} ${ex + px * .2},${ey + py * .2} ${ex - px * .2},${ey - py * .2}`);
      head.setAttribute('fill', color);
      this.svg.append(line, head);
    }
  }

  // ---------- user moves ----------
  /**
   * Let the user play moves for `color` ('w', 'b' or 'both') on the given chess.js game.
   * onMove(move, board) fires after a legal move was made on `chess`.
   * blind: the picture is NOT updated after moves (visualisation training).
   */
  enableMoves(chess, { color = 'both', onMove, blind = false } = {}) {
    this.chess = chess;
    this.moveOpts = { color, onMove, blind };
    this.root.classList.add('can-move');
    this.paintMarks();
  }
  disableMoves() { this.moveOpts = null; this.root.classList.remove('can-move'); this.select(null); }
  setMoveColor(color) { if (this.moveOpts) this.moveOpts.color = color; }

  canPick(sq) {
    if (!this.moveOpts || !this.chess) return false;
    const p = this.chess.get(sq);
    if (!p || p.color !== this.chess.turn()) return false;
    return this.moveOpts.color === 'both' || this.moveOpts.color === p.color;
  }
  select(sq) {
    this.selected = sq;
    this.dests = sq && this.chess && !this.moveOpts?.blind ? this.chess.moves({ square: sq, verbose: true }).map(m => m.to) : (sq ? [] : null);
    this.paintMarks();
  }

  pointerDown(e) {
    if (e.button === 2) return;
    const sq = this.squareAt(e.clientX, e.clientY);
    if (!sq) return;
    if (this.onSquareClick) { this.onSquareClick(sq, this); if (!this.moveOpts) return; }
    if (!this.moveOpts) return;
    this.root.querySelector('.promo')?.remove();
    if (this.selected && this.selected !== sq && this.tryMove(this.selected, sq)) return;
    if (!this.canPick(sq)) { this.select(null); return; }
    const wasSelected = this.selected === sq;
    this.select(sq);
    const piece = this.moveOpts.blind ? null : this.pieces.get(sq);
    if (!piece) return;
    // drag
    const rect = this.root.getBoundingClientRect();
    const size = rect.width / 8;
    let moved = false;
    const move = ev => {
      if (!moved && Math.hypot(ev.clientX - e.clientX, ev.clientY - e.clientY) < 5) return;
      moved = true;
      piece.el.classList.add('drag');
      piece.el.style.transform = `translate(${ev.clientX - rect.left - size / 2}px, ${ev.clientY - rect.top - size / 2}px)`;
    };
    const up = ev => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
      window.removeEventListener('pointercancel', up);
      piece.el.classList.remove('drag');
      if (!moved) { if (wasSelected) this.select(null); return; }
      const to = this.squareAt(ev.clientX, ev.clientY);
      if (to && to !== sq && this.tryMove(sq, to)) return;
      this.place(piece.el, sq);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
  }

  tryMove(from, to) {
    const legal = this.chess.moves({ square: from, verbose: true }).filter(m => m.to === to);
    if (!legal.length) return false;
    if (legal.some(m => m.promotion)) { this.askPromotion(from, to); return true; }
    this.commit(from, to);
    return true;
  }
  askPromotion(from, to) {
    const color = this.chess.turn();
    const [x, y] = this.xy(to);
    const box = h('div', { class: 'promo' });
    box.style.left = x * 12.5 + '%';
    if (y === 0) box.style.top = '0'; else box.style.bottom = '0';
    for (const t of (y === 0 ? ['q', 'n', 'r', 'b'] : ['b', 'r', 'n', 'q'])) {
      const opt = h('div');
      opt.style.backgroundImage = `url(${pieceImg(color, t)})`;
      opt.addEventListener('pointerdown', ev => { ev.stopPropagation(); box.remove(); this.commit(from, to, t); });
      box.append(opt);
    }
    this.root.append(box);
    this.select(null);
  }
  commit(from, to, promotion) {
    const { onMove, blind } = this.moveOpts;
    const move = this.chess.move({ from, to, promotion });
    if (!blind) this.setPosition(this.chess.fen(), { lastMove: [from, to] });
    else this.select(null);
    onMove?.(move, this);
  }

  /** Re-sync the picture with the attached game (after an engine reply, undo, …). */
  sync(lastMove) {
    if (this.chess) this.setPosition(this.chess.fen(), { lastMove: lastMove === undefined ? this.lastMove : lastMove });
  }
}
