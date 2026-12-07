"""Part: Openings — nine openings, 58 lines, every move explained.

Per move the reader gets (1) what the move does on the board, read off the position by tools/annotate_openings.py,
(2) Stockfish's verdict, and (3) the explanation from the Wikibooks book "Chess Opening Theory" for that exact
position, cut word for word from the stored copy in sources/wikibooks/ (CC BY-SA 4.0). Nothing here is written by hand
except the line names and the short connecting notes marked as editor's notes.
"""
import html, json, re
import chess
from booklib import part, chapter, quote, note, drill, _add, source, SOURCES, BuildError, _norm, ROOT
from c00_sources import wp, PROFILE
from c80_lines import OPENINGS, LINES, tokens

WB = ROOT / 'sources' / 'wikibooks'
wb_index = json.loads((WB / 'index.json').read_text(encoding='utf-8'))
analysis = json.loads((ROOT / 'data' / 'opening_analysis.json').read_text(encoding='utf-8'))

source('wikibooks', short='Wikibooks', author='Wikibooks contributors', title='Chess Opening Theory', year=2026, kind='wikibooks',
       file=None, access='read', license='CC BY-SA 4.0', url='https://en.wikibooks.org/wiki/Chess_Opening_Theory',
       trust='An open, collaboratively written opening book with one page per position. Like Wikipedia it is a tertiary source, so it is used for '
             'the standard explanation of each move rather than for opinion. Pages for the main lines are detailed; deeper or rarer positions often have no page.',
       used='The explanation shown for each move in the Openings part, wherever the position has a page.',
       checked='Every explanation is cut word for word from a stored copy of the page (sources/wikibooks/, with the page address in index.json). '
               'The moves themselves were checked separately with Stockfish, and the program\'s description of what each move does is computed from the board.')
SOURCES['wikibooks']['access'] = 'read'

PAGE_PREFIX = 'Chess_Opening_Theory/'


def wb_slug(sans):
    from fetch_wikibooks import page_title, slug
    return slug(page_title(sans))


def wb_entry(sans):
    e = wb_index.get(wb_slug(sans))
    return e if e and e.get('exists') else None


BOILER = re.compile(r'(stub|This page|Wikibooks|help by expanding|you can help|edit this page|Theory table|References)', re.I)


def wb_explanation(sans, limit=650):
    """The opening paragraph(s) of the page for this position, verbatim, or None."""
    e = wb_entry(sans)
    if not e:
        return None
    text = (WB / e['file']).read_text(encoding='utf-8')
    paras = text.split('\n\n')
    # the first section is the one about the move just played
    out, started = [], False
    for p in paras:
        if re.match(r'^=+.*=+$', p.strip()):
            if started:
                break
            started = True
            continue
        if not started:
            continue
        if BOILER.search(p) or len(p) < 40:
            continue
        out.append(p)
        if sum(len(x) for x in out) > limit * 0.6:
            break
    if not out:
        return None
    body = ' '.join(out) if len(out) == 1 else '\n\n'.join(out)
    if len(body) > limit:                                     # cut at a sentence end
        cut = max(body.rfind('. ', 0, limit), body.rfind('.\n', 0, limit))
        if cut > 80:
            body = body[:cut + 1]
    for p in body.split('\n\n'):
        if _norm(p) not in _norm(text):
            raise BuildError(f'Wikibooks text not verbatim: {p[:60]!r}')
    title = e['title'][len(PAGE_PREFIX):] if e['title'].startswith(PAGE_PREFIX) else e['title']
    return dict(html=''.join(f'<p>{html.escape(p)}</p>' for p in body.split('\n\n')), url=e['url'],
                title='Wikibooks, Chess Opening Theory: ' + title.replace('_', ' '), license='CC BY-SA 4.0')


def wb_quote(sans, loc_note='', limit=1400):
    """A quote block from the page for this position (overview of the opening)."""
    ex = wb_explanation(sans, limit)
    if not ex:
        return
    _add(dict(t='quote', src='wikibooks', html=ex['html'], loc=ex['title'].split(': ', 1)[1] + loc_note, converted=False))


def number(seq):
    b, out = chess.Board(), []
    for san in seq:
        out.append((b.fullmove_number, 'w' if b.turn else 'b'))
        b.push_san(san)
    return out


def threat_uci(fen_after, threat_text, mover):
    if not threat_text:
        return None
    m = re.match(r'Threatens (\S+?)( with mate)?\.$', threat_text)
    if not m:
        return None
    b = chess.Board(fen_after)
    b.turn = chess.WHITE if mover == 'w' else chess.BLACK
    b.ep_square = None
    try:
        return b.parse_san(m.group(1)).uci()
    except ValueError:
        return None


