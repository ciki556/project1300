// Stockfish (WebAssembly, runs in a Web Worker in your browser) + the optional Lichess endgame tablebase.
import { Chess } from '../vendor/chess.js';
import { rand, uciToMove } from './util.js';

const ENGINE_URL = 'vendor/stockfish/stockfish-19-lite-single.js';

class Engine {
  constructor() {
    this.queue = Promise.resolve();
    this.opts = {};
    this.listener = null;
    this.ready = new Promise((resolve, reject) => {
      try {
        this.worker = new Worker(ENGINE_URL);
      } catch (err) { reject(err); return; }
      this.worker.onerror = e => reject(new Error('Stockfish failed to load: ' + (e.message || 'worker error')));
      this.worker.onmessage = e => {
        const line = typeof e.data === 'string' ? e.data : '';
        if (line === 'uciok') this.worker.postMessage('isready');
        else if (line === 'readyok') resolve(this);
        this.listener?.(line);
      };
      this.worker.postMessage('uci');
    });
  }
  send(cmd) { this.worker.postMessage(cmd); }
  setOption(name, value) {
    if (this.opts[name] === value) return;
    this.opts[name] = value;
    this.send(`setoption name ${name} value ${value}`);
  }

  /**
   * Search a position. Scores are from the point of view of the side to move.
   * Returns { best, lines: [{ pv:[uci…], cp, mate, depth }] } (lines sorted best first).
   */
  search(fen, { depth, movetime, multipv = 1, skill = 20, elo = null, searchmoves = null } = {}) {
    const run = async () => {
      await this.ready;
      this.setOption('MultiPV', multipv);
      this.setOption('UCI_LimitStrength', elo ? 'true' : 'false');
      if (elo) this.setOption('UCI_Elo', elo);
      this.setOption('Skill Level', skill);
      return new Promise(resolve => {
        const lines = [];
        this.listener = line => {
          if (line.startsWith('info') && line.includes(' pv ')) {
            const m = line.match(/depth (\d+).*?multipv (\d+).*?score (cp|mate) (-?\d+).*? pv (.+)$/);
            if (m) {
              lines[Number(m[2]) - 1] = {
                depth: Number(m[1]),
                cp: m[3] === 'cp' ? Number(m[4]) : null,
                mate: m[3] === 'mate' ? Number(m[4]) : null,
                pv: m[5].trim().split(/\s+/),
              };
            }
          } else if (line.startsWith('bestmove')) {
            this.listener = null;
            const best = line.split(' ')[1];
            resolve({ best: best === '(none)' ? null : best, lines: lines.filter(Boolean) });
          }
        };
        this.send('position fen ' + fen);
        let go = 'go';
        if (depth) go += ' depth ' + depth;
        if (movetime) go += ' movetime ' + movetime;
        if (!depth && !movetime) go += ' depth 12';
        if (searchmoves) go += ' searchmoves ' + searchmoves.join(' ');
        this.send(go);
      });
    };
    const p = this.queue.then(run, run);
    this.queue = p.catch(() => {});
    return p;
  }
  stop() { this.send('stop'); }
}

let engine;
export function getEngine() { if (!engine) engine = new Engine(); return engine; }

/** One number for a line: centipawns, with mates mapped far outside the normal range. */
export function lineScore(l) {
  if (!l) return 0;
  if (l.mate != null) return l.mate > 0 ? 100000 - l.mate * 100 : -100000 - l.mate * 100;
  return l.cp;
}
export function fmtScore(l, turn) {
  if (!l) return '';
  const sign = turn === 'w' ? 1 : -1;
  if (l.mate != null) { const m = l.mate * sign; return (m > 0 ? '+' : '−') + 'M' + Math.abs(l.mate); }
  const v = (l.cp * sign) / 100;
  return (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1);
}

/* ------------------------------------------------------------------ bots */
// Sparring partners. The lower levels deliberately choose weaker moves some of the time; the
// labels are descriptions, not measured ratings.
export const BOT_LEVELS = [
  { id: 1, name: 'Level 1 — makes frequent mistakes', depth: 4, multipv: 6, temp: 260, wild: 0.22 },
  { id: 2, name: 'Level 2 — hangs things now and then', depth: 6, multipv: 5, temp: 140, wild: 0.10 },
  { id: 3, name: 'Level 3 — punishes loose pieces', depth: 8, multipv: 4, temp: 80, wild: 0.04 },
  { id: 4, name: 'Level 4 — solid club player', depth: 10, multipv: 3, temp: 40, wild: 0.01 },
  { id: 5, name: 'Level 5 — strong', elo: 1800, movetime: 400 },
  { id: 6, name: 'Level 6 — full-strength Stockfish', depth: 16, movetime: 900 },
];

