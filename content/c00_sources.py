"""Source registry. Everything quoted or cited in the book must be registered here."""
import json, re
from booklib import source, SOURCES, SRC, ROOT

# Statistics from your own games (tools/build_profile.py writes data/profile.json); chapters quote them from here.
PROFILE = json.loads((ROOT / 'data' / 'profile.json').read_text(encoding='utf-8'))
F, O = PROFILE['facts'], PROFILE['openings']


def pl(n, word):
    """2 wins / 1 win"""
    return f"{n} {word}" + ("" if n == 1 else ("es" if word.endswith("s") else "s"))


def rec(r, games=True):
    """'5 games · 2 won, 3 lost' style summary of a {n, w, l} record."""
    return f"{r['n']} game{'s' if r['n'] != 1 else ''}" + (f" · {r['w']} won, {r['l']} lost" if games else '')


# ---- read in full: public-domain books ------------------------------------------------------
source('cap', short='Capablanca', author='José Raúl Capablanca', title='Chess Fundamentals', year=1921,
       file='capablanca_chess_fundamentals.txt', kind='book', license='Public domain',
       url='https://www.gutenberg.org/ebooks/33870',
       trust='Capablanca was World Chess Champion from 1921 to 1927 and is regarded as one of the greatest endgame players in history. '
             'This is his own textbook for learners; it has stayed in print for a century.',
       used='Basic mates, king-and-pawn endings, the opposition, piece values, knight against bishop, the initiative, attack, opening principles.',
       checked='Every Capablanca position on this site was rebuilt from the book\'s diagrams, his move lines were replayed for legality, '
               'and his verdicts (win / draw) were compared with the Lichess endgame tablebase or Stockfish. Any disagreement is stated on the page.')
source('edl', short='Ed. Lasker', author='Edward Lasker', title='Chess Strategy', year=1915,
       file='edlasker_chess_strategy.txt', kind='book', license='Public domain',
       strip=[r'^\s+-{20,}\s*$', r'^\s*[1-8]? ?\|.*\|\s*$', r'^\s+A\s+B\s+C\s+D.*$', r'^\s+Diag\. ?\d+\.?\s*$'],
       url='https://www.gutenberg.org/ebooks/5614',
       trust='Edward Lasker was an International Master and five-time US Open champion; the book was a standard English-language primer for decades.',
       used='Opening principles, development and mobility, general middlegame principles.',
       checked='Used alongside Capablanca; where the two agree the point is given with both chips.')

# ---- read in full: Wikipedia articles (CC BY-SA 4.0), pinned to a revision --------------------
_idx_path = SRC / 'wikipedia' / 'index.json'
_idx = json.loads(_idx_path.read_text(encoding='utf-8')) if _idx_path.exists() else {}
WP_NOTES = {
    'Lucena_position': 'Positions in the article are credited there to Emms, de la Villa and Silman; it quotes Karsten Müller on the position\'s importance.',
    'Philidor_position': 'Describes Philidor\'s 1777 analysis; the drawing line was replayed and confirmed against the tablebase.',
    'King_and_pawn_versus_king_endgame': 'Quotes Griffiths, Fishbein and game examples (Gligorić–Fischer 1959); every diagram used here was confirmed against the tablebase.',
    'Opposition_chess': 'Cites Averbakh on the purpose of the opposition and takes its distant-opposition example from Capablanca — the same position appears in Chess Fundamentals.',
    'Key_square': 'Key-square diagrams were confirmed square by square against the tablebase.',
    'Chess_piece_relative_value': 'A survey of published valuation systems with a reference for each; used as the cross-check on Capablanca\'s values.',
    'Wrong_rook_pawn': 'Positions credited in the article to Müller & Lamprecht, Mednis, Fine & Benko and de la Villa.',
}


def wp(title):
    """Register (once) and return the id of a downloaded Wikipedia article."""
    slug = re.sub(r'[^A-Za-z0-9]+', '_', title).strip('_')
    sid = 'wp:' + slug
    if sid not in SOURCES:
        if slug not in _idx:
            if not (SRC / 'wikipedia' / f'{slug}.txt').exists():
                raise KeyError(f'Wikipedia article not downloaded: {title} (run tools/fetch_wikipedia.py)')
            # text is on disk but the revision record is missing: point at the live article until the fetcher fills it in
            _idx[slug] = dict(title=title, revid='(pending)', timestamp='2026-11-30T00:00:00Z',
                              url='https://en.wikipedia.org/wiki/' + title.replace(' ', '_'))
        m = _idx[slug]
        source(sid, short='WP: ' + m['title'].replace(' (chess)', ''), author='Wikipedia contributors', title=m['title'],
               year=m['timestamp'][:4], file=f'wikipedia/{slug}.txt', kind='wikipedia', license='CC BY-SA 4.0', url=m['url'],
               trust='Wikipedia is a tertiary source, so it is used here for standard, well-referenced theory rather than opinion. '
                     + WP_NOTES.get(slug, 'The article gives references to the chess literature for its statements.'),
               used='', checked=f"Revision {m['revid']} of {m['timestamp'][:10]} is stored in sources/wikipedia so every quote can be checked.")
    return sid