def wb_mention(seq, i, n, t, used):
    """No page for this position: a paragraph on one of the three previous pages that names this exact move."""
    nums = number(seq)

    def mpat(k):
        nn, tt = nums[k]
        return (rf'\b{nn}\.\s?' if tt == 'w' else rf'\b{nn}\s?\.\.\.\s?') + re.escape(seq[k].rstrip('+#')) + r'(?![a-zA-Z0-9])'

    pat = re.compile(mpat(i))
    for back in range(1, 4):
        j = i - back
        if j < 0:
            break
        e = wb_entry(seq[:j + 1])
        if not e:
            continue
        text = (WB / e['file']).read_text(encoding='utf-8')
        for para in text.split('\n\n'):
            if re.match(r'^=+.*=+$', para.strip()) or BOILER.search(para) or para in used or len(para) > 900:
                continue
            m = pat.search(para)
            if m:
                # two or three pages back: the moves in between must be named too, in order, so the paragraph is about this line
                pos, ok = 0, True
                for k in range(j + 1, i):
                    mk = re.compile(mpat(k)).search(para, pos)
                    if not mk or mk.start() > m.start():
                        ok = False
                        break
                    pos = mk.end()
                if not ok:
                    continue
                used.add(para)
                title = e['title'][len(PAGE_PREFIX):] if e['title'].startswith(PAGE_PREFIX) else e['title']
                return dict(html=f'<p>{html.escape(para)}</p>', url=e['url'], license='CC BY-SA 4.0',
                            title='Wikibooks, Chess Opening Theory: ' + title.replace('_', ' '), earlier=True)
    return None


def build_plies(seq, plies, offset=0):
    nums = number(seq)
    out, used = [], set()
    for k, p in enumerate(plies):
        i = offset + k
        n, t = nums[i]
        q = dict(p)
        ex = wb_explanation(seq[:i + 1])
        if ex:
            used.update(x for x in re.findall(r'<p>(.*?)</p>', ex['html']))
        else:
            ex = wb_mention(seq, i, n, t, used)
        q.update(n=n, t=t, expl=ex)
        q['threatUci'] = threat_uci(p['fen'], p.get('threat'), t)
        out.append(q)
    return out


# ------------------------------------------------------------------ part and chapters
part('openings', 'Openings', f'{len(OPENINGS)} openings, {len(LINES)} lines; the ones from your own games first. Every move explained, every line checked by Stockfish.')

ODATA = dict(openings={}, lines={})
by_opening = {}
for L in LINES:
    by_opening.setdefault(L['opening'], []).append(L)

SUMMARY = {
    'ruy': 'The most deeply analysed of all 1.e4 e5 openings: the bishop puts pressure on the knight that guards e5.',
    'italian': 'The bishop aims at f7 straight away; quiet manoeuvring or sharp attacks, depending on what Black chooses.',
    'scotch': 'White opens the centre at once with 3.d4 and gets free piece play.',
    'vienna': '2.Nc3 first, keeping f4 in reserve — from quiet set-ups to wild gambits.',
    'kings-gambit': 'The most romantic opening: a pawn for the centre and the f-file. Sharp for both sides.',
    'queens-gambit': 'The classical answer to 1…d5: offer the c-pawn to pull Black\'s d-pawn away from the centre.',
    'london': 'A system: the same set-up against almost anything — d4, Bf4, e3, c3, Nd2, Bd3.',
    'caro-kann': 'A solid answer to 1.e4: …c6 prepares …d5 without shutting in the light-squared bishop.',
    'scandinavian': 'Black strikes at e4 on move one and accepts that the queen may come out early.',
    'four-knights': 'Both sides bring out both knights first — the opening you meet more than any other line of 1.e4 e5.',
    'early-queen': 'White brings the queen out at once, aiming at f7. How to stop Scholar\'s Mate and punish the queen.',
    'reti': 'White starts with the knight and keeps the pawns flexible — the most common of your unusual first moves.',
    'pirc': 'Black lets White build a big centre and attacks it later with pieces — your weakest opening as White.',
    'kings-indian': 'Black fianchettoes, lets White take the centre, then strikes back with …e5 or …c5.',
}
BY = PROFILE.get('byOpening', {})
FEATURED = 8          # an opening counts as "from your games" from this many games on


