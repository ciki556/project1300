# Third-party material

| What | Where | Licence |
| --- | --- | --- |
| Stockfish 19 (WebAssembly build "stockfish.js" by Nathan Rugg) | `vendor/stockfish/` | GPL-3.0 — see `vendor/stockfish/COPYING.txt`; source: https://github.com/nmrugg/stockfish.js |
| chess.js 1.4.0 by Jeff Hlywa | `vendor/chess.js` | BSD-2-Clause — see `vendor/chess.js.LICENSE` |
| "Staunty" chess pieces by sadsnake1 (from the Lichess project) — the default set | `img/pieces/staunty/` | CC BY-NC-SA 4.0 — https://creativecommons.org/licenses/by-nc-sa/4.0/ (non-commercial use with attribution) |
| Chess piece images by Colin M. L. Burnett ("Cburnett") — the "Classic" set and the menu icons | `img/pieces/` | BSD-3-Clause / GFDL / GPL (tri-licensed), from Wikimedia Commons |
| J. R. Capablanca, *Chess Fundamentals* (1921) | `sources/` | Public domain; text from Project Gutenberg ebook 33870 |
| Edward Lasker, *Chess Strategy* (1915) | `sources/` | Public domain; text from Project Gutenberg ebook 5614 |
| Wikipedia articles | `sources/wikipedia/`, quoted in `data/book.json` | CC BY-SA 4.0 — each article's revision is recorded in `sources/wikipedia/index.json` |
| Wikibooks, *Chess Opening Theory* | `sources/wikibooks/`, quoted in `data/opening_lines.json` | CC BY-SA 4.0 — page addresses in `sources/wikibooks/index.json` |
| Lichess puzzle database | `data/puzzles.json`, `data/safety.json` | CC0 |
| Lichess tablebase API | used live by the Endgame Trainer | public API (Syzygy tablebases) |

The site's own code (`js/`, `css/`, `tools/`, `content/`) may be used under the MIT licence. Text quoted
from Wikipedia and Wikibooks inside `data/` stays under CC BY-SA 4.0.

The colour scheme and layout are inspired by chess.com; no chess.com code, artwork or trademarks are used,
and this project is not affiliated with chess.com or Lichess.