export async function botMove(fen, levelId) {
  const lvl = BOT_LEVELS.find(l => l.id === levelId) || BOT_LEVELS[2];
  const eng = getEngine();
  if (lvl.elo) return (await eng.search(fen, { movetime: lvl.movetime, elo: lvl.elo })).best;
  if (!lvl.temp) return (await eng.search(fen, { depth: lvl.depth, movetime: lvl.movetime })).best;
  const chess = new Chess(fen);
  const legal = chess.moves({ verbose: true });
  if (!legal.length) return null;
  if (Math.random() < lvl.wild) {
    // a "didn't look" move: any legal move that is not an immediate queen blunder by capture count
    const m = legal[rand(legal.length)];
    return m.from + m.to + (m.promotion || '');
  }
  const res = await eng.search(fen, { depth: lvl.depth, multipv: lvl.multipv });
  if (!res.lines.length) return res.best;
  const top = lineScore(res.lines[0]);
  // never throw away a forced mate or walk into one when a normal move exists
  const cands = res.lines.filter(l => top - lineScore(l) < 900);
  const weights = cands.map(l => Math.exp(-(top - lineScore(l)) / lvl.temp));
  let r = Math.random() * weights.reduce((a, b) => a + b, 0);
  for (let i = 0; i < cands.length; i++) { r -= weights[i]; if (r <= 0) return cands[i].pv[0]; }
  return cands[0].pv[0];
}

/* ------------------------------------------------------------ tablebase */
// Lichess's public tablebase answers exactly for positions with at most 7 pieces.
// It needs an internet connection; everything falls back to Stockfish when it is unavailable.
const tbCache = new Map();
let tbDown = 0;
export function pieceCount(fen) { return fen.split(' ')[0].replace(/[^a-zA-Z]/g, '').length; }

export async function tablebase(fen) {
  if (pieceCount(fen) > 7 || Date.now() < tbDown) return null;
  if (tbCache.has(fen)) return tbCache.get(fen);
  try {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), 3500);
    const r = await fetch('https://tablebase.lichess.ovh/standard?fen=' + encodeURIComponent(fen), { signal: ctl.signal });
    clearTimeout(timer);
    if (!r.ok) throw new Error('tablebase ' + r.status);
    const j = await r.json();
    tbCache.set(fen, j);
    return j;
  } catch {
    tbDown = Date.now() + 60000;   // don't hammer it; try again in a minute
    return null;
  }
}

const simple = c => (c === 'win' || c === 'cursed-win' || c === 'maybe-win' || c === 'syzygy-win') ? 'win'
  : (c === 'loss' || c === 'blessed-loss' || c === 'maybe-loss' || c === 'syzygy-loss') ? 'loss'
  : c === 'draw' ? 'draw' : null;

/**
 * Exact (tablebase) or estimated (engine) verdict for the side to move: 'win' | 'draw' | 'loss'.
 * Also returns the best move and, when the tablebase answered, a verdict for every legal move.
 */
export async function judge(fen, { depth = 16 } = {}) {
  const chess = new Chess(fen);
  if (chess.isCheckmate()) return { verdict: 'loss', exact: true, best: null, moves: {} };
  if (chess.isDraw() || chess.isStalemate()) return { verdict: 'draw', exact: true, best: null, moves: {} };
  const tb = await tablebase(fen);
  if (tb && simple(tb.category)) {
    const moves = {};
    for (const m of tb.moves) {
      const c = simple(m.category);
      // m.category is from the opponent's point of view after the move
      moves[m.uci] = { verdict: c === 'loss' ? 'win' : c === 'win' ? 'loss' : 'draw', dtm: m.dtm, dtz: m.dtz, san: m.san };
    }
    return { verdict: simple(tb.category), exact: true, best: tb.moves[0]?.uci || null, moves, dtm: tb.dtm };
  }
  const res = await getEngine().search(fen, { depth });
  const l = res.lines[0];
  const s = lineScore(l);
  return { verdict: s >= 250 ? 'win' : s <= -250 ? 'loss' : 'draw', exact: false, best: res.best, moves: {}, line: l };
}

/** The strongest reply we can find: tablebase-perfect when available, otherwise Stockfish. */
export async function bestReply(fen, { depth = 16, movetime = 700 } = {}) {
  const tb = await tablebase(fen);
  if (tb && tb.moves?.length) return tb.moves[0].uci;
  return (await getEngine().search(fen, { depth, movetime })).best;
}

export { uciToMove };
