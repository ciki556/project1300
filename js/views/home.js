// Home: where you stand, what your own games say, and what to do today.
import { h, loadJSON } from '../util.js';
import { store, streak } from '../store.js';
import { loadBook } from './book.js';
import { puzzleRating } from './puzzles.js';

const START = 800, GOAL = 1300;

function fact(big, label, text, href, link) {
  return h('div', { class: 'card' }, h('div', { class: 'stat' }, big), h('div', { class: 'label', style: { margin: '6px 0' } }, label),
    h('div', { class: 'small muted' }, text), href ? h('div', { class: 'small', style: { marginTop: '8px' } }, h('a', { href }, link + ' →')) : null);
}

export async function render(main) {
  const [book, profile, eg] = await Promise.all([loadBook(), loadJSON('data/profile.json').catch(() => null), loadJSON('data/endgames.json').catch(() => null)]);
  const wrap = h('div', { class: 'wrap' });
  main.append(wrap);
  const rating = store.get('rating.rapid', profile?.rapid || START);
  const pct = Math.max(0, Math.min(100, (100 * (rating - 600)) / (GOAL - 600)));
  const today = store.get('days.' + new Date().toISOString().slice(0, 10), {});
  const chapters = book.parts.flatMap(p => p.chapters);
  const read = store.get('book.read', {});
  const nextCh = chapters.find(c => !read[c.id]) || chapters[0];
  const egAll = eg ? eg.groups.flatMap(g => g.items) : [];
  const egDone = egAll.filter(i => store.get('eg.' + i.id, 0) === 2).length;

  wrap.append(h('div', { class: 'hero' },
    h('div', { class: 'row' },
      h('div', null, h('h1', null, 'Road to 1300'),
        h('p', { class: 'muted', style: { margin: 0 } }, `chess.com rapid · ${profile?.user || 'you'} · ${streak()} day streak`)),
      h('div', { class: 'spacer' }),
      h('div', { class: 'center' }, h('div', { class: 'stat' }, rating), h('div', { class: 'label' }, 'rapid now')),
      h('div', { class: 'center' }, h('div', { class: 'stat', style: { color: 'var(--green)' } }, GOAL), h('div', { class: 'label' }, 'goal'))),
    h('div', { class: 'bar', style: { height: '12px', marginTop: '16px' } }, h('i', { style: { width: pct + '%' } })),
    h('div', { class: 'row small muted', style: { marginTop: '4px' } }, '600', h('span', { class: 'spacer' }), '950', h('span', { class: 'spacer' }), '1300')));

  /* today */
  const task = (done, title, sub, href, cta) => h('a', { class: 'tile', href },
    h('div', { class: 'row' }, h('span', { class: 'st', style: { width: '22px', height: '22px', borderRadius: '50%', background: done ? 'var(--green)' : 'var(--card-hi)', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', fontSize: '.75rem' } }, done ? '✓' : ''), h('h3', { style: { margin: 0 } }, title)),
    h('div', { class: 'muted small', style: { margin: '6px 0 10px', minHeight: '2.8em' } }, sub), h('span', { class: 'btn sm' }, cta));
  wrap.append(h('h2', null, 'Today\'s session'), h('p', { class: 'muted', style: { marginTop: '-6px' } }, 'About 40 minutes. Short and regular beats long and rare.'),
    h('div', { class: 'grid g3' },
      task(today.vision, '1 · Warm up', 'Two board-vision sprints.', '#/vision', '2 min'),
      task(today.safety, '2 · Blunder check', 'Ten rounds of "Safe or blunder?" and loose pieces.', '#/safety', '5 min'),
      task(today.puzzle, '3 · Calculate', 'Puzzles: solve the full line before you move. Mix in blind ones.', '#/puzzles', '10 min'),
      task(today.endgame, '4 · Endgame', `One or two positions against perfect defence. ${egDone}/${egAll.length} mastered.`, '#/endgames', '10 min'),
      task(today.book, '5 · Read', nextCh ? `Next chapter: ${nextCh.title}` : 'Re-read a chapter.', nextCh ? '#/book/' + nextCh.id : '#/book', '10 min'),
      task(today.review, '6 · Play and review', 'Play a 10-minute game, then log the mistakes that decided it.', '#/games', 'after each game')));

  /* what your games say */
  if (profile) {
    const f = profile.facts, c = profile.counts;
    wrap.append(h('h2', null, 'What your own games say'),
      h('p', { class: 'muted', style: { marginTop: '-6px' } }, `From your ${c.rapid} rapid games on chess.com (${c.w} won, ${c.l} lost, ${c.d} drawn), read on ${profile.asOf}.`));
    const grid = h('div', { class: 'grid g4' });
    if (f.clockMedianLeft != null) grid.append(fact(f.clockMedianLeft + '%', 'of your clock unused', `In a typical rapid loss you were mated or resigned with about ${f.clockMedianLeft}% of your time still on the clock. ${f.lossesWithHalfClock} of ${f.lossesTimed} losses ended with more than half the time left. You have time to check your moves — use it.`, '#/book/time-management', 'Time in a 10-minute game'));
    grid.append(fact(`${f.lossesUnder25}/${f.losses}`, 'losses inside 25 moves', 'Most of your losses are over before an endgame is reached: they are decided by pieces dropped and threats missed in the opening and middlegame.', '#/book/safety-check', 'The safety check'));
    grid.append(fact(String(f.blownLeads), 'won games lost', `In ${f.blownLeads} of your ${f.losses} rapid losses you had been at least a piece ahead at some point. Converting a lead is a skill of its own.`, '#/book/technique', 'Converting an advantage'));
    grid.append(fact(String(f.stalemates + f.insufficient), 'half-points given away', `${f.stalemates} stalemates and ${f.insufficient} draws by insufficient material; in ${f.drawsWhileAhead} draws you finished a rook or more ahead. The basic mates need to be automatic.`, '#/endgames', 'Endgame Trainer'));
    wrap.append(grid);

    const faced = h('div', { class: 'grid g2', style: { marginTop: '16px' } });
    const tbl = (title, rowsData, col) => {
      const t = h('table', { class: 't', style: { margin: 0 } }, h('tr', null, [col, 'Games', 'Won', 'Lost'].map(x => h('th', null, x))));
      rowsData.forEach(r => t.append(h('tr', null, h('td', null, r.line || r.name), h('td', null, r.n), h('td', null, r.w), h('td', null, r.l))));
      return h('div', { class: 'card pad0' }, h('div', { style: { padding: '14px 18px 8px', fontWeight: 800 } }, title), t);
    };
    faced.append(tbl('As White (you play 1.e4) — what you face', profile.asWhite.replies, 'Reply'), tbl('As Black — what you face', profile.asBlack.lines.slice(0, 6), 'First moves'));
    wrap.append(faced, h('p', { class: 'small', style: { marginTop: '8px' } }, h('a', { href: '#/book/opening-map' }, 'How to meet the openings you actually face →'), ' · ', h('a', { href: '#/spar' }, 'Spar against them →')));
  }

  /* progress */
  wrap.append(h('h2', null, 'Progress'));
  const prog = (label, a, b, href) => h('a', { class: 'tile', href }, h('div', { class: 'label' }, label), h('div', { class: 'stat', style: { margin: '6px 0 10px' } }, a, h('small', null, b != null ? ' / ' + b : '')),
    b != null ? h('div', { class: 'bar' }, h('i', { style: { width: (100 * a / Math.max(1, b)) + '%' } })) : null);
  const log = store.get('log', []);
  wrap.append(h('div', { class: 'grid g4' },
    prog('Chapters read', chapters.filter(c => read[c.id]).length, chapters.length, '#/book'),
    prog('Endgames mastered', egDone, egAll.length, '#/endgames'),
    prog('Puzzle rating', puzzleRating(), null, '#/puzzles'),
    prog('Mistakes logged', log.length, null, '#/games')));
  return null;
}
