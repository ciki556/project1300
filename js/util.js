// Small DOM and misc helpers shared by every view.

export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'html') el.innerHTML = v;
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
      else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2).toLowerCase(), v);
      else if (k === 'dataset') Object.assign(el.dataset, v);
      else el.setAttribute(k, v === true ? '' : v);
    }
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

export const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const sleep = ms => new Promise(r => setTimeout(r, ms));
export const rand = n => Math.floor(Math.random() * n);
export const pick = arr => arr[rand(arr.length)];
export function shuffle(arr) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) { const j = rand(i + 1); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

const cache = new Map();
export async function loadJSON(path) {
  if (!cache.has(path)) {
    cache.set(path, fetch(path).then(r => {
      if (!r.ok) throw new Error(`Could not load ${path} (${r.status})`);
      return r.json();
    }));
  }
  return cache.get(path);
}

let toastTimer;
export function toast(msg, ms = 2200) {
  document.querySelector('.toast')?.remove();
  const t = h('div', { class: 'toast' }, msg);
  document.body.append(t);
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.remove(), ms);
}

export function modal(content, { onClose } = {}) {
  const bg = h('div', { class: 'modal-bg' });
  const box = h('div', { class: 'modal' }, content);
  const close = () => { bg.remove(); onClose?.(); };
  bg.addEventListener('click', e => { if (e.target === bg) close(); });
  bg.append(box);
  document.body.append(bg);
  return { close, box };
}

export const FILES = 'abcdefgh';
export const sqColor = sq => ((FILES.indexOf(sq[0]) + Number(sq[1])) % 2 === 1 ? 'dark' : 'light');   // a1 is dark
export const allSquares = () => { const out = []; for (const f of FILES) for (let r = 1; r <= 8; r++) out.push(f + r); return out; };
export const pieceName = { p: 'pawn', n: 'knight', b: 'bishop', r: 'rook', q: 'queen', k: 'king' };
// piece set: 'staunty' (default) or 'classic'; read from saved settings
let pieceSet = (() => { try { return (JSON.parse(localStorage.getItem('project1300.v1')) || {}).pieceSet || 'staunty'; } catch { return 'staunty'; } })();
export const setPieceSet = s => { pieceSet = s; };
export const pieceImg = (color, type) => `img/pieces/${pieceSet === 'classic' ? '' : pieceSet + '/'}${color}${type.toUpperCase()}.svg`;

// "e2e4" / "e7e8q" -> {from,to,promotion}
export const uciToMove = u => ({ from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4] || undefined });
export const moveToUci = m => m.from + m.to + (m.promotion || '');

export function fmtClock(ms) {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}
