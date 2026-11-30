#!/usr/bin/env python3
"""Assemble data/book.json, data/endgames.json and data/openings.json from content/*.py.

    python tools/build_book.py

The content files only *select and arrange* material from sources/: quotes are cut out of the
source files, board comments are checked to be word-for-word, and every move is replayed.
Then run tools/verify.py to check the positions against the tablebase and Stockfish.
"""
import importlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'content'))
import booklib

METHOD = """
<div class="label" style="margin-bottom:6px">How this book was put together</div>
<p class="small">1. <b>Texts were downloaded, not remembered.</b> Capablanca's <i>Chess Fundamentals</i> and Edward Lasker's <i>Chess Strategy</i> come from Project Gutenberg's mirror; Wikipedia articles are stored at a fixed revision. They are all in the <code>sources/</code> folder of this project.</p>
<p class="small">2. <b>Quotes are cut out by a script.</b> A quote box is produced by naming the first and last words of a passage; the script copies what lies between. A comment on a board must occur word for word in its source or the build stops. Old notation (&ldquo;K - Kt 1&rdquo;) is converted only through explicit, logged substitutions.</p>
<p class="small">3. <b>Positions are checked by machine.</b> Each endgame position was compared with the seven-piece tablebase, each tactical solution with Stockfish. Where a century-old line turns out not to be the best, the page says so.</p>
<p class="small">4. <b>Cross-checking.</b> A key point carries the chips of the sources that state it. Dashed chips mark books that could not be opened during the build and are known only through a source that was read; treat those as a reading list.</p>
<p class="small" style="margin:0">5. <b>What is mine.</b> Blue boxes headed &ldquo;Editor's note&rdquo;, the choice and order of the material, the statistics from your games, and the software. Nothing else.</p>
"""

for f in sorted((HERE.parent / 'content').glob('c*.py')):
    try:
        importlib.import_module(f.stem)
    except Exception as e:
        print(f'\nBUILD FAILED in {f.name}: {type(e).__name__}: {e}')
        raise
booklib.write_all(METHOD)
