// My Games: recent games from chess.com's public API + a mistake log that turns reviews into training tasks.
import { h, toast, modal } from '../util.js';
import { store, touchToday } from '../store.js';

// Mistake categories and where each one is trained on this site.
export const LEAKS = [
  { id: 'hung', name: 'Left a piece hanging / missed a one-move threat', fix: [['#/book/safety-check', 'The safety check'], ['#/safety', 'Blunder Check drills']] },
  { id: 'tactic', name: 'Missed a tactic I could have played', fix: [['#/book/tactical-motifs', 'Tactical motifs'], ['#/puzzles', 'Puzzles']] },
  { id: 'count', name: 'Miscounted a capture sequence', fix: [['#/book/counting', 'Counting attackers and defenders'], ['#/safety/count', 'Checks & captures drill']] },
  { id: 'calc', name: 'Calculated a line wrongly / missed the reply', fix: [['#/book/calculation', 'Calculating a line'], ['#/puzzles/long/blind', 'Blind puzzles']] },
  { id: 'trade', name: 'Bad trade (or avoided a good one)', fix: [['#/book/when-to-trade', 'When to trade']] },
  { id: 'opening', name: 'Opening: broke a principle or walked into a trap', fix: [['#/book/opening-principles', 'Opening principles'], ['#/spar', 'Sparring']] },
  { id: 'attack', name: 'My attack ran out of steam', fix: [['#/book/attack', 'How to think when you attack']] },
  { id: 'defence', name: 'Collapsed under the opponent\'s attack', fix: [['#/book/defence', 'Facing an aggressive opponent']] },
  { id: 'plan', name: 'Had no plan / drifted in a quiet position', fix: [['#/book/passive-opponent', 'Making progress against a passive opponent'], ['#/book/piece-activity', 'Reading what a piece is worth']] },
  { id: 'convert', name: 'Failed to win a won game (incl. stalemate)', fix: [['#/book/technique', 'Converting an advantage'], ['#/endgames', 'Endgame Trainer']] },
  { id: 'endgame', name: 'Did not know the endgame', fix: [['#/book', 'Endgame chapters'], ['#/endgames', 'Endgame Trainer']] },
  { id: 'time', name: 'Time trouble or moved too fast', fix: [['#/book/time-management', 'Time in a 10-minute game']] },
];

function logForm(prefill, onSave) {
  const type = h('select', null, LEAKS.map(l => h('option', { value: l.id }, l.name)));
  const phase = h('select', null, ['opening', 'middlegame', 'endgame'].map(p => h('option', { value: p }, p)));
  const moveNo = h('input', { type: 'number', min: 1, max: 200, placeholder: 'move', style: { width: '90px' } });
  const url = h('input', { type: 'text', placeholder: 'game link (optional)', style: { width: '100%' }, value: prefill?.url || '' });
  const note = h('textarea', { placeholder: 'What happened, in your own words — and what you should have asked yourself. One sentence is enough.' });
  const m = modal(h('div', null,
    h('h2', { style: { marginTop: 0 } }, 'Log a mistake'),
    h('p', { class: 'muted small' }, 'One entry per mistake that changed the game. Two or three per game is plenty.'),
    h('div', { class: 'label' }, 'What kind of mistake?'), type,
    h('div', { class: 'row', style: { margin: '10px 0' } }, h('div', null, h('div', { class: 'label' }, 'Phase'), phase), h('div', null, h('div', { class: 'label' }, 'Move no.'), moveNo)),
    h('div', { class: 'label' }, 'Game'), url,
    h('div', { class: 'label', style: { marginTop: '10px' } }, 'Note'), note,
    h('div', { class: 'controls' }, h('button', { class: 'btn', onclick: () => {
      store.push('log', { d: new Date().toISOString().slice(0, 10), type: type.value, phase: phase.value, move: Number(moveNo.value) || null, url: url.value.trim(), note: note.value.trim(), opening: prefill?.opening || '' }, 2000);
      touchToday('review');
      m.close(); toast('Logged'); onSave();
    } }, 'Save'), h('button', { class: 'btn sec', onclick: () => m.close() }, 'Cancel'))));
}

async function fetchGames(user) {
  const base = 'https://api.chess.com/pub/player/' + encodeURIComponent(user.toLowerCase());
  const arch = await (await fetch(base + '/games/archives')).json();
  if (!arch.archives?.length) return { games: [], stats: null };
  const months = arch.archives.slice(-2).reverse();
  const games = [];
  for (const m of months) {
    const j = await (await fetch(m)).json();
    games.push(...(j.games || []));
    if (games.length >= 40) break;
  }
  let stats = null;
  try { stats = await (await fetch(base + '/stats')).json(); } catch { /* optional */ }
  games.sort((a, b) => b.end_time - a.end_time);
  return { games: games.slice(0, 30), stats };
}

