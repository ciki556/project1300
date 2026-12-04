#!/usr/bin/env python3
"""Work out, for every move of every opening line, what the move does on the board, and what Stockfish thinks of it.

    python tools/annotate_openings.py path/to/stockfish-19-lite-single.js      (engine runs under node)

Writes data/opening_analysis.json. Nothing here is opinion: the "facts" are read off the position by python-chess
(what the moved piece now attacks or defends, which lines it opens, pins, checks, castling), and the "threat" is
what Stockfish would play if the opponent passed (a null move). Results are cached in tools/.ann_cache.json.
"""
import json, sys
from pathlib import Path
import chess, chess.engine

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'content'))
from c80_lines import LINES, tokens  # noqa: E402

NAME = {chess.PAWN: 'pawn', chess.KNIGHT: 'knight', chess.BISHOP: 'bishop', chess.ROOK: 'rook', chess.QUEEN: 'queen', chess.KING: 'king'}
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}
CENTRE = [chess.D4, chess.E4, chess.D5, chess.E5]
HOME = {chess.WHITE: {chess.B1: chess.KNIGHT, chess.G1: chess.KNIGHT, chess.C1: chess.BISHOP, chess.F1: chess.BISHOP, chess.D1: chess.QUEEN},
        chess.BLACK: {chess.B8: chess.KNIGHT, chess.G8: chess.KNIGHT, chess.C8: chess.BISHOP, chess.F8: chess.BISHOP, chess.D8: chess.QUEEN}}
D_DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
D_ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]

CACHE_PATH = ROOT / 'tools' / '.ann_cache.json'
cache = json.loads(CACHE_PATH.read_text()) if CACHE_PATH.exists() else {}
eng = None


def sq(s):
    return chess.square_name(s)


def piece_at(b, s):
    p = b.piece_at(s)
    return f'{NAME[p.piece_type]} on {sq(s)}'


def join(items):
    items = list(items)
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


def attacked_by(b, color):
    s = chess.SquareSet()
    for f in b.pieces(chess.PAWN, color) | b.pieces(chess.KNIGHT, color) | b.pieces(chess.BISHOP, color) | \
            b.pieces(chess.ROOK, color) | b.pieces(chess.QUEEN, color) | b.pieces(chess.KING, color):
        s |= b.attacks(f)
    return s


def mobility(b, s):
    p = b.piece_at(s)
    return len(b.attacks(s) - chess.SquareSet(b.occupied_co[p.color]))


def castle_path_clear(b, color, side):
    rank = 0 if color == chess.WHITE else 7
    files = [5, 6] if side == 'k' else [1, 2, 3]
    return all(b.piece_at(chess.square(f, rank)) is None for f in files)


def can_castle_right(b, color, side):
    return b.has_kingside_castling_rights(color) if side == 'k' else b.has_queenside_castling_rights(color)


def ray_pins(b, s, color):
    """Relative pins created by the slider on s: an enemy piece with a more valuable enemy piece behind it."""
    p = b.piece_at(s)
    dirs = (D_DIAG if p.piece_type == chess.BISHOP else D_ORTH if p.piece_type == chess.ROOK else D_DIAG + D_ORTH
            if p.piece_type == chess.QUEEN else [])
    out = []
    for df, dr in dirs:
        f, r = chess.square_file(s), chess.square_rank(s)
        seen = []
        while True:
            f += df; r += dr
            if not (0 <= f < 8 and 0 <= r < 8):
                break
            q = b.piece_at(chess.square(f, r))
            if q:
                seen.append((chess.square(f, r), q))
                if len(seen) == 2:
                    break
        if len(seen) == 2:
            (s1, q1), (s2, q2) = seen
            if q1.color != color and q2.color != color and q1.piece_type != chess.KING and VAL[q2.piece_type] > VAL[q1.piece_type] \
                    and q2.piece_type in (chess.QUEEN, chess.ROOK, chess.KING) and VAL[q2.piece_type] > VAL[p.piece_type] - (5 if q2.piece_type == chess.KING else 0):
                out.append((s1, q1, s2, q2))
    return out


def analyse(b, depth):
    key = f'{b.fen()}|{depth}'
    if key not in cache:
        info = eng.analyse(b, chess.engine.Limit(depth=depth))
        s = info['score'].pov(b.turn)
        cache[key] = dict(cp=s.score(mate_score=100000), mate=s.mate(), best=info['pv'][0].uci() if info.get('pv') else None)
    return cache[key]


