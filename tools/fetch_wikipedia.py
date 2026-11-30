#!/usr/bin/env python3
"""Download plain-text copies of the Wikipedia articles the book quotes, pinned to a revision.

    python tools/fetch_wikipedia.py            # fetch any article in TITLES that is missing
    python tools/fetch_wikipedia.py --refresh  # re-download everything (quotes may then need re-anchoring)

Text is CC BY-SA 4.0; sources/wikipedia/index.json records the revision id and date of every copy.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'sources' / 'wikipedia'
UA = {'User-Agent': 'project1300-study-site/1.0 (local chess study book)'}
TITLES = """Chess endgame|King and pawn versus king endgame|Opposition (chess)|Key square|Lucena position|Philidor position
Rook and pawn versus rook endgame|Tarrasch rule|Wrong rook pawn|Wrong bishop|Opposite-colored bishops endgame|Checkmate
Queen versus pawn endgame|Triangulation (chess)|Zugzwang|Stalemate|Passed pawn|Outside passed pawn|Chess piece relative value
Chess strategy|Chess tactic|Fork (chess)|Pin (chess)|Skewer (chess)|Discovered attack|Back-rank checkmate|Zwischenzug
Overloading (chess)|Deflection (chess)|Decoy (chess)|Undermining (chess)|Desperado (chess)|Blunder (chess)|Kotov syndrome
Candidate move|Tempo (chess)|Initiative (chess)|Open file|Half-open file|Battery (chess)|Outpost (chess)|Bad bishop
The exchange (chess)|Exchange (chess)|Compensation (chess)|Isolated pawn|Doubled pawns|Backward pawn|Pawn structure|Hole (chess)
Greek gift sacrifice|Checkmate pattern|Sacrifice (chess)|Pawn storm|Castling|Luft|Prophylaxis (chess)|Wilhelm Steinitz
Chess opening|Chess middlegame|Scholar's mate|Danvers Opening|Italian Game|Fried Liver Attack|Two Knights Defense
Giuoco Piano|Four Knights Game|Ruy Lopez|King's Gambit|Vienna Game|Philidor Defence|Petrov's Defence|Scandinavian Defense
Sicilian Defence|French Defence|Caro–Kann Defence|Pirc Defence|Modern Defense|London System|Queen's Gambit|Queen's Pawn Game
Légal Trap|Elephant Trap|Englund Gambit|Blackburne Shilling Gambit|Blindfold chess|Chess annotation symbols|Fast chess
Time control|Smothered mate|Rule of the square|Minority attack|Development (chess)|Fianchetto|Connected pawns|Rook (chess)
Knight (chess)|Bishop (chess)|King (chess)|Queen (chess)|Pawn (chess)|Glossary of chess|Swindle (chess)|Fortress (chess)
Think Like a Grandmaster|Dan Heisman|Jeremy Silman|José Raúl Capablanca|Edward Lasker|John Nunn|Alexander Kotov
Chess endgame literature|My System|Aron Nimzowitsch|Siegbert Tarrasch|Emanuel Lasker|Deliberate practice|Mikhail Botvinnik
Chunking (psychology)|Adriaan de Groot|Chess engine|Elo rating system|Bishop's Opening|Scotch Game|Alekhine's Defence
Opera Game|Lichess|Endgame tablebase|Damiano Defence|Centre Game|Danish Gambit|Three Knights Opening|Draw (chess)
Fifty-move rule|Threefold repetition|Promotion (chess)|Chess title|School of chess|Hypermodernism (chess)|X-ray (chess)
Windmill (chess)|Interference (chess)|Double check|Rook lift|Pawn break|Space (chess)|King safety|Counterattack""".replace('\n', '|').split('|')


def slug(t):
    return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')


def api(params, tries=5):
    url = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(params)
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            time.sleep(20 * (attempt + 1))      # be polite: back off when rate-limited


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    idx_path = OUT / 'index.json'
    index = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    refresh = '--refresh' in sys.argv
    for title in TITLES:
        title = title.strip()
        s = slug(title)
        if not refresh and s in index and (OUT / f'{s}.txt').exists():
            continue
        try:
            j = api(dict(action='query', format='json', redirects=1, titles=title, prop='extracts|revisions|info',
                         explaintext=1, exsectionformat='wiki', rvprop='ids|timestamp', inprop='url'))
            page = next(iter(j['query']['pages'].values()))
            if 'extract' not in page:
                print('MISSING', title); continue
            (OUT / f'{s}.txt').write_text(page['extract'], encoding='utf-8')
            rev = page['revisions'][0]
            index[s] = dict(title=page['title'], revid=rev['revid'], timestamp=rev['timestamp'],
                            url=f"https://en.wikipedia.org/w/index.php?title={urllib.parse.quote(page['title'].replace(' ', '_'))}&oldid={rev['revid']}",
                            chars=len(page['extract']))
            print('ok', page['title'], len(page['extract']), flush=True)
            idx_path.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding='utf-8')
        except Exception as e:
            print('ERR', title, e)
        time.sleep(1.5)
    idx_path.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding='utf-8')
    print(len(index), 'articles in', OUT)


if __name__ == '__main__':
    main()