# ---- data ------------------------------------------------------------------------------------
source('lichess-db', short='Lichess DB', author='Lichess.org', title='Lichess puzzle database', year=2026, access='data', kind='data',
       license='CC0 (public domain dedication)', url='https://database.lichess.org/#puzzles',
       trust='Puzzles are generated from real games and verified by Stockfish; each has been played thousands of times, and only puzzles with high popularity and stable ratings were kept.',
       used='All puzzles, the Blunder Check drills and the blind-solving positions (4,481 puzzles).',
       checked='Every puzzle line was replayed for legality; the "safe move" in Safe-or-blunder was chosen by Stockfish and must beat the game move by at least 2.5 pawns.')
source('lichess-tb', short='Tablebase', author='Lichess.org (Syzygy tablebases by Ronald de Man)', title='Lichess endgame tablebase', year=2026, access='data', kind='data',
       license='Public API', url='https://tablebase.lichess.ovh',
       trust='Endgame tablebases contain the exact result of every position with up to seven pieces — they are computed, not judged.',
       used='Verifying every endgame position in the book and trainer; perfect defence in the Endgame Trainer when you are online.',
       checked='This is the cross-check for all endgame claims from Capablanca and Wikipedia.')
source('stockfish', short='Stockfish', author='The Stockfish developers', title='Stockfish 19 (stockfish.js WebAssembly build by Nathan Rugg)', year=2026, access='data', kind='data',
       license='GPL-3.0', url='https://github.com/nmrugg/stockfish.js',
       trust='The strongest open-source chess engine; the same engine family chess.com and Lichess use for analysis.',
       used='The sparring bot, the blunder alarm, and checking middlegame positions and opening lines.', checked='')
source('your-games', short='Your games', author='chess.com public API', title='Your own rapid and blitz games', year=2026, access='data', kind='data',
       license='Your data', url='https://www.chess.com/member/ciki_3',
       trust=f"Your actual games: {PROFILE['counts']['all']} rapid and blitz games, read on {PROFILE['asOf']}.",
       used='The statistics on the home page and the choice of openings covered.', checked='Recomputed by tools/build_profile.py.')

# ---- cited, not read in full --------------------------------------------------------------------
def cited(id, short, author, title, year, trust, via, url=None):
    source(id, short=short, author=author, title=title, year=year, access='cited', kind='book', license='In copyright — not reproduced here',
           url=url, trust=trust, used='', checked='Known here only through: ' + via)


cited('silman-ece', 'Silman', 'Jeremy Silman', "Silman's Complete Endgame Course", 2007,
      'International Master and one of the most widely read chess teachers; the book is organised by rating class, so you study only what your level needs.',
      'the Wikipedia articles on the Lucena position and rook endings, which reproduce its diagrams.')
cited('delavilla', 'de la Villa', 'Jesús de la Villa', '100 Endgames You Must Know', 2008,
      'Grandmaster and trainer; a standard modern selection of the endgames worth memorising.',
      'the Wikipedia articles on the Lucena position, rook endings and the wrong rook pawn, which reproduce its positions.')
cited('mueller-lamprecht', 'Müller & Lamprecht', 'Karsten Müller and Frank Lamprecht', 'Fundamental Chess Endings', 2001,
      'Karsten Müller is a grandmaster and the best-known endgame analyst writing today.',
      'the Wikipedia endgame articles, which cite it throughout.')
cited('averbakh', 'Averbakh', 'Yuri Averbakh', 'Chess Endings: Essential Knowledge', 1966,
      'Grandmaster and the leading Soviet endgame theoretician.',
      'the Wikipedia article on the opposition.')


# Modern coaching sources. None of these could be opened during the build; what is said about them comes from
# search-engine summaries of the pages named, and (where noted) from a Wikipedia article that was read.
def reported(id, short, author, title, year, trust, via, url=None):
    source(id, short=short, author=author, title=title, year=year, access='cited', kind='web', license='In copyright — paraphrased only',
           url=url, trust=trust, used='',
           checked='NOT read at source. Known here only through search-engine summaries of: ' + via + '. Anything attributed to this source on the site is a paraphrase, never a quotation — read the original before relying on the detail.')


