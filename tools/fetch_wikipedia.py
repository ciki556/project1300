#!/usr/bin/env python3
"""Download plain-text copies of the Wikipedia articles the book quotes, with the revision id of each.

    python tools/fetch_wikipedia.py            # fetch any article in TITLES that is missing
    python tools/fetch_wikipedia.py --refresh  # re-download everything (quotes may then need re-anchoring)

Text is CC BY-SA 4.0; sources/wikipedia/index.json records the revision id and date of every copy.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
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

EXTRA = ['Time trouble', 'Savielly Tartakower', 'Spaced repetition', 'Testing effect', 'Michael de la Maza', 'Bobby Fischer Teaches Chess',
         'Cecil Purdy', 'Benjamin Blumenfeld', 'Double attack', 'Trapped piece', 'Richard Réti', 'Paul Morphy', 'Vladimir Vuković', 'Chess.com']

FIRST = ['Glossary of chess', 'Time trouble', 'Alexander Kotov', 'Adriaan de Groot', 'Savielly Tartakower', 'Chess opening', 'Chess strategy',
         'Wilhelm Steinitz', 'Initiative (chess)', 'Tempo (chess)', 'Development (chess)', 'Fast chess', 'Time control', 'Dan Heisman',
         'Think Like a Grandmaster', 'Open file', 'Chess middlegame', 'Zwischenzug', 'Skewer (chess)', 'Discovered attack']


def slug(t):
    return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')


SKIP_TAGS = {'figure', 'style', 'script', 'sup', 'link', 'meta', 'img', 'math', 'audio', 'video'}
SKIP_CLASS = re.compile(r'\b(mw-editsection|reflist|references|mw-references-wrap|navbox|hatnote|shortdescription|thumb|noprint|metadata|sistersitebox|refbegin|infobox|mw-empty-elt|gallery|side-box|ambox)\b')
BLOCK = {'p', 'li', 'dd', 'dt', 'blockquote', 'h2', 'h3', 'h4', 'h5', 'tr', 'caption'}
VOID = {'br', 'hr', 'img', 'link', 'meta', 'input', 'wbr', 'source', 'track', 'area', 'col', 'base', 'embed', 'param'}


class Text(HTMLParser):
    """Rendered article HTML -> plain paragraphs. Tables, figures, footnote markers and navigation are dropped;
    nothing is added or reworded."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.buf, self.skip, self.stack = [], [], 0, []

    def flush(self, tag=None):
        text = re.sub(r'\s+', ' ', ''.join(self.buf)).strip()
        self.buf = []
        if not text:
            return
        if tag in ('h2', 'h3', 'h4', 'h5'):
            eq = '=' * int(tag[1])
            text = f'{eq} {text} {eq}'
        self.out.append(text)

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            if tag == 'br' and not self.skip:
                self.buf.append(' ')
            return
        cls = dict(attrs).get('class') or ''
        if tag == 'table' and 'wikitable' not in cls:
            self.stack.append((tag, True)); self.skip += 1
            return
        if tag in ('td', 'th') and not self.skip:
            self.buf.append(' | ')
        skip = tag in SKIP_TAGS or bool(SKIP_CLASS.search(cls)) or dict(attrs).get('role') in ('note', 'navigation')
        self.stack.append((tag, skip))
        if skip:
            self.skip += 1
        elif tag in BLOCK and not self.skip:
            self.flush()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            t, skip = self.stack.pop()
            if skip:
                self.skip -= 1
            if t == tag:
                break
        if tag in BLOCK and not self.skip:
            self.flush(tag)

    def handle_data(self, data):
        if not self.skip:
            self.buf.append(data)


def fetch(title, tries=4):
    """Rendered HTML of the current revision from Wikipedia's REST endpoint; the ETag carries the revision id."""
    url = 'https://en.wikipedia.org/api/rest_v1/page/html/' + urllib.parse.quote(title.replace(' ', '_'), safe='')
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                etag = r.headers.get('ETag', '')
                last = r.headers.get('Last-Modified', '')
                m = re.search(r'(\d{6,})', etag)
                return r.read().decode('utf-8'), (m.group(1) if m else ''), last
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            time.sleep(max(int(e.headers.get('Retry-After') or 0), 8 * (attempt + 1)))      # be polite: back off when rate-limited


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    idx_path = OUT / 'index.json'
    index = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    refresh = '--refresh' in sys.argv
    only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None     # --only "Title one" "Title two": re-download just these
    for title in (only or FIRST + TITLES + EXTRA):
        title = title.strip()
        s = slug(title)
        have_text = (OUT / f'{s}.txt').exists()
        if not refresh and not only and s in index and have_text and index[s].get('revid') not in (None, '', '(pending)'):
            continue
        if only:
            have_text = False
        try:
            html_, revid, last = fetch(title)
            if not have_text or refresh:
                p = Text(); p.feed(html_); p.flush()
                body = '\n\n'.join(p.out)
                body = body.split('\n\n== References ==')[0].split('\n\n== See also ==')[0]
                (OUT / f'{s}.txt').write_text(body, encoding='utf-8')
            m = re.search(r'<title>(.*?)</title>', html_)
            real = re.sub(r'<[^>]+>', '', m.group(1)) if m else title
            index[s] = dict(title=real, revid=int(revid) if revid else None, timestamp=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                            url=f"https://en.wikipedia.org/w/index.php?title={urllib.parse.quote(real.replace(' ', '_'))}" + (f'&oldid={revid}' if revid else ''),
                            chars=(OUT / f'{s}.txt').stat().st_size)
            idx_path.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding='utf-8')
            print('ok', real, revid, index[s]['chars'], flush=True)
        except Exception as e:
            print('ERR', title, e, flush=True)
        time.sleep(2.5)
    print(len(index), 'articles in', OUT)


if __name__ == '__main__':
    main()