def facts(b, mv, prev_mv, prev_threat):
    """Plain statements about what `mv` does in position `b` (before the move)."""
    me, opp = b.turn, not b.turn
    p = b.piece_at(mv.from_square)
    a = b.copy(); a.push(mv)
    out = []
    # --- what kind of move
    if b.is_castling(mv):
        side = 'kingside' if chess.square_file(mv.to_square) == 6 else 'queenside'
        rook_to = sq(chess.square(5 if side == 'kingside' else 3, chess.square_rank(mv.to_square)))
        out.append(f'Castles {side}: the king goes to {sq(mv.to_square)}, away from the centre, and the rook comes to {rook_to}.')
    elif b.is_capture(mv):
        cap_sq = mv.to_square if not b.is_en_passant(mv) else chess.square(chess.square_file(mv.to_square), chess.square_rank(mv.from_square))
        captured = b.piece_at(cap_sq)
        if prev_mv is not None and prev_mv.to_square == mv.to_square:
            out.append(f'Recaptures on {sq(mv.to_square)}, taking the {NAME[captured.piece_type]}.')
        else:
            out.append(f'Takes the {NAME[captured.piece_type]} on {sq(cap_sq)} with the {NAME[p.piece_type]}.')
    elif p.piece_type in (chess.KNIGHT, chess.BISHOP) and HOME[me].get(mv.from_square) == p.piece_type:
        out.append(f'Develops the {NAME[p.piece_type]} to {sq(mv.to_square)}.')
    elif p.piece_type == chess.QUEEN and HOME[me].get(mv.from_square) == chess.QUEEN:
        out.append(f'Brings the queen out to {sq(mv.to_square)}.')
    elif p.piece_type == chess.PAWN:
        out.append(f'Pawn to {sq(mv.to_square)}' + (' — a central square.' if mv.to_square in CENTRE else '.'))
    elif p.piece_type == chess.KING:
        out.append(f'King to {sq(mv.to_square)}.')
    else:
        out.append(f'Moves the {NAME[p.piece_type]} from {sq(mv.from_square)} to {sq(mv.to_square)}.')
    if mv.promotion:
        out.append(f'Promotes to a {NAME[mv.promotion]}.')
    # --- check / mate
    if a.is_checkmate():
        out.append('Checkmate.')
        return out, a
    if a.is_check():
        out.append('Double check: the king has to move.' if len(a.checkers()) > 1 else 'Gives check.')
    # --- new attacks on enemy pieces
    before_att, after_att = attacked_by(b, me), attacked_by(a, me)
    targets, extra = [], []
    for s in sorted(after_att & chess.SquareSet(a.occupied_co[opp]), key=lambda x: -VAL[a.piece_at(x).piece_type]):
        q = a.piece_at(s)
        if q.piece_type == chess.KING:
            continue
        n_before = len(b.attackers(me, s)) if b.piece_at(s) == q else 0
        n_after, n_def = len(a.attackers(me, s)), len(a.attackers(opp, s))
        if n_after <= n_before:
            continue
        cheapest = min(VAL[a.piece_at(x).piece_type] for x in a.attackers(me, s))
        if n_before == 0:
            if q.piece_type == chess.PAWN and n_def and s not in CENTRE:
                continue
            note = ' (undefended)' if not n_def else ' (with a less valuable piece)' if cheapest < VAL[q.piece_type] else ''
            targets.append(f'the {NAME[q.piece_type]} on {sq(s)}{note}')
        elif n_after > n_def:
            extra.append(f'Adds an attacker on the {NAME[q.piece_type]} on {sq(s)}: attacked {n_after} times, defended {n_def}.')
    if targets:
        out.append('Attacks ' + join(targets[:3]) + '.')
    out.extend(extra[:2])
    # --- own pieces that were short of defenders and are now defended by the moved piece
    defs = []
    for s in chess.SquareSet(a.occupied_co[me]):
        q = a.piece_at(s)
        if q.piece_type == chess.KING or s == mv.to_square:
            continue
        n_att = len(a.attackers(opp, s))
        if not n_att or mv.to_square not in a.attackers(me, s):
            continue
        before_def = len(b.attackers(me, s)) if b.piece_at(s) == q else 0
        if before_def < n_att <= len(a.attackers(me, s)):
            defs.append(f'the {NAME[q.piece_type]} on {sq(s)}')
    if defs:
        out.append('Defends ' + join(defs[:3]) + '.')
    # --- pins
    pins = []
    for s in chess.SquareSet(a.occupied_co[opp]):
        if a.is_pinned(opp, s) and not b.is_pinned(opp, s) and a.piece_at(s).piece_type not in (chess.KING, chess.PAWN):
            pins.append(f'Pins the {NAME[a.piece_at(s).piece_type]} on {sq(s)} to the king.')
    if p.piece_type in (chess.BISHOP, chess.ROOK, chess.QUEEN) and not b.is_castling(mv):
        for s1, q1, s2, q2 in ray_pins(a, mv.to_square, me):
            if q2.piece_type != chess.KING and q1.piece_type != chess.PAWN:
                pins.append(f'Pins the {NAME[q1.piece_type]} on {sq(s1)} against the {NAME[q2.piece_type]} on {sq(s2)}.')
    out.extend(pins[:2])
    # --- lines opened / blocked for own bishops and queen
    for s in (b.pieces(chess.BISHOP, me) | b.pieces(chess.QUEEN, me)):
        if s == mv.from_square or a.piece_at(s) is None:
            continue
        m0, m1 = mobility(b, s), mobility(a, s)
        what = 'queen' if b.piece_at(s).piece_type == chess.QUEEN else 'bishop'
        if m1 - m0 >= 2 and m0 <= 3:
            out.append(f'Opens a line for the {what} on {sq(s)}.')
        elif what == 'bishop' and m0 - m1 >= 3 and m1 <= 1:
            out.append(f'Shuts in the {what} on {sq(s)}.')
    # --- central control
    newc = [sq(s) for s in CENTRE if s in after_att and s not in before_att and a.piece_at(s) is None]
    if newc and not b.is_castling(mv):
        out.append('Adds control of ' + join(newc) + '.')
    # --- castling becomes possible
    if not b.is_castling(mv) and p.piece_type != chess.KING:
        for side, word in (('k', 'kingside'), ('q', 'queenside')):
            if can_castle_right(a, me, side) and castle_path_clear(a, me, side) and not castle_path_clear(b, me, side):
                out.append(f'Clears the way to castle {word}.')
    # --- the previous threat: answered or not
    if prev_threat:
        t = chess.Move.from_uci(prev_threat['uci'])
        if t in a.legal_moves:
            base = analyse(a, 12)['cp']
            c = a.copy(); c.push(t)
            after_t = -analyse(c, 12)['cp']
            if after_t - base < 80:
                out.append(f'Meets the threat of {prev_threat["san"]}.')
        else:
            out.append(f'Meets the threat of {prev_threat["san"]}.')
    return out, a