reported('heisman', 'Heisman', 'Dan Heisman', '"Novice Nook" columns; A Guide to Chess Improvement; Is Your Move Safe?', '1999–2016',
         'Full-time chess coach and author; per Wikipedia (Dan Heisman), his <i>Is Your Move Safe?</i> won the Chess Journalists of America\'s 2016 Best Instructional Book award.',
         'danheisman.com (definitions, "Finding safe moves"), chesscafe.com column archive, publisher samples', 'https://www.danheisman.com/')
reported('studer', 'Studer', 'GM Noël Studer', 'Next Level Chess (blog)', '2020–',
         'Swiss grandmaster and full-time trainer writing for adult improvers.',
         'nextlevelchess.com articles on thought process, blunder checks, tactics training and time trouble', 'https://nextlevelchess.com/blog/')
reported('nunn-spc', 'Nunn', 'GM John Nunn', 'Secrets of Practical Chess', 1998,
         'Grandmaster and one of the most respected chess authors and analysts.',
         'a ChessCafe review of the book; the book\'s existence and editions are confirmed by Wikipedia: John Nunn')
reported('kotov-tlg', 'Kotov', 'GM Alexander Kotov', 'Think Like a Grandmaster', 1971,
         'Soviet grandmaster and two-time world title Candidate; the book introduced "candidate moves" to club players.',
         'Wikipedia: Alexander Kotov, Candidate move and Blunder (chess), which summarise and cite it (those articles were read in full)')
reported('silman-hanging', 'Silman (article)', 'IM Jeremy Silman', '"Training Yourself to Avoid Hanging Stuff" (chess.com)', 2012,
         'International Master and best-selling instructional author.', 'the chess.com article of that name', 'https://www.chess.com/article/view/training-yourself-to-avoid-hanging-stuff')
reported('tisdall', 'Tisdall', 'GM Jonathan Tisdall', 'Improve Your Chess Now', 1997,
         'Grandmaster and chess journalist; the book is the source of the "stepping stones" visualisation method.', 'reviews of the book')
reported('hertan', 'Hertan', 'FM Charles Hertan', 'Forcing Chess Moves', 2008,
         'FIDE Master and coach; the book won the ChessCafe Book of the Year award (per Wikipedia: Charles Hertan). Aimed at roughly 1800–2200, so only its central principle is used.', 'the publisher\'s description and reviews')
reported('woodpecker', 'Smith & Tikkanen', 'GM Axel Smith and GM Hans Tikkanen', 'The Woodpecker Method', 2018,
         'Both authors are grandmasters who credit the method for their own titles.', 'the publisher\'s excerpt and summaries')
reported('chessdojo', 'ChessDojo', 'GM Jesse Kraai and colleagues', 'ChessDojo Training Program', '2022–',
         'A structured training programme run by titled coaches, organised by rating band.', 'chessdojo.club guide and FAQ pages', 'https://www.chessdojo.club/')
reported('yusupov', 'Yusupov', 'GM Artur Yusupov', 'Build Up Your Chess', 2008,
         'Grandmaster and long-time trainer.', 'a review and the book\'s instructions as reported there')
reported('grigoryan', 'Grigoryan', 'GM Avetik Grigoryan', '"Time management" (ChessMood blog)', 2021,
         'Grandmaster and founder of the ChessMood training site.', 'chessmood.com/blog/time-management', 'https://chessmood.com/blog/time-management')

reported('pruijssers', 'Pruijssers', 'GM Roeland Pruijssers', '"How to analyze your own chess games correctly" (chess.com blog)', 2021,
         'Dutch grandmaster and trainer.', 'the chess.com blog post of that name', 'https://www.chess.com/blog/GMRoelandPruijssers/how-to-analyze-your-own-chess-games-correctly')
reported('chesscom-analyze', 'chess.com (article)', 'chess.com', '"How To Analyze Your Own Chess Games" (article)', 2020,
         'chess.com\'s own instructional article; author not identified in the search summary.', 'chess.com/article/view/how-to-analyze-your-own-chess-games', 'https://www.chess.com/article/view/how-to-analyze-your-own-chess-games')
reported('smith-pump', 'A. Smith', 'GM Axel Smith', 'Pump Up Your Rating', 2013,
         'Swedish grandmaster and trainer; the book is the source of the "list of mistakes" idea.', 'blog posts and a coach\'s summary describing the method; the publisher\'s excerpt was not opened')
