#!/usr/bin/env python3
"""Build data/puzzles.json and data/safety.json from a stratified sample of the Lichess puzzle
database (https://database.lichess.org/#puzzles, CC0).

    python tools/build_puzzles.py sample.json [path/to/stockfish.js]

sample.json is produced by tools/filter_puzzles.py from lichess_db_puzzle.csv.zst.
Every puzzle line is replayed with python-chess; the "safe alternative" for the Safe-or-blunder
drill is chosen by Stockfish.  Needs: pip install chess  (+ node and the stockfish npm package for safety.json)
"""
import json, os, random, sys
import chess, chess.engine

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sample = json.load(open(sys.argv[1]))
ENGINE = sys.argv[2] if len(sys.argv) > 2 else None
random.seed(1300)

GROUPS = [
    ('Stop hanging pieces', 'The most common way games are decided below 1300.', ['hanging', 'trapped', 'defensive']),
    ('Checkmates', 'Patterns to recognise on sight.', ['mate1', 'mate2', 'mate3', 'backrank', 'smothered']),
    ('Tactical motifs', 'One idea per set.', ['fork', 'pin', 'skewer', 'discovered', 'doublecheck', 'removedefender', 'deflection', 'intermezzo']),
    ('Attacking the king', 'When the king is short of defenders.', ['f2f7', 'exposedking', 'sacrifice']),
    ('Endgames', 'Few pieces, exact moves.', ['pawnend', 'rookend', 'queenend', 'bishopend', 'knightend', 'promotion', 'zugzwang']),
    ('Calculation', 'Longer lines. Solve to the end before touching a piece; then try them blind.', ['long', 'verylong', 'quiet']),
]
CATS = {
    'hanging': ('Hanging piece', 'A piece is undefended or under-defended. Take it.'),
    'trapped': ('Trapped piece', 'A piece has no safe square. Win it.'),
    'defensive': ('Defensive move', 'Find the precise move that avoids losing material.'),
    'mate1': ('Mate in 1', 'One move ends the game.'),
    'mate2': ('Mate in 2', 'Force mate in two moves.'),
    'mate3': ('Mate in 3', 'Force mate in three moves.'),
    'backrank': ('Back-rank mate', 'The king is boxed in by its own pawns.'),
    'smothered': ('Smothered mate', 'A knight mates a king hemmed in by its own pieces.'),
    'fork': ('Fork', 'One piece attacks two things at once.'),
    'pin': ('Pin', 'A piece cannot move without exposing something more valuable.'),
    'skewer': ('Skewer', 'A valuable piece is attacked and must move, exposing the one behind.'),
    'discovered': ('Discovered attack', 'Moving one piece opens a line for another.'),
    'doublecheck': ('Double check', 'Two pieces give check at once; the king must move.'),
    'removedefender': ('Capture the defender', 'Remove the piece that holds the position together.'),
    'deflection': ('Deflection', 'Drag a defender away from its duty.'),
    'intermezzo': ('In-between move', 'Before the expected recapture, a stronger move first.'),
    'f2f7': ('Attacking f2 / f7', 'The weakest square next to the uncastled king.'),
    'exposedking': ('Exposed king', 'Few defenders around the king.'),
    'sacrifice': ('Sacrifice', 'Give up material for something bigger.'),
    'pawnend': ('Pawn endgames', 'Only kings and pawns.'),
    'rookend': ('Rook endgames', 'Only rooks and pawns.'),
    'queenend': ('Queen endgames', 'Only queens and pawns.'),
    'bishopend': ('Bishop endgames', 'Only bishops and pawns.'),
    'knightend': ('Knight endgames', 'Only knights and pawns.'),
    'promotion': ('Promotion', 'Get a pawn to the last rank.'),
    'zugzwang': ('Zugzwang', 'Every move the opponent has makes things worse.'),
    'long': ('Three moves deep', 'Solutions that are three of your moves long.'),
    'verylong': ('Four moves or more', 'Long forced lines.'),
    'quiet': ('Quiet move', 'The key move is neither a check nor a capture.'),
}
PER_BAND = [25, 25, 25, 25, 25, 25, 12]


def legal(fen, moves):
    b = chess.Board(fen)
    try:
        for u in moves.split():
            b.push_uci(u)
    except ValueError:
        return False
    return True


puzzles, seen = {}, set()
for cat in CATS:
    out = []
    for band in range(7):
        recs = sample['cats'].get(f'{cat}|{band}', [])
        random.shuffle(recs)
        k = 0
        for pid, fen, moves, rating, themes, otags, url in recs:
            if k >= PER_BAND[band]:
                break
            if not legal(fen, moves):
                continue
            out.append([pid, fen, moves, rating, themes])
            k += 1
    out.sort(key=lambda p: p[3])
    puzzles[cat] = out
    print(f'{cat:16s} {len(out)}')

data = dict(source='Lichess puzzle database, CC0 — https://database.lichess.org/#puzzles',
            groups=[dict(title=t, blurb=b, cats=c) for t, b, c in GROUPS],
            cats={k: dict(name=n, desc=d) for k, (n, d) in CATS.items()}, puzzles=puzzles)
json.dump(data, open(os.path.join(ROOT, 'data', 'puzzles.json'), 'w'), separators=(',', ':'))
print('puzzles.json:', sum(len(v) for v in puzzles.values()))

if ENGINE:
    eng = chess.engine.SimpleEngine.popen_uci(['node', ENGINE])
    items, used = [], set()
    pool = [p for c in ('hanging', 'fork', 'mate1', 'mate2', 'backrank', 'pin', 'skewer', 'discovered', 'trapped') for p in puzzles[c] if p[3] <= 1450]
    random.shuffle(pool)
    for pid, fen, moves, rating, themes in pool:
        if len(items) >= 260:
            break
        if pid in used:
            continue
        used.add(pid)
        b = chess.Board(fen)
        ms = moves.split()
        blunder = chess.Move.from_uci(ms[0])
        info = eng.analyse(b, chess.engine.Limit(depth=14), multipv=2)
        best = info[0]['pv'][0]
        if best == blunder:
            continue                                   # the game move was not really the mistake
        s_best = info[0]['score'].relative.score(mate_score=10000)
        b2 = b.copy(); b2.push(blunder)
        s_bl = -eng.analyse(b2, chess.engine.Limit(depth=14))['score'].relative.score(mate_score=10000)
        if s_best - s_bl < 250 or abs(s_best) > 500:   # must be a clear, game-changing error from a normal position
            continue
        items.append([fen, ms[0], best.uci(), ' '.join(ms[1:]), rating, pid])
    eng.quit()
    json.dump(dict(source=data['source'], items=items), open(os.path.join(ROOT, 'data', 'safety.json'), 'w'), separators=(',', ':'))
    print('safety.json:', len(items))