def threat(a, mover):
    """What the side that just moved would play if it could move again at once (null move)."""
    if a.is_check() or a.is_game_over():
        return None
    base = -analyse(a, 13)['cp']            # mover's point of view, opponent to move
    n = a.copy()
    n.push(chess.Move.null())
    n.ep_square = None
    if not n.is_valid():
        return None
    r = analyse(n, 11)
    if r['best'] is None:
        return None
    gain = r['cp'] - base
    mv = chess.Move.from_uci(r['best'])
    if gain >= 120 and (n.is_capture(mv) or n.gives_check(mv)):
        what = 'mate' if r['mate'] is not None and r['mate'] > 0 else 'material'
        return dict(san=n.san(mv), uci=r['best'], gain=gain, kind=what)
    return None


def annotate(seq, trap):
    b = chess.Board()
    plies, prev_mv, prev_thr = [], None, None
    for k, san in enumerate(seq):
        mv = b.parse_san(san)
        before = analyse(b, 15)
        fs, a = facts(b, mv, prev_mv, prev_thr)
        if a.is_checkmate():
            after_cp, loss = 100000, 0
        elif a.is_game_over():
            after_cp = 0; loss = max(0, before['cp'])
        else:
            after_cp = -analyse(a, 15)['cp']
            loss = before['cp'] - after_cp
        thr = threat(a, b.turn)
        best_san = b.san(chess.Move.from_uci(before['best'])) if before['best'] else None
        mark = ''
        if mv.uci() != before['best']:
            if loss >= 300: mark = '??'
            elif loss >= 150: mark = '?'
            elif trap and loss >= 80: mark = '?!'
        white_eval = after_cp if b.turn == chess.WHITE else -after_cp
        e = analyse(a, 15) if not a.is_game_over() else None
        plies.append(dict(san=san, uci=mv.uci(), fen=a.fen(), facts=fs,
                          threat=(f'Threatens {thr["san"]}' + (' with mate.' if thr['kind'] == 'mate' else '.')) if thr else None,
                          eval=None if e is None else (dict(mate=e['mate'] * (1 if a.turn == chess.WHITE else -1)) if e['mate'] is not None
                                                        else dict(cp=white_eval)),
                          mark=mark, best=best_san if mark else None, loss=int(loss)))
        if thr and not fs[-1].startswith('Checkmate'):
            pass
        prev_mv, prev_thr = mv, thr
        b = a
    return plies


def main():
    global eng
    eng = chess.engine.SimpleEngine.popen_uci(['node', sys.argv[1]])
    out = {}
    try:
        for L in LINES:
            main_seq = tokens(L['moves'])
            entry = dict(main=annotate(main_seq, L.get('trap')), vars=[])
            for after, v in L.get('vars', []):
                full = main_seq[:after] + tokens(v)
                entry['vars'].append(dict(after=after, plies=annotate(full, True)[after:]))
            out[L['id']] = entry
            CACHE_PATH.write_text(json.dumps(cache))
            marks = [f"{p['san']}{p['mark']}" for p in entry['main'] if p['mark']]
            print(f"{L['id']:24s} {len(entry['main'])} plies  marks: {' '.join(marks) or '-'}", flush=True)
    finally:
        CACHE_PATH.write_text(json.dumps(cache))
        eng.quit()
    (ROOT / 'data' / 'opening_analysis.json').write_text(json.dumps(out, separators=(',', ':')), encoding='utf-8')
    print('wrote data/opening_analysis.json')


if __name__ == '__main__':
    main()
