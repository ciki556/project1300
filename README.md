# Project 1300

A local chess study site for getting from ~800 to 1300 rapid: a sourced book, an endgame trainer
against perfect defence, puzzles, blunder-check drills, board-vision sprints, a sparring bot and a
mistake log for your own games.

## Run it

1. Get the files: `git clone https://github.com/ciki556/project1300` (or *Code → Download ZIP* on GitHub).
2. Start the site:
   - **Windows:** double-click `start.bat`
   - **macOS / Linux:** `./start.sh`
3. Your browser opens **http://localhost:1300**.

You need Python 3 *or* Node.js installed — nothing else; there is no install step. Do not open
`index.html` directly: browsers block the chess engine on `file://` pages.

Progress is stored in your browser on your computer (*My Games → Export progress* makes a backup).

## Where the teaching comes from

Nothing in the book is original writing. See the **Sources** page in the site and `sources/`:
quotes are cut from the stored source texts by `tools/build_book.py`, and every position is checked
by `tools/verify.py` against the Lichess seven-piece tablebase and Stockfish.

Licences of the bundled engine, pieces and texts: [LICENSES.md](LICENSES.md)
