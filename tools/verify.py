#!/usr/bin/env python3
"""Check every position the book makes a claim about (data/checks.json, written by build_book.py).

    python tools/verify.py path/to/stockfish-19-lite-single.js      (engine runs under node)

  win / draw / loss  -> result for the side to move: Lichess tablebase when <= 7 pieces, else Stockfish
  best:<uci>         -> Stockfish must agree that this is the best move (or at least a winning one)
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path
import chess, chess.engine

ROOT = Path(__file__).resolve().parent.parent
checks = json.loads((ROOT / 'data' / 'checks.json').read_text())
cache_path = ROOT / 'tools' / '.tb_cache.json'
cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
eng = chess.engine.SimpleEngine.popen_uci(['node', sys.argv[1]]) if len(sys.argv) > 1 else None


def tablebase(fen):
    if fen not in cache:
        url = 'https://tablebase.lichess.ovh/standard?fen=' + urllib.parse.quote(fen)
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'project1300-study-site/1.0'}), timeout=30) as r:
                    cache[fen] = json.load(r)['category']
                break
            except Exception:
                time.sleep(3 * (attempt + 1))
        else:
            return None
        time.sleep(0.25)
    c = cache[fen]
    return 'win' if 'win' in c else 'loss' if 'loss' in c else 'draw' if c == 'draw' else None


def engine_verdict(board, depth=22):
    s = eng.analyse(board, chess.engine.Limit(depth=depth))['score'].relative.score(mate_score=100000)
    return ('win' if s >= 200 else 'loss' if s <= -200 else 'draw'), s


bad = 0
for label, fen, expect in checks:
    b = chess.Board(fen)
    if expect.startswith('best:'):
        parts = expect.split(':')
        want = parts[1]
        if 'lead' in parts:
            b.push_uci(parts[3])
        if not eng:
            continue
        info = eng.analyse(b, chess.engine.Limit(depth=18), multipv=3)
        best = info[0]['pv'][0].uci()
        scores = {i['pv'][0].uci(): i['score'].relative.score(mate_score=100000) for i in info}
        if best == want:
            print(f'ok    {label}: {want} is the engine\'s first choice')
        elif want in scores and scores[want] >= 150 and scores[best] - scores[want] < 150:
            print(f'ok~   {label}: {want} wins too (engine prefers {best}: {scores[best]} v {scores[want]})')
        else:
            bad += 1
            print(f'FAIL  {label}: engine plays {best} ({scores.get(best)}), book move {want} scores {scores.get(want, "not in top 3")}  [{b.fen()}]')
        continue
    got, how = None, ''
    if len(b.piece_map()) <= 7:
        got, how = tablebase(fen), 'tablebase'
    if got is None and eng:
        got, s = engine_verdict(b)
        how = f'stockfish {s:+d}'
    if got is None:
        print(f'skip  {label}'); continue
    if got == expect:
        print(f'ok    {label}: {expect} ({how})')
    else:
        bad += 1
        print(f'FAIL  {label}: expected {expect}, got {got} ({how})  [{fen}]')
cache_path.write_text(json.dumps(cache))
if eng:
    eng.quit()
print(f'\n{len(checks)} checks, {bad} failed')
sys.exit(1 if bad else 0)
