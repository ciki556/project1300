"""Helpers for assembling the book from outside sources.

Rules enforced here, so the book cannot drift into unsourced text:
  * quote(...) cuts a passage out of a file in sources/ by its first and last words. If the
    words are not found exactly, the build fails.
  * Every comment on a board that names a source must occur word for word in that source,
    otherwise the build fails. (Comments starting with "ed:" are editor's notes and are shown as such.)
  * Old descriptive notation ("K - Kt 1") may be modernised only through explicit
    [[old=>new]] pairs, so the original wording stays checkable.
  * Every move line is replayed with python-chess; illegal moves fail the build.
"""
import html, io, json, re
from pathlib import Path
import chess, chess.pgn

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'sources'

SOURCES = {}
PARTS = []
TRAINER = []     # endgame trainer groups
SPAR = []        # sparring groups
CHECKS = []      # positions to verify with tablebase / engine: (label, fen, expect)
_cur = {'chapter': None, 'n': 0}


class BuildError(Exception):
    pass


# ------------------------------------------------------------------ sources
def source(id, **meta):
    """access: 'read' (text is in sources/ and was read in full), 'data', or 'cited'."""
    meta.setdefault('access', 'read' if meta.get('file') else 'cited')
    SOURCES[id] = meta


_norm_cache = {}


def _norm(s):
    s = re.sub(r'\{\d+\}', ' ', s)                 # Gutenberg page markers
    s = s.replace('[Illustration]', ' ').replace('_', '')
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    return re.sub(r'\s+', ' ', s).strip()


def source_text(src):
    if src not in _norm_cache:
        meta = SOURCES[src]
        raw = (SRC / meta['file']).read_text(encoding='utf-8', errors='replace')
        for pat in meta.get('strip', []):          # e.g. ASCII diagrams that interrupt sentences in the plain-text edition
            raw = re.sub(pat, '', raw, flags=re.M)
        _norm_cache[src] = (raw, _norm(raw))
    return _norm_cache[src]


def _paragraphs(raw):
    raw = re.sub(r'\{\d+\}', '', raw).replace('[Illustration]', '')
    paras = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', raw)]
    out = []
    for p in paras:
        if not p:
            continue
        # a sentence that was interrupted by a removed diagram: glue the halves back together
        if out and out[-1][-1] not in '.!?:;"\')]_' and p[0].islower():
            out[-1] += ' ' + p
        else:
            out.append(p)
    return out


def _to_html(p):
    p = html.escape(p, quote=False)
    p = re.sub(r'_([^_]+)_', r'<em>\1</em>', p)
    p = re.sub(r"^(={2,})\s*(.+?)\s*\1$", r'<b>\2</b>', p)   # wikipedia section headings
    return p


def _apply_subs(text, subs):
    """Ordered (old, new) replacements, each searched after the previous one."""
    pos = 0
    for old, new in subs or []:
        i = text.find(old, pos)
        if i < 0:
            raise BuildError(f'substitution not found (in order): {old!r}')
        text = text[:i] + new + text[i + len(old):]
        pos = i + len(new)
    return text


def _inline(text):
    """[[old=>new]] -> (original text, display text)."""
    orig = re.sub(r'\[\[(.+?)=>(.*?)\]\]', r'\1', text)
    disp = re.sub(r'\[\[(.+?)=>(.*?)\]\]', r'\2', text)
    return orig, disp


def verbatim(src, text):
    """Fail unless `text` (after undoing [[old=>new]]) occurs word for word in the source."""
    orig, disp = _inline(text)
    _, norm = source_text(src)
    if _norm(orig) not in norm:
        raise BuildError(f'NOT VERBATIM in {src}: {orig[:120]!r}')
    return disp


# ------------------------------------------------------------------ structure
def part(id, title, blurb=''):
    PARTS.append(dict(id=id, title=title, blurb=blurb, chapters=[]))


def chapter(id, title, summary='', minutes=None):
    ch = dict(id=id, title=title, summary=summary, minutes=minutes, blocks=[])
    PARTS[-1]['chapters'].append(ch)
    _cur['chapter'] = ch
    _cur['n'] = 0


def _add(block):
    _cur['n'] += 1
    block.setdefault('id', f"b{_cur['n']}")
    _cur['chapter']['blocks'].append(block)
    return block


def h2(text): _add(dict(t='h', text=text))
def h3(text): _add(dict(t='h', text=text, level=3))
def note(text): _add(dict(t='note', html=text))
def raw(text): _add(dict(t='html', html=text))


