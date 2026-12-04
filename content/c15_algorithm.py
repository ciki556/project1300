"""Chapter: the 'Chess Decision Algorithm v2.0' chart (made with ChatGPT, brought by the owner), checked against the sources.

The verdicts are the editor's judgement and are labelled as such; every reason given for a verdict is a sourced
statement (quotes are checked word for word by the build, modern coaches are reported, not quoted)."""
from booklib import chapter, quote, note, points, table, raw, drill, checklist, verbatim, PARTS, SOURCES
from c00_sources import wp

W_BL, W_CM, W_DG, W_KO, W_TT, W_STR, W_END, W_CHK = (wp('Blunder (chess)'), wp('Candidate move'), wp('Adriaan de Groot'), wp('Alexander Kotov'),
                                                    wp('Time trouble'), wp('Chess strategy'), wp('Chess endgame'), wp('Check (chess)'))


def q(src, text):
    """A short quotation inside a table cell, checked against its source."""
    s = SOURCES[src]
    return f'"{verbatim(src, text)}" <span class="cite">{s.get("short", src)}</span>'


def r(*ids):
    return ' '.join(f'<span class="cite{" weak" if SOURCES[i]["access"] == "cited" else ""}">{SOURCES[i].get("short", i)}</span>' for i in ids)


chapter('decision-algorithm', 'A thinking routine for every move', 'The "Chess Decision Algorithm" chart you brought, checked line by line against the sources — and a shorter routine you can actually run in a 10-minute game.', 20)

note('You brought a chart called <b>"Chess Decision Algorithm v2.0"</b>, made with ChatGPT. This chapter checks each part of it against the sources in this book. '
     'The verdicts in the right-hand column are my judgement; the reasons are the sources\' words (chips show where each comes from; dashed chips are reported, not quoted). '
     'Short version: the chart\'s <b>first step and last step are right and well supported</b>; the middle is too long to run on every move, it treats "no threat" as "attack", '
     'its trading rules miss the ones that matter most, and it says nothing about how much time to spend.')

