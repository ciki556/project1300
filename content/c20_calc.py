"""Part: Calculation and visualisation. Sources: Wikipedia (Tempo, Initiative, Zwischenzug, Chess tactic, Candidate move,
Kotov, de Groot, Blindfold chess, Chunking, tactic articles), Capablanca, Edward Lasker; modern coaches as reported."""
from booklib import *
from c00_sources import wp

part('calc', 'Calculation and visualisation', 'How a line is built, how to check it, and how to see positions that are not on the board yet.')

W_GL, W_BL, W_TAC, W_TEMPO, W_INIT, W_ZW = wp('Glossary of chess'), wp('Blunder (chess)'), wp('Chess tactic'), wp('Tempo (chess)'), wp('Initiative (chess)'), wp('Zwischenzug')
W_CM, W_KO, W_DG, W_BF, W_CH = wp('Candidate move'), wp('Alexander Kotov'), wp('Adriaan de Groot'), wp('Blindfold chess'), wp('Chunking (psychology)')

# =============================================================================================
chapter('how-lines-work', 'How a line works', 'A "line" is a chain of threats and answers. Learn to see why each link holds — or does not.', 20)

table(['Term', 'Definition (Wikipedia, Glossary of chess)'], [
    ['variation', verbatim(W_GL, 'A sequence of moves or an alternative line of play, often applied to the opening. A variation does not have to have been played in a game; it may also be a possibility that occurs only in analysis. Also called continuation.')],
    ['threat', verbatim(W_GL, 'A plan or move that carries an intention to damage the opponent\'s position. A threat is a tactical weapon that must be defended against.')],
    ['forcing move', verbatim(W_GL, 'A move that presents a threat and limits the opponent\'s responses.')],
    ['forced move', verbatim(W_GL, 'The only legal move in a position, or the only move which does not result in an immediate loss or serious disadvantage.')],
    ['quiet move', verbatim(W_GL, 'A move that does not attack or capture an enemy piece.')],
    ['combination', verbatim(W_GL, 'A sequence of moves, including forced moves, and often involving a sacrifice, to gain an advantage.')],
    ['calculate', verbatim(W_GL, 'To plan mentally a series of moves and consider possible responses, without actually moving the pieces.')],
], cites=[W_GL])
quote(W_TAC, 'In chess, a tactic is a sequence of moves that each makes one or more immediate threats', 'without making some kind of concession.')
note('That one sentence is the whole mechanism. A line "works" when every move in it makes a threat the opponent must answer, and the answers run out before the threats do. '
     'The most forcing moves leave the fewest answers — which is why the search order is checks, then captures, then threats.')

h2('A line where every reply is forced')
line('2q2rk1/1b3ppp/pp6/2p5/2P1N3/PP1Q4/1B3PPP/6K1 w - - 0 1',
     '1. Nf6+ gxf6 {Forced, otherwise [[Q X P=>Qxh7]] mates.} 2. Qg3+ Kh8 3. Bxf6#',
     title='Capablanca, Example 13', src='cap', expect='win',
     intro='Black has a R for a Kt and should therefore win, unless White is able to obtain some compensation immediately.')
note('Read it as threats and answers: 1.Nf6+ is a check and also threatens Qxh7 mate, so Black has one playable reply. 2.Qg3+ is a check with one reply. 3.Bxf6 is mate. '
     'Three moves deep, but there is nothing to remember, because Black never has a choice.')
h2('The threat behind the threat')
line('5rk1/1b3p1p/ppq3p1/2p5/8/1P1P1R1Q/PBP3PP/7K b - - 0 1',
     '1... Re8 2. Qxh7+ Kxh7 3. Rh3+ Kg8 4. Rh8#',
     title='Capablanca, Example 11', src='cap', orient='white',
     intro='It is Black\'s move, and thinking that White merely threatens to play [[Q - R 6=>Qh6]] and to mate at [[K Kt 7=>g7]], Black plays [[1 ... R - K 1=>1...Re8]], threatening mate by way of [[R - K 8=>...Re1]]. White now uncovers his real and most effective threat')
note('Black answered the threat he saw (Qh6 and Qg7) and missed the one that mattered. Step 1 of the safety check asks for <i>all</i> the things the opponent\'s set-up threatens, not the first one you notice.')
solve('5rk1/1bq1bp1p/p1n3p1/1p6/3N4/1P1PR2Q/PBP3PP/7K w - - 0 1', 'Nxc6 Bg5 Ne7+ Qxe7 Rxe7 Bxe7 Qd7', src='cap',
      title='Capablanca, Example 12: the same idea, one layer deeper', prompt='White is a piece down. Win it back — every move makes a threat.',
      explain='He cannot take the Kt because White threatens mate by [[Q x P ch=>Qxh7+]] followed by [[R - R 3 ch=>Rh3+]].', check=False)

