// App shell: sidebar navigation + hash router. Each page lives in js/views/*.js.
import { h } from './util.js';
import { store, streak } from './store.js';

const NAV = [
  { sec: 'Learn' },
  { path: '', label: 'Home', icon: 'wP' },
  { path: 'book', label: 'The Book', icon: 'wB' },
  { path: 'openings', label: 'Openings', icon: 'wQ' },
  { sec: 'Practise' },
  { path: 'endgames', label: 'Endgame Trainer', icon: 'wK' },
  { path: 'puzzles', label: 'Puzzles', icon: 'wN' },
  { path: 'safety', label: 'Blunder Check', icon: 'bP' },
  { path: 'vision', label: 'Board Vision', icon: 'bB' },
  { path: 'spar', label: 'Sparring', icon: 'bN' },
  { sec: 'Review' },
  { path: 'games', label: 'My Games', icon: 'wR' },
  { path: 'sources', label: 'Sources', icon: 'bR' },
];

const routes = {
  '': () => import('./views/home.js'),
  book: () => import('./views/book.js'),
  openings: () => import('./views/openings.js'),
  train: () => import('./views/train.js'),
  endgames: () => import('./views/endgames.js'),
  puzzles: () => import('./views/puzzles.js'),
  safety: () => import('./views/safety.js'),
  vision: () => import('./views/vision.js'),
  spar: () => import('./views/spar.js'),
  games: () => import('./views/games.js'),
  sources: () => import('./views/sources.js'),
};

const main = document.getElementById('main');
const nav = document.getElementById('nav');
const sidebar = document.getElementById('sidebar');
let cleanup = null;
let token = 0;

function drawNav(active) {
  nav.textContent = '';
  for (const it of NAV) {
    if (it.sec) { nav.append(h('div', { class: 'sec' }, it.sec)); continue; }
    nav.append(h('a', { href: '#/' + it.path, class: it.path === active ? 'on' : '' },
      h('img', { src: `img/pieces/${it.icon}.svg`, alt: '' }), it.label));
  }
  const s = streak();
  document.getElementById('sideFoot').innerHTML =
    `<b>${s}</b> day streak · <b>${Object.keys(store.get('book.read', {})).length}</b> chapters read<br>Progress is saved in this browser.`;
}

async function route() {
  const my = ++token;
  const parts = decodeURIComponent(location.hash.replace(/^#\/?/, '')).split('/');
  const name = routes[parts[0]] ? parts[0] : '';
  drawNav(name === 'train' ? 'openings' : name);
  sidebar.classList.remove('open');
  try { cleanup?.(); } catch { /* ignore */ }
  cleanup = null;
  main.innerHTML = '<div class="loading">Loading…</div>';
  window.scrollTo(0, 0);
  try {
    const mod = await routes[name]();
    if (my !== token) return;
    main.textContent = '';
    const c = await mod.render(main, parts.slice(1));
    if (my !== token) { try { c?.(); } catch { /* ignore */ } return; }
    cleanup = c || null;
  } catch (err) {
    console.error(err);
    main.innerHTML = '';
    main.append(h('div', { class: 'wrap' }, h('div', { class: 'card' },
      h('h2', { style: { marginTop: 0 } }, 'Something went wrong'),
      h('p', { class: 'muted' }, String(err.message || err)),
      h('p', { class: 'small muted' }, 'If you opened index.html directly from the file system, start the local server instead (start.bat or start.sh) and open http://localhost:1300 — browsers block modules and the chess engine on file:// pages.'))));
  }
}

window.addEventListener('hashchange', route);
store.onChange(() => drawNav((location.hash.replace(/^#\/?/, '').split('/')[0]) || ''));
document.getElementById('menuBtn').addEventListener('click', () => sidebar.classList.toggle('open'));
document.body.classList.toggle('board-green', store.get('boardTheme', 'brown') === 'green');
store.onChange(() => document.body.classList.toggle('board-green', store.get('boardTheme', 'brown') === 'green'));
route();