table(['On the chart', 'What the sources say', 'Verdict'], [
    ['<b>Start → 1. Analyse the position</b><br>"What changed? What is threatened? What became undefended?"',
     q(W_BL, 'In particular, checks, captures, and threats need to be considered at each move.') +
     '<br>Heisman\'s first question after every opponent move, as reported: what are <i>all</i> the things that move does? ' + r('heisman'),
     '<b class="ok-t">Keep.</b> This is the most important box on the chart. Make it about <i>all</i> of the opponent\'s move — what it attacks, what it stopped guarding, what line it opened.'],
    ['<b>2. Determine the urgency</b><br>Immediate threat → Defence algorithm; no immediate threat → Attack algorithm',
     q('cap', 'Under no consideration must a direct attack against the King be carried on') + ' … ' + q('cap', 'unless there is absolute certainty in one\'s own mind that it will succeed, since failure in such cases means disaster.') +
     '<br>And when no direct attack is on: ' + q('cap', 'one must attempt to increase whatever weakness there may be in the opponent\'s position; or, if there is none, one or more must be created.'),
     '<b class="warn-t">Change.</b> "No threat" does not mean "attack". There are three cases: <i>parry</i> a threat; <i>take</i> a tactic if there is one; otherwise <i>improve</i> — develop, take space, aim at a weakness (see the chapters on attack and on passive opponents).'],
    ['<b>Core principle 3: think in options</b><br>"Generate 2–3 candidate moves"',
     q(W_CM, 'Kotov recommended looking for several moves that seemed feasible – the so-called candidate moves – and then analyzing those moves one at a time.') + ' ' + r('kotov-tlg'),
     '<b class="ok-t">Keep.</b> At your level the natural candidates are your checks, captures and threats, plus one developing or improving move.'],
    ['<b>Core principle 4: calculate</b><br>"Look at least 2 moves ahead (your move → their response)"',
     'Heisman\'s "quiescence error", as reported: stopping the line while checks, captures or threats remain that could change the verdict. ' + r('heisman') +
     '<br>Négyesy – Honfi 1955: ' + q(W_BL, 'Both players overlooked that after 20.Nxa2 Rd1+, the deflected knight can still stop the mate with 21.Nc1.'),
     '<b class="warn-t">Change.</b> Not a fixed depth: follow the forcing moves until none are left, then ask "and what does he play now?" One move each is the minimum, not the method.'],
    ['<b>Move priority (search order)</b><br>Checks → winning captures → tactical threats → favourable trades → positional moves',
     q(W_BL, 'In particular, checks, captures, and threats need to be considered at each move.') +
     '<br>Hertan\'s "most forcing move first" and Studer\'s checks, captures, then threats, both as reported. ' + r('hertan', 'studer'),
     '<b class="ok-t">Keep — as a search order, for both sides.</b> Looking at a check first does not mean playing it. Run the same list for the opponent\'s replies.'],
    ['<b>Defence algorithm</b><br>Move · protect · eliminate · counterattack · sacrifice',
     'Against a check: ' + q(W_CHK, 'There may be up to three ways to get a king out of a single check') + ' — capture, move, or block.' +
     '<br>' + q(W_STR, 'It is important to defend one\'s pieces even if they are not directly threatened.'),
     '<b class="warn-t">Add one.</b> The list leaves out <i>block</i> (put a piece in the way). Otherwise fine; "counterattack" only works if your threat is bigger than his.'],
    ['<b>Attack algorithm</b><br>Find weaknesses, loose pieces or an exposed king; choose a method; calculate',
     q('cap', 'It will be seen that all the combinations shown have for a foundation the proper co-ordination of the pieces, which have all been brought to bear against a weak point.') +
     '<br>The Greek-gift checklist (Wikipedia) is a model of "preconditions first".',
     '<b class="warn-t">Keep the tools, add the conditions.</b> Before attacking: more of your pieces near the target than his defenders, a weak point, and the centre under control (see "How to think when you attack").'],
    ['<b>Position evaluation</b><br>Material · king safety · activity · pawn structure · initiative · space',
     q(W_STR, 'A fundamental strategic and tactical rule is to capture opponent pieces while preserving one\'s own.') +
     '<br>' + q('cap', 'the initiative, other things being equal, is an advantage.'),
     '<b class="ok-t">Keep</b> — it matches the standard list. At your level read it in order: material and king safety first; the rest decides only when those are equal.'],
    ['<b>When to trade?</b><br>Trade if it wins material, improves king safety, removes a key defender, gives a better endgame. Avoid if it reduces your attack, activates his pieces, weakens your pawns, removes your best piece',
     q(W_STR, 'Exchanging pieces is usually desirable to a player with an existing advantage in material') + '; ' +
     q(W_STR, 'Exchanging also benefits the player who is being attacked, the player who controls less space, and the player with the better pawn structure.') +
     '<br>' + q(W_END, 'Generally, the player having a material advantage tries to exchange pieces but avoids exchanging pawns in the endgame.'),
     '<b class="warn-t">Change.</b> "Wins material" is not a reason to trade — that is simply winning material. The rules that matter most are missing: <i>ahead → trade pieces, keep pawns; under attack or cramped → trade; attacking or behind → avoid trades.</i>'],
    ['<b>4. Final blunder check</b><br>"Am I leaving a piece undefended? Allowing a tactic or checkmate?"',
     q(W_BL, 'One technique formerly recommended to avoid blunders was to write down the planned move on the score sheet, then take one last look before making it.') +
     '<br>De Groot\'s fourth stage: ' + q(W_DG, "the 'proof phase', saw the subject confirming with him/herself that the results of the investigation were valid."),
     '<b class="ok-t">Keep — it is the best part of the chart.</b> Make it concrete: after my move, what are <i>his</i> checks, captures and threats?'],
    ['<b>Crisis control A — when you are in danger</b><br>Stop · identify · forced moves · escapes · worst case · minimise damage',
     'Heisman\'s "Hope Chess" vs "Real Chess", as reported: check that every forcing reply to your move can be met. ' + r('heisman') +
     '<br>Short of time: ' + q(W_TT, 'ensure that pieces remain protected, avoid unnecessary pawn moves, and avoid analyzing unnecessary tactics.'),
     '<b class="ok-t">Keep.</b> But "assume the opponent finds the strongest move" belongs in every move\'s check, not only in emergencies.'],
    ['<b>Crisis control B — when your opponent blunders</b><br>Stop · re-evaluate · forcing moves · calculate the conversion · verify · take it',
     'World Championship 2014: ' + q(W_BL, 'Anand, not expecting the blunder, replied with 26...a4?? in less than a minute.'),
     '<b class="ok-t">Keep.</b> Well documented: a surprise is exactly when players move too fast.'],
    ['<b>Missing: how long to think</b>',
     q(W_KO, 'he described a situation when a player thinks very hard for a long time in a complicated position but does not find a clear path, then, running low on time, quickly makes a poor move, often a blunder.') +
     '<br>Heisman, as reported: decide non-critical moves quickly and critical ones slowly. ' + r('heisman'),
     '<b class="warn-t">Add.</b> The chart gives every move the same treatment. In 10 minutes you need a short routine for every move and the full analysis only for critical ones.'],
    ['<b>Missing: it is far too long</b><br>About fifty items across nine boxes',
     q(W_DG, 'De Groot found that much of what is important in choosing a move occurs during the first few seconds of exposure to a new position.') +
     '<br>Nunn\'s advice not to analyse unnecessary tactics, as reported. ' + r('nunn-spc'),
     '<b class="warn-t">Change.</b> Nobody runs fifty checks a move. Keep the five questions below for every move; use the chart\'s other boxes as a reference when a move is critical.'],
], cap='Verdicts: the editor\'s assessment. Reasons: the sources named in each cell.', cites=[W_BL, 'cap', W_STR, W_CM, W_DG, W_KO, W_TT, W_END, W_CHK])