h2('Time: tempo and initiative')
quote(W_TEMPO, 'In chess and other chess-like games, a tempo', 'often called "a move with tempo".')
quote(W_INIT, 'Initiative in a chess position belongs to the player who can make threats that cannot be ignored', 'regain it through counterattack.')
h2('The move in between')
quote(W_ZW, 'The zwischenzug (German:', 'only then plays the expected move.', drop=[' (German: pronounced [ˈtsvɪʃənˌtsuːk], "intermediate move"; also called an in-between move or intermezzo)'])
line('8/6k1/4K2n/6P1/4B3/8/7P/8 w - - 0 54', '54. gxh6+ Kh8 {ed: Draw: with the wrong-coloured bishop the rook pawn cannot be forced through. Chandler had only calculated 54...Kxh6 55.Kf6.}',
     title='Chandler – Polgar, Biel 1987: the recapture that never came', src=W_BL, expect='win',
     intro='Chandler realized that after 54.gxh6+ Kxh6 he will be left with the considerable material advantage of a rook pawn and bishop against a bare king.')
points([
    ('A reply is only forced if every alternative is worse. "He has to take back" is an assumption until you have looked at his checks, captures and threats first.', [W_ZW, W_BL]),
    ('Edward Lasker\'s counting examples (previous part) are the same lesson from the other side: the arithmetic on one square is upset when a move elsewhere carries a bigger threat.', ['edl']),
])
drill('#/puzzles/intermezzo', 'Puzzles: the in-between move', '', 'wN')

# =============================================================================================
chapter('calculation', 'Calculating a line', 'Candidate moves, the end of the line, and the mistakes that calculation is most prone to.', 20)

quote(W_CM, 'The idea of candidate moves was first put forth by Grandmaster Alexander Kotov', 'analyzing those moves one at a time.')
quote(W_CM, 'The idea behind candidate moves is to help structure', 'lines of analysis haphazardly.')
quote(W_DG, 'De Groot found that much of what is important in choosing a move', 'exposure to a new position.')
points([
    ('<b>List first, then calculate.</b> Write down (in your head) two or three candidate moves before you go deep on any of them. At this level the natural list is your checks, captures and threats.', [W_CM, 'kotov-tlg', 'hertan']),
    ('<b>Forcing moves first.</b> Charles Hertan\'s rule, as reported from <i>Forcing Chess Moves</i>: look at the most forcing move first, even when it "looks" bad — the eye discards sacrifices that a computer would check.', ['hertan', W_TAC]),
    ('<b>Calculate until it is quiet.</b> Heisman\'s "quiescence error", as reported: stopping the line while there are still checks, captures or threats that could change the verdict. Evaluate only when the forcing moves have run out.', ['heisman']),
    ('<b>Then ask: and what does he play now?</b> Check the final position for the opponent\'s best reply before you trust the line.', [W_BL, 'heisman']),
    ('<b>Kotov\'s tree is a training ideal, not a rule.</b> Kotov advised examining each branch once; John Nunn and Jonathan Tisdall are both reported as saying that in practice you must go back and forth, because what you find in one line changes how you see the others.', ['kotov-tlg', 'nunn-spc', 'tisdall']),
    ('<b>Do not analyse unnecessary tactics.</b> Nunn\'s rule (DAUT), as reported — and independently GM Lars Bo Hansen\'s advice to "avoid analyzing unnecessary tactics". If a sound, simple move does the job, play it. This does not cancel the safety check, which is short and compulsory.', ['nunn-spc', wp('Time trouble')]),
])
h2('Three classic calculation errors')
line('3r2k1/pp2pp1p/4q3/6pb/1n2P3/2N2P2/PP3QPP/1K3B1R b - - 0 19', '19... Qxa2+ 20. Nxa2 Rd1+ 21. Nc1',
     title='1. Stopping one move early — Négyesy – Honfi, Budapest 1955', src=W_BL, orient='black',
     intro='Black saw that White\'s c3-knight is stopping ...Rd1#. Therefore, Black played 19...Qxa2+??, deflecting the knight. White agreed and resigned. Both players overlooked that after 20.Nxa2 Rd1+, the deflected knight can still stop the mate with 21.Nc1.')