def yours_html(oid):
    y = BY.get(oid)
    if not y or not y['n']:
        return None
    parts = []
    if y['w']['n']:
        parts.append(f"as White {y['w']['n']} game{'s' if y['w']['n'] != 1 else ''} ({y['w']['w']} won, {y['w']['l']} lost)")
    if y['b']['n']:
        parts.append(f"as Black {y['b']['n']} game{'s' if y['b']['n'] != 1 else ''} ({y['b']['w']} won, {y['b']['l']} lost)")
    return f"{y['n']} of your games — " + '; '.join(parts)

ORDER = sorted(OPENINGS, key=lambda o: -(BY.get(o['id'], {}).get('n', 0) if BY.get(o['id'], {}).get('n', 0) >= FEATURED else -1))
for op in ORDER:
    seq0 = tokens(op['moves'])
    chap_id = 'op-' + op['id']
    lines = by_opening[op['id']]
    chapter(chap_id, op['name'], SUMMARY[op['id']], 10 + 4 * len(lines))
    yh = yours_html(op['id'])
    if yh:
        featured = BY[op['id']]['n'] >= FEATURED
        _add(dict(t='html', html=f'<div class="yours-box{" featured" if featured else ""}"><b>{"⭐ From your games" if featured else "In your games"}</b> · {yh}. '
                                 f'<span class="dim">Counted from your chess.com rapid and blitz games ({PROFILE["asOf"]}).</span></div>'))
    # Wikipedia's definition, then the Wikibooks overview of the defining position
    W = wp(op['wp'])
    text = (ROOT / 'sources' / SOURCES[W]['file']).read_text(encoding='utf-8')
    paras = [p for p in text.split('\n\n') if len(p) > 120 and not p.startswith('==')]
    first = paras[0]
    quote(W, ' '.join(first.split()[:6]), ' '.join(first.split()[-5:]))
    wb_quote(seq0)
    side_word = 'White' if op['side'] == 'w' else 'Black'
    other = 'Black' if op['side'] == 'w' else 'White'
    note(f'How to use this chapter. The {op["name"]} is played by {side_word}. Each line below is something {other} can do against it, '
         f'so every line teaches both jobs: playing the {op["name"]}, and facing it. Step through a line once with ▶, reading what each move does; '
         f'then press <b>Practise as {side_word}</b> or <b>Practise as {other}</b>: you make every move yourself, and a wrong move shows an arrow to the right one with the reason. '
         f'Lines marked as traps can only be practised from the side that springs the trap. Progress and reviews are on the <a href="#/openings">Openings</a> page.')
    for idx, L in enumerate(lines, 1):
        seq = tokens(L['moves'])
        an = analysis.get(L['id'])
        if not an or len(an['main']) != len(seq):
            raise BuildError(f'no engine analysis for {L["id"]} — run tools/annotate_openings.py')
        main = build_plies(seq, an['main'])
        vars_ = []
        for (after, v), va in zip(L.get('vars', []), an['vars']):
            full = seq[:after] + tokens(v)
            vars_.append(dict(after=after, plies=build_plies(full, va['plies'], after)))
        ODATA['lines'][L['id']] = dict(id=L['id'], opening=op['id'], name=L['name'], trap=bool(L.get('trap')), victim=L.get('victim'), main=main, vars=vars_)
        start = len(seq0)
        shown = ' '.join((f'{n}.' if t == 'w' else (f'{n}…' if k == start else '')) + s
                         for k, ((n, t), s) in enumerate(zip(number(seq), seq)) if k >= start)
        have = sum(1 for p in main if p['expl'])
        _add(dict(t='oline', line=L['id'], label=f'Line {idx} of {len(lines)}' + (' · trap' if L.get('trap') else ''), title=L['name'],
                  cap=f'{html.escape(shown)}<br><span class="dim">{have} of {len(main)} moves have a Wikibooks explanation; every move has the program\'s description and Stockfish\'s verdict.</span>'))
    drill('#/openings', f'Drill the {op["name"]} lines', 'Openings page: progress for every line, as White and as Black, and a review queue.', 'wQ')
    ODATA['openings'][op['id']] = dict(id=op['id'], name=op['name'], side=op['side'], chapter=chap_id, lines=[l['id'] for l in lines],
                                      movesText=op['moves'], yours=BY.get(op['id']), featured=BY.get(op['id'], {}).get('n', 0) >= FEATURED)

(ROOT / 'data' / 'opening_lines.json').write_text(json.dumps(ODATA, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# place this part right after "Opening principles and what you face"
from booklib import PARTS  # noqa: E402
_p = PARTS.pop()
PARTS.insert(next(i for i, p in enumerate(PARTS) if p['id'] == 'opening-basics') + 1, _p)
