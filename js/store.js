// Progress and settings live in the browser's localStorage, on this computer only.
const KEY = 'project1300.v1';

function read() {
  try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; }
}
let state = read();
const listeners = new Set();

function write() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* storage full or blocked: keep going in memory */ }
  listeners.forEach(fn => fn(state));
}

export const store = {
  get(path, dflt) {
    let cur = state;
    for (const k of path.split('.')) { if (cur == null) return dflt; cur = cur[k]; }
    return cur === undefined ? dflt : cur;
  },
  set(path, value) {
    const keys = path.split('.');
    let cur = state;
    for (const k of keys.slice(0, -1)) { if (typeof cur[k] !== 'object' || cur[k] === null) cur[k] = {}; cur = cur[k]; }
    cur[keys.at(-1)] = value;
    write();
  },
  update(path, fn, dflt) { this.set(path, fn(this.get(path, dflt))); },
  push(path, item, max = 500) { this.update(path, a => [...(a || []), item].slice(-max), []); },
  onChange(fn) { listeners.add(fn); return () => listeners.delete(fn); },
  exportJSON() { return JSON.stringify(state, null, 2); },
  importJSON(text) { state = JSON.parse(text); write(); },
  reset() { state = {}; write(); },
};

// One line per day the site was used, for the streak on the home page.
export function touchToday(kind) {
  const day = new Date().toISOString().slice(0, 10);
  store.update(`days.${day}.${kind}`, n => (n || 0) + 1, 0);
}
export function streak() {
  const days = store.get('days', {});
  let n = 0;
  const d = new Date();
  if (!days[d.toISOString().slice(0, 10)]) d.setDate(d.getDate() - 1);
  while (days[d.toISOString().slice(0, 10)]) { n++; d.setDate(d.getDate() - 1); }
  return n;
}
