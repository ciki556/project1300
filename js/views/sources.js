// Sources: every work the book draws on, how far it was actually read, and why it is trusted.
import { h } from '../util.js';
import { loadBook } from './book.js';

const ACCESS = {
  read: ['Read in full for this book', 'These texts were downloaded and are quoted word for word. Quote boxes in the chapters are cut from them by a script, so nothing in a quote box is retyped or paraphrased.'],
  data: ['Data sets used directly', 'Open data used for the interactive parts.'],
  cited: ['Cited, but not read in full', 'Modern books and coaching material that could not be opened while this site was built (the build machine could only reach Wikipedia, Project Gutenberg\'s mirror and Lichess data). Their ideas appear in the book only where a fully-read source reports them, and they are marked with a dashed chip. Treat them as the reading list: this is where to go deeper.'],
};

export async function render(main, args) {
  const book = await loadBook();
  const wrap = h('div', { class: 'narrow' });
  wrap.append(h('div', { class: 'hero' }, h('h1', null, 'Sources'),
    h('p', { class: 'muted', style: { margin: 0 } }, 'The teaching in this book is not original. It is compiled from the works below, and each claim in a chapter carries a chip pointing here. Solid chips mean the source was read in full; dashed chips mean it is cited through another source.')));
  if (book.method) wrap.append(h('div', { class: 'card', html: book.method }));
  for (const [acc, [title, blurb]] of Object.entries(ACCESS)) {
    const list = Object.entries(book.sources).filter(([, s]) => s.access === acc);
    if (!list.length) continue;
    wrap.append(h('h2', null, title), h('p', { class: 'muted' }, blurb));
    for (const [id, s] of list) {
      const card = h('div', { class: 'card', id: 'src-' + id, style: { marginBottom: '10px' } },
        h('div', { class: 'row' }, h('span', { class: 'cite' + (acc === 'cited' ? ' weak' : '') }, s.short || id),
          h('b', null, s.title), h('span', { class: 'muted' }, [s.author, s.year].filter(Boolean).join(', '))),
        s.trust ? h('p', { class: 'small', style: { margin: '8px 0 4px' }, html: '<b>Why trust it:</b> ' + s.trust }) : null,
        s.used ? h('p', { class: 'small muted', style: { margin: '0 0 4px' }, html: '<b>Used for:</b> ' + s.used }) : null,
        s.checked ? h('p', { class: 'small muted', style: { margin: '0 0 4px' }, html: '<b>Cross-check:</b> ' + s.checked }) : null,
        h('div', { class: 'small dim' }, s.license ? s.license + ' · ' : '', s.url ? h('a', { href: s.url, target: '_blank', rel: 'noopener' }, s.url.replace(/^https?:\/\//, '').slice(0, 70)) : ''));
      if (id === args[0]) card.style.outline = '2px solid var(--gold)';
      wrap.append(card);
    }
  }
  main.append(wrap);
  if (args[0]) setTimeout(() => document.getElementById('src-' + args[0])?.scrollIntoView({ block: 'center' }), 50);
  return null;
}