const openingName = g => {
  const m = (g.eco || '').match(/openings\/(.+)$/);
  return m ? m[1].replace(/-\d.*$/, '').replace(/-/g, ' ') : '—';
};

export async function render(main) {
  const wrap = h('div', { class: 'wrap' });
  main.append(wrap);
  wrap.append(h('div', { class: 'hero' }, h('h1', null, 'My Games'),
    h('p', { class: 'muted', style: { margin: 0, maxWidth: '720px' } }, 'Your analysis tool finds the mistakes. This page is for the part that makes you better: naming each mistake, logging it, and letting the log decide what you train next.'),
    h('p', { style: { margin: '10px 0 0' } }, h('a', { href: '#/book/analyse-your-games' }, 'Read the chapter: How to analyse your own games →'))));

  /* --- leaks --- */
  const leaksBox = h('div');
  const logBox = h('div');
  function drawLog() {
    const log = store.get('log', []);
    leaksBox.textContent = '';
    logBox.textContent = '';
    const counts = {};
    for (const e of log) counts[e.type] = (counts[e.type] || 0) + 1;
    const ranked = LEAKS.filter(l => counts[l.id]).sort((a, b) => counts[b.id] - counts[a.id]);
    const head = h('div', { class: 'row' }, h('h2', { style: { margin: 0 } }, 'Your leaks'), h('span', { class: 'spacer' }),
      h('button', { class: 'btn sm', onclick: () => logForm(null, drawLog) }, '+ Log a mistake'));
    leaksBox.append(head);
    if (!ranked.length) leaksBox.append(h('div', { class: 'card', style: { marginTop: '10px' } }, h('p', { class: 'muted', style: { margin: 0 } }, 'Nothing logged yet. After you review a game, log the two or three mistakes that decided it. After ten games this list shows what is actually costing you rating points — which is often not what you would guess.')));
    else {
      const max = counts[ranked[0].id];
      const card = h('div', { class: 'card', style: { marginTop: '10px' } });
      ranked.forEach((l, i) => {
        const row = h('div', { style: { marginBottom: '12px' } },
          h('div', { class: 'row' }, h('b', null, `${i + 1}. ${l.name}`), h('span', { class: 'spacer' }), h('span', { class: 'pill ' + (i === 0 ? 'r' : i < 3 ? 'o' : '') }, counts[l.id] + '×')),
          h('div', { class: 'bar', style: { margin: '5px 0' } }, h('i', { style: { width: (100 * counts[l.id] / max) + '%', background: i === 0 ? 'var(--red)' : i < 3 ? 'var(--orange)' : 'var(--green)' } })));
        if (i < 3) { const fix = h('div', { class: 'small' }, 'Train it: '); l.fix.forEach(([href, label], k) => { if (k) fix.append(' · '); fix.append(h('a', { href }, label)); }); row.append(fix); }
        card.append(row);
      });
      leaksBox.append(card);
    }
    if (log.length) {
      logBox.append(h('h2', null, `Log (${log.length})`));
      const t = h('table', { class: 't' }, h('tr', null, ['Date', 'Mistake', 'Phase', 'Note', ''].map(x => h('th', null, x))));
      log.slice().reverse().slice(0, 60).forEach(e => {
        const l = LEAKS.find(x => x.id === e.type);
        t.append(h('tr', null, h('td', { class: 'small', style: { whiteSpace: 'nowrap' } }, e.d), h('td', null, l?.name || e.type), h('td', { class: 'small' }, e.phase + (e.move ? ` · move ${e.move}` : '')),
          h('td', { class: 'small muted' }, e.note, e.url ? h('span', null, ' ', h('a', { href: e.url, target: '_blank', rel: 'noopener' }, 'game')) : null),
          h('td', null, h('button', { class: 'btn ghost sm', title: 'Delete', onclick: () => { store.set('log', store.get('log', []).filter(x => x !== e && !(x.d === e.d && x.note === e.note && x.type === e.type))); drawLog(); } }, '✕'))));
      });
      logBox.append(t);
    }
  }
  drawLog();
  wrap.append(leaksBox);

  /* --- recent games --- */
  const gamesBox = h('div');
  wrap.append(gamesBox, logBox);
  const userInput = h('input', { type: 'text', value: store.get('user', 'ciki_3'), style: { width: '160px' } });
  const reviewed = () => store.get('reviewed', {});
  async function drawGames() {
    gamesBox.textContent = '';
    gamesBox.append(h('div', { class: 'row', style: { marginTop: '26px' } }, h('h2', { style: { margin: 0 } }, 'Recent games'), h('span', { class: 'spacer' }),
      h('span', { class: 'small muted' }, 'chess.com user'), userInput,
      h('button', { class: 'btn sec sm', onclick: () => { store.set('user', userInput.value.trim()); drawGames(); } }, 'Load')));
    const card = h('div', { class: 'card', style: { marginTop: '10px' } }, h('span', { class: 'muted' }, 'Loading from chess.com…'));
    gamesBox.append(card);
    const user = store.get('user', 'ciki_3');
    try {
      const { games, stats } = await fetchGames(user);
      card.textContent = '';
      if (stats?.chess_rapid?.last) { store.set('rating.rapid', stats.chess_rapid.last.rating); card.append(h('p', { class: 'small muted' }, `Rapid ${stats.chess_rapid.last.rating}${stats.chess_blitz?.last ? ' · Blitz ' + stats.chess_blitz.last.rating : ''} (live from chess.com)`)); }
      if (!games.length) { card.append(h('p', { class: 'muted' }, 'No recent games found.')); return; }
      const t = h('table', { class: 't', style: { margin: 0 } }, h('tr', null, ['', 'Date', 'Type', 'You', 'Result', 'Opening', ''].map(x => h('th', null, x))));
      for (const g of games) {
        const white = g.white.username.toLowerCase() === user.toLowerCase();
        const me = white ? g.white : g.black, opp = white ? g.black : g.white;
        const res = me.result === 'win' ? 'Won' : ['agreed', 'repetition', 'stalemate', 'insufficient', '50move', 'timevsinsufficient'].includes(me.result) ? 'Draw (' + me.result + ')' : 'Lost (' + me.result + ')';
        const cb = h('input', { type: 'checkbox', title: 'Reviewed' });
        cb.checked = !!reviewed()[g.url];
        cb.addEventListener('change', () => { const r = reviewed(); if (cb.checked) r[g.url] = 1; else delete r[g.url]; store.set('reviewed', r); if (cb.checked) touchToday('review'); });
        t.append(h('tr', null, h('td', null, cb),
          h('td', { class: 'small', style: { whiteSpace: 'nowrap' } }, new Date(g.end_time * 1000).toISOString().slice(0, 10)),
          h('td', { class: 'small' }, g.time_class),
          h('td', { class: 'small' }, `${white ? 'White' : 'Black'} ${me.rating} v ${opp.rating}`),
          h('td', null, h('span', { class: 'pill ' + (res.startsWith('Won') ? 'g' : res.startsWith('Lost') ? 'r' : 'o') }, res)),
          h('td', { class: 'small muted' }, openingName(g)),
          h('td', { style: { whiteSpace: 'nowrap' } }, h('a', { class: 'btn ghost sm', href: g.url, target: '_blank', rel: 'noopener' }, 'Open'),
            h('button', { class: 'btn ghost sm', onclick: () => logForm({ url: g.url, opening: openingName(g) }, drawLog) }, '+ Log'))));
      }
      card.append(t, h('p', { class: 'small dim', style: { margin: '10px 0 0' } }, 'Tick a game once you have reviewed it. Losses teach the most.'));
    } catch (err) {
      card.textContent = '';
      card.append(h('p', { class: 'muted', style: { margin: 0 } }, 'Could not reach chess.com right now (you may be offline). The mistake log works without it.'));
    }
  }
  drawGames();

  /* --- backup --- */
  wrap.append(h('h2', null, 'Backup'), h('div', { class: 'card row' },
    h('span', { class: 'muted small' }, 'All progress on this site is stored in this browser only.'), h('span', { class: 'spacer' }),
    h('button', { class: 'btn sec sm', onclick: () => {
      const a = h('a', { href: URL.createObjectURL(new Blob([store.exportJSON()], { type: 'application/json' })), download: 'project1300-progress.json' });
      a.click();
    } }, 'Export progress'),
    h('button', { class: 'btn sec sm', onclick: () => {
      const inp = h('input', { type: 'file', accept: '.json,application/json' });
      inp.addEventListener('change', async () => { try { store.importJSON(await inp.files[0].text()); toast('Progress imported'); location.reload(); } catch { toast('That file could not be read'); } });
      inp.click();
    } }, 'Import')));
  return null;
}
