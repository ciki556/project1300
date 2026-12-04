# Project 1300

A local chess study site for getting from ~800 to 1300 rapid on chess.com: a sourced book, an endgame
trainer against perfect defence, puzzles, blunder-check drills, board-vision sprints, a sparring bot that
plays the openings you actually face, and a mistake log for your own games.

## Run it

1. Get the files: `git clone https://github.com/ciki556/project1300` (or *Code → Download ZIP* on GitHub).
2. Start the site:
   - **Windows:** double-click `start.bat`
   - **macOS / Linux:** `./start.sh`
3. Your browser opens **http://localhost:1300**.

You need Python 3 *or* Node.js installed — nothing else; there is no install step. Do not open
`index.html` directly: browsers block the chess engine on `file://` pages.

Everything runs on your computer. Progress is stored in your browser (*My Games → Export progress* makes a
backup). Two things use the internet when it is there: the Endgame Trainer asks the Lichess tablebase for
perfect moves (it falls back to the built-in Stockfish when offline), and *My Games* reads your recent
games from chess.com's public API.

## What is in it

| Page | What it does |
| --- | --- |
| **Home** | Your rating against the goal, what your own games say (clock use, short losses, thrown wins, stalemates), and a 40-minute daily session. |
| **The Book** | 36 chapters in 8 parts: Stop blundering (incl. a thinking routine for every move) · Calculation and visualisation · What the pieces are worth · Attack, defence and plans · Endgames · Opening principles and what you face · Openings · Getting better. |
| **Openings** | Nine openings — Ruy Lopez, Italian, Scotch, Vienna, King's Gambit, Queen's Gambit, London, Caro–Kann, Scandinavian — 58 lines. Every move: what it does (read off the board), the Wikibooks explanation where there is one, and Stockfish's verdict. Drill each line as White or Black from memory; lines come back for review at growing intervals. |
| **Endgame Trainer** | 26 theoretical positions (basic mates, king and pawn, pawn endings, Lucena, Philidor, queen v pawn…). Every move you make is checked; a slip is shown with the move that kept the result. |
| **Puzzles** | 4,481 positions from the Lichess puzzle database in 29 themes, chosen around your level, with a rating that follows your results. **Blind** mode freezes the board after the first move. |
| **Blunder Check** | *Safe or blunder?* · *Find the loose pieces* · *Count the checks and captures* · *Think it through* (the five-question routine on real positions). |
| **Board Vision** | Timed sprints: square colours, find the square, knight hops, lines without a board. |
| **Sparring** | A Stockfish-based bot that steers into a chosen opening (17 line-ups taken from your games), six strengths, optional 10-minute clock and a blunder alarm. |
| **My Games** | Recent games from chess.com, a per-game review checklist, a mistake log, and a ranking of your leaks with links to the chapter and drill for each. |
| **Sources** | Every work the book draws on, how far it was actually read, and why it is trusted. |

## Where the teaching comes from

Nothing in the book is original writing.

- **Read in full and quoted word for word:** J. R. Capablanca, *Chess Fundamentals* (1921) and Edward
  Lasker, *Chess Strategy* (1915) — both public domain — about 60 Wikipedia articles, and 267 pages of the
  Wikibooks opening book *Chess Opening Theory* (both CC BY-SA 4.0), stored in `sources/`.
- **Checked by machine:** every endgame position against the Lichess seven-piece tablebase, every tactical
  line with Stockfish (`tools/verify.py`, 69 checks). Where an old verdict does not hold up, the chapter says so.
- **Cited but not read:** modern coaching material (Heisman, Silman, Nunn, Kotov, Studer, ChessDojo, the
  Woodpecker Method…) could not be opened on the machine that built the site. It appears only as clearly
  marked paraphrase with a dashed source chip, never as a quotation. Treat those entries as the reading list.

The build enforces this: `tools/build_book.py` cuts each quotation out of the stored text by its first and
last words, refuses any board comment or quoted phrase that is not found word for word in its source, and
replays every move. Blue "Editor's note" boxes, the statistics from your games and the training plan are the
only parts written for this site, and they are labelled.

## Rebuilding (optional)

Only needed if you want to change the content. Requires Python 3 with `pip install chess`.

```bash
python tools/build_book.py                      # content/*.py + sources/  ->  data/book.json, endgames.json, openings.json
```

```bash
python tools/verify.py path/to/stockfish.js     # tablebase + engine check of every position (engine runs under node)
```

```bash
python tools/build_profile.py ciki_3            # refresh data/profile.json from your public chess.com games
```

```bash
python tools/fetch_wikipedia.py                 # download any missing Wikipedia source texts
```

```bash
python tools/fetch_wikibooks.py --lines         # store the Wikibooks pages along every opening line
```

```bash
python tools/annotate_openings.py path/to/stockfish.js   # what each opening move does + engine verdicts
```

`tools/filter_puzzles.py` and `tools/build_puzzles.py` rebuild the puzzle sets from the Lichess database
download (`lichess_db_puzzle.csv.zst`, about 300 MB; needs `pip install zstandard`).

## Licences

Bundled engine, pieces, texts and data: see [LICENSES.md](LICENSES.md). The colour scheme is inspired by
chess.com; no chess.com code or artwork is used, and the project is not affiliated with chess.com or Lichess.