def quote(src, start, end, loc=None, subs=None, drop=None):
    """Cut the passage from `start` to `end` (inclusive) out of the source, paragraph structure kept."""
    rawtext, _ = source_text(src)
    paras = _paragraphs(rawtext)
    joined = '\n\n'.join(paras)
    plain = joined.replace('_', '')
    # work on the underscore-free text for matching, then map back by paragraph
    i = plain.find(start)
    if i < 0:
        raise BuildError(f'quote start not found in {src}: {start!r}')
    if plain.find(start, i + 1) >= 0:
        raise BuildError(f'quote start is ambiguous in {src}: {start!r}')
    j = plain.find(end, i)
    if j < 0:
        raise BuildError(f'quote end not found in {src}: {end!r}')
    # translate offsets in `plain` to offsets in `joined`
    def to_joined(k):
        n = -1
        for idx, ch in enumerate(joined):
            if ch != '_':
                n += 1
                if n == k:
                    return idx
        return len(joined)
    a, b = to_joined(i), to_joined(j + len(end) - 1) + 1
    passage = joined[a:b]
    if passage.count('_') % 2:           # keep italics balanced
        passage += '_' if joined[b:b + 1] == '_' else ''
        if passage.count('_') % 2:
            passage = passage.replace('_', '')
    for d in drop or []:
        if d not in passage:
            raise BuildError(f'drop text not found: {d!r}')
        passage = passage.replace(d, ' […] ')
    converted = bool(subs)
    passage = _apply_subs(passage, subs)
    body = ''.join(f'<p>{_to_html(p)}</p>' for p in passage.split('\n\n') if p.strip())
    _add(dict(t='quote', src=src, html=body, loc=loc, converted=converted))


def points(items, title=None):
    """items: [(html, [source ids])]. Each point must name at least one source."""
    out = []
    for it in items:
        text, cites = it
        if not cites:
            raise BuildError(f'point without a source: {text[:60]!r}')
        for c in cites:
            if c not in SOURCES:
                raise BuildError(f'unknown source {c!r}')
        _check_inline_quotes(text, cites)
        out.append(dict(html=text, cites=cites))
    _add(dict(t='points', title=title, items=out))


WARNINGS = []


def _check_inline_quotes(text, cites):
    """Anything in "double quotes" (25+ characters) inside a key point must occur in one of the cited texts."""
    plain = re.sub(r'<[^>]+>', '', text)
    for q in plain.split('"')[1::2]:
        if len(q) < 25:
            continue
        for frag in re.split(r'\s*…\s*|\s*\.\.\.\s*', q):
            frag = frag.strip(' .,;:')
            if len(frag) < 20:
                continue
            ok = False
            for c in cites:
                if SOURCES[c].get('file'):
                    if _norm(frag) in source_text(c)[1]:
                        ok = True
                        break
            if not ok:
                WARNINGS.append(f"{_cur['chapter']['id']}: quoted words not found in cited sources: {frag[:90]!r}")


def table(head, rows, cap=None, cites=None):
    _add(dict(t='table', head=head, rows=rows, cap=cap, cites=cites or []))


def drill(href, label, sub='', icon='wN'):
    _add(dict(t='drill', href=href, label=label, sub=sub, icon=icon))


def checklist(id, items, resettable=False):
    _add(dict(t='checklist', id=id, items=items, resettable=resettable))


# ------------------------------------------------------------------ boards
def _arrows(spec):
    out = []
    for a in (spec or '').split():
        color = {'G': 'green', 'R': 'red', 'B': 'blue', 'O': 'orange', 'Y': 'yellow'}.get(a[0], 'green')
        sq = a[1:] if a[0] in 'GRBOY' else a
        out.append({'from': sq[:2], 'to': sq[2:4], 'color': color})
    return out