solve('8/p2Rbk1p/6p1/8/2rN4/1P6/P6K/8 b - - 0 40', 'Rc7 Rxc7', lead=True, src=W_BL,
      title='2. Seeing the old position — Ebralidze – Ragozin, USSR Championship 1937', prompt='White to move after 40...Rc7. Black is counting on 41.Rxc7 Bd6+. Is there a problem with that?',
      explain='Ragozin played 40...Rc7??, not realizing that after 41.Rxc7, the bishop would be pinned to the king, and would therefore be a full blunder of a rook.')
quote(W_KO, 'he described a situation when a player thinks very hard', 'often a blunder.', loc='3. "Kotov syndrome"')
points([
    ('After every exchange in your head, re-read the new position: which lines opened, which pieces are now pinned, which piece can come back.', [W_BL]),
    ('Jonathan Tisdall\'s "stepping stones", as reported: when the picture in your head goes fuzzy, stop, fix that intermediate position firmly, and only then calculate on from it. ChessDojo\'s version: calculate to the fog, replay the line from the start, and try to see the same position more clearly.', ['tisdall', 'chessdojo']),
])
h2('How to train it')
points([
    ('<b>Solve in your head; commit before you move.</b> The glossary definition of calculating ends "without actually moving the pieces". GM Noël Studer is reported as telling students to write the whole solution down first; GM Artur Yusupov\'s instructions, as reported, are to spend at least five minutes on every test position before looking.', [W_GL, 'studer', 'yusupov']),
    ('<b>Accuracy first, speed later.</b> Reported from the Woodpecker Method (GMs Smith and Tikkanen): solve a fixed set slowly and carefully, rest, then solve the same set again in half the time, and repeat. Heisman\'s reported target for easy problems is 85% or better at 10–15 seconds each — recognised, not worked out.', ['woodpecker', 'heisman']),
    ('<b>Two different exercises.</b> Slow, written, full-line solving trains calculation. Fast repetition of easy, known patterns trains recognition. Racing through unseen puzzles for a score is reported by ChessDojo as not counting as serious work.', ['chessdojo', 'studer']),
])
note('On this site: use the normal puzzle mode for the slow exercise — decide the whole line first, the board will tell you if the first move is wrong. '
     'Use <b>Blind</b> mode for calculation proper: after the first move the picture stops updating and you must carry the position yourself.')
drill('#/puzzles/long', 'Puzzles three moves deep', 'Then the same set in Blind mode.', 'wN')
drill('#/puzzles/verylong/blind', 'Blind: four moves or more', 'The board freezes after the first move.', 'bB')

# =============================================================================================
chapter('visualisation', 'Visualisation', 'What "seeing ahead" actually rests on, and the small daily drills for it.', 12)

quote(W_CH, 'Following a brief exposure to pieces on a chessboard, skilled chess players', 'was significantly reduced.', loc='Chase & Simon, 1973')
quote(W_BF, 'While blindfold chess has been recommended in moderation by many sources', 'a significant health hazard.')
points([
    ('Seeing ahead rests mostly on <b>knowing patterns</b>, not on a photographic gift: masters remember real positions far better than novices, but random ones barely better. So solving many typical positions is itself visualisation training.', [W_CH, W_DG]),
    ('Research on blindfold players points the same way: "the crucial attributes of blindfold chess players are their acquired knowledge and their ability to carry out visuo-spatial operations in the mind\'s eye."', [W_BF]),
    ('Dan Heisman is reported to separate <b>board vision</b> (seeing quickly what is on the board now) from <b>visualisation</b> (seeing positions that are not on the board yet), and to recommend timed counting drills for the first.', ['heisman']),
    ('Board-geometry drills — naming a square\'s colour, finding squares by name, shortest knight routes, blindfold puzzles — are what ChessDojo\'s visualisation course is reported to use; Lichess has an official coordinates trainer. No titled source was found saying which rating should do them; treat them as a two-minute warm-up, not the main work.', ['chessdojo']),
    ('Full blindfold games are recommended "in moderation" and mostly to stronger players; the lightest version found in the sources is the blindfold puzzle.', [W_BF, 'tisdall']),
])
quote('cap', 'To give a fixed line of play would be folly.', 'is what will count.', loc='Part I, ch. II, §14')
drill('#/vision', 'Board Vision sprints', 'Square colours, coordinates, knight hops, lines without a board.', 'bB')
drill('#/puzzles/mate2/blind', 'Blind mates in two', 'The gentlest blindfold exercise: one move you cannot see.', 'wN')

