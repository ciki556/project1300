#!/usr/bin/env python3
"""Build data/profile.json from a chess.com player's public games.

    python tools/build_profile.py ciki_3            # fetch from api.chess.com
    python tools/build_profile.py ciki_3 cache_dir  # reuse monthly JSON files saved in cache_dir

Needs: pip install chess
"""
import collections, datetime, glob, io, json, os, re, sys, urllib.request
import chess, chess.pgn

USER = (sys.argv[1] if len(sys.argv) > 1 else 'ciki_3').lower()
CACHE = sys.argv[2] if len(sys.argv) > 2 else None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'project1300-study-site/1.0'}
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


def load_games():
    if CACHE:
        games = []
        for f in sorted(glob.glob(os.path.join(CACHE, '20*.json'))):
            games += json.load(open(f))['games']
        return games, None
    base = f'https://api.chess.com/pub/player/{USER}'
    games = []
    for url in get(base + '/games/archives')['archives']:
        games += get(url)['games']
    return games, get(base + '/stats')


def mat(b, color):
    return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color == color and p.piece_type != chess.KING)


def family(g):
    m = re.search(r'openings/([^"\s]+)', g.get('eco') or g.get('pgn', ''))
    if not m:
        return 'Unknown'
    name = re.sub(r'-\d.*$', '', m.group(1))
    return ' '.join(name.split('-')[:3]).replace('Kings Pawn Opening', "King's Pawn").replace('Queens Pawn Opening', "Queen's Pawn")


games, stats = load_games()
rows = []
for g in games:
    if g.get('rules') != 'chess' or not g.get('pgn') or g['time_class'] not in ('rapid', 'blitz'):
        continue
    white = g['white']['username'].lower() == USER
    my, opp = (g['white'], g['black']) if white else (g['black'], g['white'])
    game = chess.pgn.read_game(io.StringIO(g['pgn']))
    b = game.board()
    me = chess.WHITE if white else chess.BLACK
    best_lead, n, myclk, sans = 0, 0, None, []
    endgame = False
    for node in game.mainline():
        sans.append(b.san(node.move))
        b.push(node.move)
        n += 1
        if b.turn == me:
            best_lead = max(best_lead, mat(b, me) - mat(b, not me))
        else:
            c = node.clock()
            if c is not None:
                myclk = c
        if sum(1 for p in b.piece_map().values() if p.piece_type not in (chess.KING, chess.PAWN)) <= 4:
            endgame = True
    res = 'win' if my['result'] == 'win' else 'loss' if opp['result'] == 'win' else 'draw'
    tc = str(g['time_control'])
    rows.append(dict(tc=g['time_class'], base=int(tc.split('+')[0]) if '/' not in tc else None, white=white, res=res,
                     how=my['result'] if res != 'win' else opp['result'], lead=best_lead, endgame=endgame, plies=n,
                     clk=myclk, final=mat(b, me) - mat(b, not me), end=g['end_time'], fam=family(g), sans=sans[:12],
                     rating=my['rating']))

rapid = [r for r in rows if r['tc'] == 'rapid']
L = [r for r in rapid if r['res'] == 'loss']
D = [r for r in rapid if r['res'] == 'draw']
quick = [r for r in L if r['how'] in ('checkmated', 'resigned') and r['clk'] is not None and r['base']]
share = sorted(r['clk'] / r['base'] for r in quick)


def table(rs, n=8):
    grp = collections.defaultdict(list)
    for r in rs:
        grp[r['fam']].append(r)
    out = []
    for fam, v in sorted(grp.items(), key=lambda kv: -len(kv[1]))[:n]:
        out.append(dict(name=fam, n=len(v), w=sum(x['res'] == 'win' for x in v), l=sum(x['res'] == 'loss' for x in v),
                        d=sum(x['res'] == 'draw' for x in v)))
    return out


def first(rs, plies, n=6):
    c = collections.Counter(' '.join(r['sans'][:plies]) for r in rs if len(r['sans']) >= plies)
    out = []
    for line, k in c.most_common(n):
        v = [r for r in rs if ' '.join(r['sans'][:plies]) == line]
        out.append(dict(line=line, n=k, w=sum(x['res'] == 'win' for x in v), l=sum(x['res'] == 'loss' for x in v)))
    return out


W_ = [r for r in rows if r['white']]


def rec(rs):
    return dict(n=len(rs), w=sum(r['res'] == 'win' for r in rs), l=sum(r['res'] == 'loss' for r in rs))


def starts(rs, *seq):
    seq = list(seq)
    return [r for r in rs if r['sans'][:len(seq)] == seq]