def _tree(fen, pgn, src):
    game = chess.pgn.read_game(io.StringIO(f'[SetUp "1"]\n[FEN "{fen}"]\n\n{pgn} *'))
    if game is None or game.errors:
        raise BuildError(f'bad move line from {fen}: {game.errors if game else pgn[:60]}')

    def walk(node):
        line = []
        while node.variations:
            main = node.variations[0]
            board = node.board()
            n = dict(s=board.san(main.move), u=main.move.uci(), f=main.board().fen(), m=board.fullmove_number,
                     t='w' if board.turn else 'b')
            c = main.comment.strip()
            arrows = re.findall(r'\[%cal ([^\]]+)\]', c)
            c = re.sub(r'\[%cal [^\]]+\]', '', c).strip()
            if arrows:
                n['a'] = _arrows(arrows[0].replace(',', ' '))
            if c:
                if c.startswith('ed:'):
                    n['c'] = '<span class="dim">[Editor: ' + html.escape(c[3:].strip(), quote=False) + ']</span>'
                elif src and SOURCES[src].get('file'):
                    n['c'] = html.escape(verbatim(src, c), quote=False)
                else:
                    raise BuildError(f'comment needs a readable source or "ed:" prefix: {c[:60]!r}')
            alts = [walk_var(node, v) for v in node.variations[1:]]
            if alts:
                n['v'] = alts
            line.append(n)
            node = main
        return line

    def walk_var(parent, var):
        board = parent.board()
        n = dict(s=board.san(var.move), u=var.move.uci(), f=var.board().fen(), m=board.fullmove_number,
                 t='w' if board.turn else 'b')
        c = var.comment.strip()
        if c:
            n['c'] = ('<span class="dim">[Editor: ' + html.escape(c[3:].strip(), quote=False) + ']</span>') if c.startswith('ed:') \
                else html.escape(verbatim(src, c), quote=False)
        rest = walk(var)
        return [n] + rest

    line = walk(game)
    if not line:
        raise BuildError(f'empty move line from {fen}')
    return line


def _fen(fen):
    b = chess.Board(fen)
    if not b.is_valid():
        raise BuildError(f'invalid position {fen}: {b.status()!r}')
    return b.fen()


def line(fen, pgn, title=None, cap=None, src=None, orient=None, intro=None, expect=None, arrows=None, cites=None):
    """A step-through line. Comments in {braces} must be verbatim from `src` (or start with ed:)."""
    fen = _fen(fen)
    if intro and not intro.startswith('ed:') and src:
        intro = html.escape(verbatim(src, intro), quote=False)
    elif intro:
        intro = '<span class="dim">[Editor: ' + intro[3:].strip() + ']</span>'
    if expect:
        CHECKS.append((f"{_cur['chapter']['id']}: {title}", fen, expect))
    _add(dict(t='line', title=title, cap=cap, src=src, cites=cites, fen=fen, line=_tree(fen, pgn, src),
              orient=orient or ('white' if chess.Board(fen).turn else 'black'), intro=intro, arrows=_arrows(arrows)))


def solve(fen, moves, title=None, cap=None, src=None, prompt=None, explain=None, lead=False, expect=None, alts=None, cites=None, check=True):
    """Find-the-move board. `moves` in SAN, alternating sides, starting with the side to move."""
    fen = _fen(fen)
    b = chess.Board(fen)
    ucis = []
    for san in moves.split():
        mv = b.parse_san(san)
        ucis.append(mv.uci()); b.push(mv)
    if explain and src and not explain.startswith('ed:'):
        explain = html.escape(verbatim(src, explain), quote=False)
    elif explain:
        explain = explain[3:].strip() if explain.startswith('ed:') else explain
    if expect:
        CHECKS.append((f"{_cur['chapter']['id']}: {title}", fen, expect))
    if check:
        CHECKS.append((f"{_cur['chapter']['id']}: {title} [best move]", fen, 'best:' + ucis[1 if lead else 0] + (':lead:' + ucis[0] if lead else '')))
    _add(dict(t='solve', title=title, cap=cap, src=src, cites=cites, fen=fen, moves=ucis, lead=lead, prompt=prompt, explain=explain, alts=alts))


def play(fen=None, side='w', goal='win', title=None, cap=None, task=None, hint=None, hold=None, gen=None, src=None, cites=None):
    """Play the position out against the engine/tablebase. goal: mate | win | draw (for `side`)."""
    b = dict(t='play', title=title, cap=cap, src=src, cites=cites, side=side, goal=goal, task=task, hint=hint, hold=hold)
    if gen:
        b['gen'] = gen
    else:
        b['fen'] = _fen(fen)
        stm = 'w' if chess.Board(b['fen']).turn else 'b'
        want = 'win' if goal in ('win', 'mate') else 'draw'
        CHECKS.append((f"{_cur['chapter']['id']}: {title}", b['fen'], (want if stm == side else {'win': 'loss', 'draw': 'draw'}[want])))
    _add(b)
    return b


def diagram(fen, title=None, cap=None, arrows=None, marks=None, text=None, src=None, orient=None, expect=None, cites=None):
    placement_only = ' ' not in fen
    if not placement_only:
        fen = _fen(fen)
        if expect:
            CHECKS.append((f"{_cur['chapter']['id']}: {title}", fen, expect))
    if text and src and SOURCES[src].get('file') and not text.startswith('ed:'):
        text = '<p>' + html.escape(verbatim(src, text), quote=False) + '</p>'
    elif text and text.startswith('ed:'):
        text = '<p class="dim">[Editor: ' + text[3:].strip() + ']</p>'
    mk = {}
    for m in (marks or '').split():
        mk[m[1:]] = {'G': 'good', 'R': 'bad', 'B': 'hint', 'O': 'mark', 'Y': 'last'}[m[0]]
    _add(dict(t='diagram', title=title, cap=cap, src=src, cites=cites, fen=fen, arrows=_arrows(arrows), marks=mk, text=text,
              orient=orient or 'white'))