# =============================================================================================
chapter('tactical-motifs', 'The tactical motifs', 'The handful of patterns behind almost every combination, each with a definition and a puzzle set.', 15)

quote(W_TAC, 'Tactics are usually contrasted with strategy', 'strategy concerning long-term play.')
def g(text):
    return verbatim(W_GL, text)


table(['Motif', 'Definition (Wikipedia, Glossary of chess)', 'Practise'], [
    ['Fork', g('A simultaneous attack by a single piece on two (or more) of the opponent\'s pieces (or other direct target, such as a mate threat).'), '<a href="#/puzzles/fork">Fork puzzles</a>'],
    ['Double attack', g('Two attacks made with one move: these attacks may be made by the same piece (in which case it is a fork); or by different pieces, for example in a discovered attack when the moved piece also makes a threat.'), '<a href="#/puzzles/discovered">Discovered-attack puzzles</a>'],
    ['Pin', g('When a piece is attacked but cannot legally move, because doing so would expose the player\'s own king to the attack ("absolute pin"); or when a piece is attacked and can legally move out of the line of attack, but such a move would expose a more valuable piece (or an unprotected piece) to capture ("relative pin").'), '<a href="#/puzzles/pin">Pin puzzles</a>'],
    ['Skewer', g('An attack on a valuable piece, compelling it to move to avoid capture and thus expose a less valuable piece which can then be taken.'), '<a href="#/puzzles/skewer">Skewer puzzles</a>'],
    ['Discovered attack', g('An attack made by a queen, rook, or bishop when another piece or pawn moves out of its way.'), '<a href="#/puzzles/discovered">Discovered-attack puzzles</a>'],
    ['Double check', g('A check delivered by two pieces at the same time. A double check necessarily involves a discovered check.'), '<a href="#/puzzles/doublecheck">Double-check puzzles</a>'],
    ['Undermining', g('A tactic (also known as "removal of the guard") in which a defensive piece is captured, leaving one of the opponent\'s pieces undefended or underdefended.'), '<a href="#/puzzles/removedefender">Capture-the-defender puzzles</a>'],
    ['Overloaded piece', g('A piece that has too many defensive duties. An overloaded piece can sometimes be deflected, or required to abandon one of its defensive duties.'), '<a href="#/puzzles/deflection">Deflection puzzles</a>'],
    ['Deflection', g('A decoy tactic that involves luring an enemy piece away from a good square; typically, away from a square on which it defends another piece or threat.'), '<a href="#/puzzles/deflection">Deflection puzzles</a>'],
    ['Trapped piece', g('A piece is said to be "trapped" when it is en prise and cannot escape its capture in any way'), '<a href="#/puzzles/trapped">Trapped-piece puzzles</a>'],
    ['Back-rank mate', g('A checkmate delivered by a rook or queen along a back rank from which the mated king is unable to move because it is blocked by friendly pieces (usually pawns) or squares under attack on the player\'s second rank.'), '<a href="#/puzzles/backrank">Back-rank puzzles</a>'],
    ['Zwischenzug', g('An "in-between" move, or an intermezzo, played before an expected reply.'), '<a href="#/puzzles/intermezzo">In-between-move puzzles</a>'],
], cites=[W_GL])
h2('All built on co-ordination')
quote('cap', 'This combination is rather long and has many variations', 'brought to bear against a weak point.', loc='Part I, ch. I, §4')
solve('r3qrk1/1pp2ppp/p1np4/3Q4/8/P2B1N2/1PP2PPP/3R2K1 w - - 0 1', 'Bxh7+ Kxh7 Qh5+ Kg8 Ng5', src='cap',
      title='Capablanca, Example 15: "a very frequent type of combination"', prompt='White is the exchange and a pawn behind. Bishop, queen and knight are all aimed at one point.',
      explain='Black cannot stop mate at [[K R 7=>h7]] except by sacrificing the Queen by [[Q - K 5=>...Qe4]], which would leave White with a Q for a R.', check=False)
points([
    ('Heisman\'s list of the seeds of tactical destruction, as reported: loose pieces, pieces that can be attacked by something cheaper, a weak back rank, pieces lined up on one file or diagonal, squares open to a knight fork, overworked defenders, an exposed king. When you see one in the enemy camp, look for a tactic; when you see one in yours, fix it.', ['heisman']),
])
drill('#/puzzles', 'All puzzle themes', '4,481 positions from the Lichess database, by motif.', 'wN')
