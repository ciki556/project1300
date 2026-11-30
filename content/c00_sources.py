"""Source registry. Everything quoted or cited in the book must be registered here."""
import json, re
from booklib import source, SOURCES, SRC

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
       trust='Your actual games: 243 rapid and blitz games, read on 2026-11-30.',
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