# ------------------------------------------------------------------ trainer & sparring
def trainer_group(title):
    TRAINER.append(dict(title=title, items=[]))


def trainer(id, title, fen=None, side='w', goal='win', about='', cites=None, chapter=None, gen=None, hold=None, task=None):
    it = dict(id=id, title=title, side=side, goal=goal, about=about, cites=cites or [], chapter=chapter, hold=hold, task=task)
    if gen:
        it['gen'] = gen
    else:
        it['fen'] = _fen(fen)
        stm = 'w' if chess.Board(it['fen']).turn else 'b'
        want = 'win' if goal in ('win', 'mate') else 'draw'
        CHECKS.append((f'trainer {id}', it['fen'], want if stm == side else {'win': 'loss', 'draw': 'draw'}[want]))
    TRAINER[-1]['items'].append(it)


def spar_group(title, blurb=''):
    SPAR.append(dict(title=title, blurb=blurb, items=[]))


def spar(id, name, you, moves='', tips=None, chapter=None, freq=None, book=None, start=None):
    """moves: SAN sequence that sets the opening up. book: {SAN prefix: bot's SAN reply} for a few extra bot moves."""
    b = chess.Board()
    line_ = []
    for san in moves.split():
        mv = b.parse_san(san); line_.append(b.san(mv)); b.push(mv)
    bk = {}
    for prefix, reply in (book or {}).items():
        bb = chess.Board()
        for san in prefix.split():
            bb.push_san(san)
        bk[' '.join(bb.fen().split(' ')[:4])] = bb.parse_san(reply).uci()
    tip_out = []
    for text, cites in tips or []:
        for c in cites:
            if c not in SOURCES:
                raise BuildError(f'unknown source {c!r}')
        _cur.setdefault('chapter', None)
        saved = _cur['chapter']
        _cur['chapter'] = dict(id='sparring ' + id)
        _check_inline_quotes(text, cites)
        _cur['chapter'] = saved
        tip_out.append(dict(html=text, cites=cites))
    pretty = ''
    bb = chess.Board()
    for i, san in enumerate(line_):
        pretty += (f'{i // 2 + 1}.' if i % 2 == 0 else '') + san + ' '
    SPAR[-1]['items'].append(dict(id=id, name=name, you=you, line=line_, moves=pretty.strip(), tips=tip_out, chapter=chapter, freq=freq, book=bk, start=start))


def write_all(method_html=''):
    data = ROOT / 'data'
    blob = json.dumps([PARTS, TRAINER, SPAR])
    used = {k: v for k, v in SOURCES.items() if v.get('access') == 'data' or json.dumps(k) in blob}
    for v in used.values():
        v.pop('strip', None)
    book = dict(sources=used, parts=PARTS, method=method_html)
    (data / 'book.json').write_text(json.dumps(book, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (data / 'endgames.json').write_text(json.dumps(dict(groups=TRAINER), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (data / 'openings.json').write_text(json.dumps(dict(groups=SPAR), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (data / 'checks.json').write_text(json.dumps(CHECKS, indent=0), encoding='utf-8')
    for w in WARNINGS:
        print('WARNING', w)
    if WARNINGS:
        raise BuildError(f'{len(WARNINGS)} inline quotation(s) could not be verified')
    nch = sum(len(p['chapters']) for p in PARTS)
    nq = sum(1 for p in PARTS for c in p['chapters'] for b in c['blocks'] if b['t'] == 'quote')
    nb = sum(1 for p in PARTS for c in p['chapters'] for b in c['blocks'] if b['t'] in ('line', 'solve', 'play', 'diagram'))
    print(f'book: {len(PARTS)} parts, {nch} chapters, {nq} quotes, {nb} boards; trainer: {sum(len(g["items"]) for g in TRAINER)}; '
          f'sparring: {sum(len(g["items"]) for g in SPAR)}; positions to verify: {len(CHECKS)}')


def fen_after(moves, start=chess.STARTING_FEN):
    """FEN reached after a SAN move sequence (move numbers allowed)."""
    b = chess.Board(start)
    for tok in moves.replace('.', '. ').split():
        if tok.rstrip('.').isdigit() or tok == '...':
            continue
        b.push_san(tok)
    return b.fen()