raw('<h2>The routine, revised</h2>')
raw('''<div class="flow">
 <div class="flow-step start">Your opponent has just moved</div>
 <div class="flow-arrow">↓</div>
 <div class="flow-step"><b>1 · What does his move do?</b><span>All of it: what it attacks, what it stopped guarding, what line it opened. Is it check?</span></div>
 <div class="flow-arrow">↓</div>
 <div class="flow-step"><b>2 · Forcing moves, both sides</b><span>My checks, captures and threats. His checks, captures and threats — the ones he has now.</span></div>
 <div class="flow-arrow">↓</div>
 <div class="flow-split">
  <div class="flow-step red"><b>He threatens something</b><span>Parry it: move, defend, block, capture the attacker — or a bigger threat of your own.</span></div>
  <div class="flow-step green"><b>I have a tactic</b><span>Calculate it until the forcing moves run out. Then: "and what does he play?"</span></div>
  <div class="flow-step blue"><b>Neither</b><span>Improve: develop, castle, take space, put a piece on a better square, aim at a weakness.</span></div>
 </div>
 <div class="flow-arrow">↓</div>
 <div class="flow-step"><b>3 · Two or three candidates</b><span>Forcing ones first. When you see a good move, look for a better one.</span></div>
 <div class="flow-arrow">↓</div>
 <div class="flow-step"><b>4 · Is it safe?</b><span>After my move: his checks, captures and threats. Anything left loose? Back rank?</span></div>
 <div class="flow-arrow">↓</div>
 <div class="flow-step"><b>5 · Last look — then move</b><span>Mate in one? Anything simply hanging? Hand off the mouse until you have looked.</span></div>
</div>''')
note('The five questions are the chart\'s own first and last steps plus the parts that survive the check above, put in the order the sources use. '
     'Steps 1, 2, 4 and 5 take a few seconds each and run on <i>every</i> move. Step 3 is where the time goes, and only when the position calls for it.')

raw('<h2>How to use it in a 10-minute game</h2>')
points([
    ('<b>Budget.</b> Ten minutes for about thirty moves is 20 seconds a move. Your losses end with about three-quarters of the clock unused, so the time for the five questions is there. '
     'Spend it unevenly: quick moves in the opening and when nothing is in contact; long thinks when pieces are attacking each other, when a sacrifice is possible, or before you trade.', ['your-games', 'heisman', 'grigoryan']),
    ('<b>Critical moves get the full treatment.</b> Calculate each candidate to the end of its forcing moves and compare; then use the chart\'s evaluation list (material, king safety, activity, pawns, initiative, space) to choose between quiet options.', [W_CM, W_STR]),
    ('<b>Do not let a long think end in a guess.</b> If you have not found a clear answer after a minute or two, play the best move you have checked — the opposite of Kotov syndrome.', [W_KO, 'heisman']),
    ('<b>When he blunders, slow down.</b> That is the moment you are most likely to answer too fast.', [W_BL]),
])
raw('<h2>How to make it a habit</h2>')
points([
    ('<b>Week 1–2: practise it on positions, not in games.</b> The "Think it through" drill walks you through the five questions on real game positions, one step at a time, and checks your answers.', ['lichess-db', 'stockfish']),
    ('<b>Then in slow games.</b> Sparring at 15 minutes with the blunder alarm on: every alarm is a move where step 4 was skipped.', ['stockfish']),
    ('<b>Then at 10 minutes.</b> Keep the five questions; drop the long thinks to two or three a game.', ['heisman']),
    ('<b>After each game,</b> for every mistake you log, note which of the five questions would have caught it. Within ten games you will know which question you skip.', ['studer', 'smith-pump']),
])
drill('#/safety/routine', 'Drill: think it through', 'The five questions on real positions, one step at a time.', 'bP')
drill('#/spar', 'Sparring with the blunder alarm', 'Practise the routine against the bot.', 'bN')
raw('<h2>Pocket card</h2>')
checklist('routine-card', [
    '<b>1</b> · What does his move do — all of it?',
    '<b>2</b> · Checks, captures, threats — mine and his.',
    '<b>3</b> · Two or three candidates; forcing ones first; look for a better one.',
    '<b>4</b> · After my move: his checks, captures, threats. Anything loose?',
    '<b>5</b> · Last look. Then move.',
], resettable=True)

# put this chapter right after "The safety check"
_part = next(p for p in PARTS if p['id'] == 'safety')
_ch = _part['chapters'].pop(next(i for i, c in enumerate(_part['chapters']) if c['id'] == 'decision-algorithm'))
_part['chapters'].insert(next(i for i, c in enumerate(_part['chapters']) if c['id'] == 'safety-check') + 1, _ch)