Bl = [r for r in rows if not r['white']]
d4g = starts(Bl, 'd4')
d6g6 = starts(W_, 'e4', 'd6') + starts(W_, 'e4', 'g6')
OPS = dict(
    games=len(rows), black=len(Bl), white=len(W_),
    black_e4=len(starts(Bl, 'e4')), black_d4=rec(d4g),
    d4_nc6=sum('Nc6' in r['sans'][1:6:2] for r in d4g), d4_c5=sum('c5' in r['sans'][1:10:2] for r in d4g),
    white_e4=len(starts(W_, 'e4')),
    vs_d6g6=rec(d6g6), d6g6_nf3=sum(r['sans'][2:3] == ['Nf3'] for r in d6g6),
    philidor=rec(starts(W_, 'e4', 'e5', 'Nf3', 'd6')), petrov=rec(starts(W_, 'e4', 'e5', 'Nf3', 'Nf6')),
    scandi=rec(starts(W_, 'e4', 'd5')), scandi_exd5=rec(starts(W_, 'e4', 'd5', 'exd5')), scandi_nc3=rec(starts(W_, 'e4', 'd5', 'Nc3')),
    sicilian=rec(starts(W_, 'e4', 'c5')), french=rec(starts(W_, 'e4', 'e6')),
    qh5=rec(starts(Bl, 'e4', 'e5', 'Qh5')), kg=rec(starts(Bl, 'e4', 'e5', 'f4')),
    kg_d6=len(starts(Bl, 'e4', 'e5', 'f4', 'd6')), kg_nc6=len(starts(Bl, 'e4', 'e5', 'f4', 'Nc6')),
    italian=rec(starts(Bl, 'e4', 'e5', 'Nf3', 'Nc6', 'Bc4')), ruy=rec(starts(Bl, 'e4', 'e5', 'Nf3', 'Nc6', 'Bb5')),
    vienna=len(starts(Bl, 'e4', 'e5', 'Nc3')), bishops=len(starts(Bl, 'e4', 'e5', 'Bc4')),
    knights_black=sum('Knights' in r['fam'] for r in Bl), knights_white=sum('Knights' in r['fam'] for r in W_),
)
B_ = [r for r in rows if not r['white']]
last = max(rows, key=lambda r: r['end']) if rows else None
# your record in each opening of the Openings part (patterns in content/c80_lines.py; '*' = any move)
sys.path.insert(0, os.path.join(ROOT, 'content'))
from c80_lines import OPENINGS as _OPS  # noqa: E402


def _match(r, pat):
    toks = pat.split()
    return len(r['sans']) >= len(toks) and all(t == '*' or t == s for t, s in zip(toks, r['sans']))


BY_OPENING = {}
for _o in _OPS:
    hit = [r for r in rows if any(_match(r, p) for p in _o.get('games', []))]
    BY_OPENING[_o['id']] = dict(w=rec([r for r in hit if r['white']]), b=rec([r for r in hit if not r['white']]),
                                d=sum(r['res'] == 'draw' for r in hit), n=len(hit))

profile = dict(
    user=USER,
    asOf=datetime.date.today().isoformat(),
    rapid=(stats or {}).get('chess_rapid', {}).get('last', {}).get('rating') or (max(rapid, key=lambda r: r['end'])['rating'] if rapid else None),
    counts=dict(all=len(rows), rapid=len(rapid), w=sum(r['res'] == 'win' for r in rapid), l=len(L), d=len(D)),
    facts=dict(
        clockMedianLeft=round(100 * share[len(share) // 2]) if share else None,
        lossesWithHalfClock=sum(s > 0.5 for s in share), lossesTimed=len(share),
        lossesUnder25=sum(r['plies'] < 50 for r in L), losses=len(L),
        blownLeads=sum(r['lead'] >= 3 for r in L),
        stalemates=sum(r['how'] == 'stalemate' for r in D), insufficient=sum(r['how'] == 'insufficient' for r in D),
        drawsWhileAhead=sum(r['final'] >= 5 for r in D), draws=len(D),
        mated=sum(r['how'] == 'checkmated' for r in L), endgameDrawsAhead=sum(r['final'] >= 5 for r in D), resigned=sum(r['how'] == 'resigned' for r in L), flagged=sum(r['how'] == 'timeout' for r in L),
        endgames=sum(r['endgame'] for r in rapid), endgameW=sum(r['endgame'] and r['res'] == 'win' for r in rapid),
        endgameL=sum(r['endgame'] and r['res'] == 'loss' for r in rapid), endgameD=sum(r['endgame'] and r['res'] == 'draw' for r in rapid),
    ),
    openings=OPS,
    byOpening=BY_OPENING,
    asWhite=dict(n=len(W_), replies=first(W_, 2), lines=first(W_, 4, 8), families=table(W_)),
    asBlack=dict(n=len(B_), firstMoves=first(B_, 1), lines=first(B_, 5, 10), families=table(B_)),
)
out = os.path.join(ROOT, 'data', 'profile.json')
json.dump(profile, open(out, 'w'), indent=1)
print('wrote', out, '-', len(rows), 'rapid/blitz games,', len(rapid), 'rapid')
