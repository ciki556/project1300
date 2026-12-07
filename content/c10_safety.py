"""Part: Stop blundering. Sources: Wikipedia (Blunder, Glossary, Time trouble, de Groot, Kotov), Edward Lasker (public domain);
modern coaches are cited as reported, not quoted."""
from booklib import *
from c00_sources import wp, PROFILE, F, O, rec, pl

part('safety', 'Stop blundering', 'The fastest rating points available to you: a short check before every move.')

W_BL, W_GL, W_TT = wp('Blunder (chess)'), wp('Glossary of chess'), wp('Time trouble')
W_DG, W_KO, W_BR, W_TA, W_CM = wp('Adriaan de Groot'), wp('Alexander Kotov'), wp('Back-rank checkmate'), wp('Savielly Tartakower'), wp('Candidate move')

# =============================================================================================
chapter('why-games-are-lost', 'Why games are lost at this level', 'Not openings, not strategy: pieces left hanging and threats that were never looked at.', 10)

quote(W_BL, 'In chess, a blunder is a critically bad mistake', 'is an important skill in chess.')
quote(W_BL, 'Especially among amateur and novice players', 'simple tactical errors.')
quote(W_TA, 'The blunders are all there on the board', 'next-to-last mistake.', loc='quotations attributed to Tartakower')
note(f'Your own games say the same. Of your {F["losses"]} rapid losses on chess.com, {F["lossesUnder25"]} were over inside 25 moves; {F["mated"]} ended in checkmate and {F["resigned"]} in resignation; '
     f'and in the typical loss you still had about {F["clockMedianLeft"]}% of your clock. In {F["blownLeads"]} of them you had been at least a piece ahead at some point. '
     'The time to look was there — the look was not. (Computed from your games; see Home.)')
points([
    ('Dan Heisman, whose beginner column Wikipedia credits for the checks–captures–threats principle, is reported as putting it this way: most games between lower-rated players are won, or could be won, on tactics — so piece safety comes before everything else.', ['heisman', W_BL]),
    ('"Beginners are more likely to succumb to back-rank checkmate, as they are more likely to miss threats in general."', [W_BR]),
    ('No reliable published statistics were found for exactly what decides games under 1400; the numbers above from your own games are better evidence for you than anything in print.', ['your-games']),
])
h2('It happens to world champions too')
quote(W_BL, 'What qualifies as a blunder rather than a normal mistake', 'might be called a blunder.')
solve('1rb2r1k/1p1n2q1/p2Q2p1/P2Npn1p/2P1N2P/6P1/1R3PB1/1R5K w - - 0 36', 'Ng5 Nxd6', lead=True, src=W_BL,
      title='Petrosian – Bronstein, Candidates Tournament 1956', cap='A future World Champion, in a winning position.',
      prompt='Black to move after 36.Ng5. What did White overlook?',
      explain='he overlooked that the queen was en prise, played 36.Ng5?? and resigned after 36...Nxd6.')
solve('8/5p1k/2p3p1/3p1PQp/3P3P/4PPK1/8/1q6 w - - 0 69', 'Kf4 Qb8#', lead=True, src=W_BL,
      title='Beliavsky – Johannessen, Linares 2002', prompt='Black to move after 69.Kf4.',
      explain='Alexander Beliavsky played 69.Kf4??, however, overlooking the response 69...Qb8#.')
solve('5N1k/q5p1/7p/4P3/pp2Q3/8/1P4PP/2b4K b - - 0 34', 'Qe3 Qh7#', lead=True, src=W_BL,
      title='Deep Fritz – Kramnik, Bonn 2006', cap='The reigning World Champion allows mate in one.', prompt='White to move after 34...Qe3.',
      explain='ed: 34...Kg8 would have held. Nobody is immune — the difference between players is how often it happens.')
drill('#/puzzles/hanging', 'Hanging-piece puzzles', 'Take what is left en prise — 160 positions from real games.', 'bP')

# =============================================================================================
chapter('safety-check', 'The safety check', 'A four-step routine before every move. This chapter is the one to turn into a habit.', 20)

h2('The words for it')
table(['Term', 'Definition (Wikipedia, Glossary of chess)'], [
    ['hanging', verbatim(W_GL, 'Unprotected and exposed to capture. A hanging piece may also be said to be en prise.')],
    ['en prise', verbatim(W_GL, 'En prise describes a piece or pawn exposed to a material-winning capture by the opponent. This is either a hanging piece, an undefended pawn, a piece attacked by a less valuable attacker, or a piece or pawn defended insufficiently.')],
    ['loose piece', verbatim(W_GL, 'A piece vulnerable to opponent attacks because it is undefended and cannot easily be withdrawn or supported.')],
    ['forcing move', verbatim(W_GL, 'A move that presents a threat and limits the opponent\'s responses.')],
    ['luft', verbatim(W_GL, 'Space made for a castled king to give it a flight square to prevent a back-rank mate. Usually luft is made by moving a pawn on the second rank in front of the king.')],
], cites=[W_GL])

h2('The routine')
points([
    ('<b>1. What does the opponent\'s last move do?</b> All of it — what it attacks, what it stops defending, what it opens. Heisman\'s first question after every opponent move is reported as: what are <i>all</i> the things that move does?', ['heisman', W_BL]),
    ('<b>2. Your candidates: checks, captures, threats.</b> "In particular, checks, captures, and threats need to be considered at each move." Look at your forcing moves first, then at quiet ones.', [W_BL, W_CM, 'hertan']),
    ('<b>3. Is it safe?</b> For the move you want to play, list the opponent\'s checks, captures and threats <i>after</i> it. Heisman calls skipping this step "Hope Chess": moving, and only then finding out whether you can cope with the reply. His book <i>Is Your Move Safe?</i> is built entirely on this question.', ['heisman', W_BL]),
    ('<b>4. The last look.</b> Decide — then, before your hand moves, look once more with a beginner\'s eyes: is there a mate in one, is anything simply hanging? Kotov passes this on as Blumenfeld\'s rule; in his day you wrote the move down first, which the rules no longer allow.', [W_BL, 'kotov-tlg']),
], title='Four questions, every move')
quote(W_BL, 'One technique formerly recommended to avoid blunders', 'before being written down.')
quote(W_DG, 'Four stages in the task of choosing the next move were noted.', 'results of the investigation were valid.')
note('Step 4 is the "proof phase" de Groot observed in strong players. Online there is no scoresheet, so the equivalent is a fixed pause with your hand off the mouse. '
     'In the Sparring room, the blunder alarm does this check for you after the fact — use it to find out how often you skip it.')

h2('Loose pieces drop off')
points([
    ('Grandmaster John Nunn\'s reminder, as reported from <i>Secrets of Practical Chess</i>: <b>LPDO — "Loose Pieces Drop Off."</b> Undefended pieces are what tactics feed on. Keep yours protected; notice the opponent\'s.', ['nunn-spc', W_GL]),
    ('The same idea from a different direction: GM Lars Bo Hansen\'s first rule for playing when short of time is "to ensure that pieces remain protected".', [W_TT]),
    ('IM Jeremy Silman\'s habit for a player who keeps hanging things, as reported: defend any piece or pawn that has gone beyond your third rank unless you are certain it cannot be exploited.', ['silman-hanging']),
])
drill('#/safety/loose', 'Drill: find the loose pieces', 'Click every undefended piece on the board.', 'bP')

h2('Before you move a piece, ask what it was guarding')
solve('8/pp2R2p/3BBkb1/3P1p2/7p/8/PP1rr2P/5R1K w - - 0 32', 'Bb4 Rxh2+ Kg1 Rdg2#', lead=True, src=W_BL,
      title='Chigorin – Steinitz, World Championship 1892, game 23', cap='White is a piece up and needs only to hold still.',
      prompt='Black to move after 32.Bb4. Punish it.',
      explain='his bishop is forced to stay on d6 to protect both the rook on e7 and the pawn on h2.')
solve('5rnr/1p4k1/p1pp3p/5qp1/3P4/5N1P/PPP1QPP1/R1B3K1 w - - 0 23', 'Qe7+ Nxe7', lead=True, src=W_BL,
      title='Bacrot – Inarkiev, Baku 2008', cap='"Is it safe?" applies to checks as well.', prompt='Black to move after 23.Qe7+.',
      explain='Both players calmly wrote down the move. Bacrot then realized that his queen was under attack by the black knight and resigned.')

h2('The back rank')
quote(W_BR, 'In chess, a back-rank checkmate (also known as a corridor mate)', 'on the second rank.')
solve('r1r3k1/p4ppp/1pb5/q7/2Q5/1P1R4/P1B2PPP/3R1K2 w - - 0 1', 'Qxc6 Rxc6 Rd8+ Rxd8 Rxd8#', src=W_BR, check=False,
      title='A piece for nothing', prompt='White to move. The bishop on c6 is defended — or is it?',
      explain='ed: the rook on c8 cannot leave the back rank. A weak back rank turns defended pieces into loose ones.')
solve('8/7R/2r5/8/P3n3/R7/3nk1PP/6K1 w - - 0 39', 'Ra1 Nf3+ gxf3 Rg6+ Kh1 Nf2#', lead=True, src=W_BL,
      title='Korchnoi – Karpov, World Championship 1978, game 17', cap='Time trouble and no luft.',
      prompt='Black to move after 39.Ra1. Find the mate.',
      explain='Karpov, playing Black, is threatening a back-rank mate with 39...Rc1#. Korchnoi could have prevented this by moving his g-pawn')
drill('#/safety', 'Drill: Safe or blunder?', 'A move is proposed. Decide before you would play it — then prove it.', 'bP')
drill('#/puzzles/backrank', 'Back-rank puzzles', '', 'wR')

# =============================================================================================
chapter('counting', 'Counting: is the capture safe?', 'Edward Lasker\'s "matter of elementary arithmetic" — and the four ways it goes wrong.', 25)

quote('edl', 'It will be found a little later that a single pawn may suffice', 'impetuous plans of attack.', loc='ch. II, Hints for beginners')
quote('edl', 'Let us master a simple device that makes most combinations easy', 'at a material disadvantage.')
diagram('4r2k/ppqnr1p1/2nbp2p/8/5P2/1P1N1N2/PB1QR1PP/4R1K1 b - - 0 1', title='Edward Lasker, Diagram 4', src='edl', orient='black', arrows='Ge6e5',
        text='ed: Black to move wants to play …e5. Count the attackers and defenders of e5 before you read on.')
quote('edl', 'It is Black\'s move, and we will suppose he wishes to play', 'without any fear.',
      subs=[('P-K4', '…e5'), ('P-K4', '…e5'), ('P-K4', '…e5'), ('at K4', 'on e5'), ('the KP', 'the e-pawn')])
quote('edl', 'Therefore: in any combination which includes a number of exchanges on one square', 'the latter must never be forgotten.')
line('4r1k1/2p1r1pp/1p1n1p2/8/4P3/2P3N1/PPB3PP/3R1K2 b - - 0 1', '1... Nxe4 2. Nxe4 Rxe4 3. Bxe4 Rxe4',
     title='Edward Lasker, Diagram 5: three attackers, two defenders — and still wrong', src='edl', orient='black',
     intro='If Black were to play [[KtxP=>...Nxe4]] in the following position, because the pawn at [[K 5=>e4]] is attacked three times, and only supported twice, it would be an obvious miscalculation, for the value of the defending pieces is smaller.')
note('Count what comes off: Black takes a pawn, a knight and a bishop (7 points) and gives a knight and a rook (8). '
     'The number of attackers is only half the sum; the order and value of the pieces is the other half. '
     'This is what the glossary means by a piece "attacked by a less valuable attacker" being en prise even when it is defended.')

h2('Four ways the arithmetic is upset')
quote('edl', 'Chess would be an easy game if all combinations could be tested', 'being exchanged or sacrificed.')
line('2r2rk1/p4ppp/1pbR1n2/2p5/4P3/1BP2N2/1P3PPP/4R1K1 b - - 0 1', '1... Nxe4 2. Rxc6 {fails on account of [[R X B=>Rxc6]]; this leaves the Knight unprotected, and White wins two pieces for his Rook.} Rxc6 3. Rxe4',
     title='1. A defender is exchanged off (Diagram 6)', src='edl', orient='black',
     intro='ed: e4 is attacked twice (knight, bishop) and defended once. Black takes…')
line('8/6pk/bp5p/2pPn3/2P5/4N1B1/P6P/K7 b - - 0 1', '1... Nxc4 2. d6 Bb5 3. Nxc4',
     title='2. A defender is forced away (Diagram 7)', src='edl', orient='black',
     intro='A second important case, in which our simple calculation is of no avail, occurs in a position where one of the defending pieces is forced away by a threat, the evasion of which is more important than the capture of the unit it defends.')
quote('edl', 'In Diagram 7, for instance, Black may not play', 'and the Knight would be lost.',
      subs=[('KtxP', '…Nxc4'), ('P- Q6', 'd6'), ('Kt4 or B1', 'b5 or c8')])
solve('2b1qr1k/4n1pp/pN6/2R1N3/2Q5/8/P5PP/6K1 w - - 0 1', 'Nxc8 Nxc8 Rxc8 Qxc8 Nf7+ Kg8 Nh6+ Kh8 Qg8+ Rxg8 Nf7#', src='edl',
      title='3. A defender is tied to something bigger (Diagram 8)', prompt='White to move. The bishop on c8 is defended three times. Take it anyway — and finish the job.',
      explain='ed: the black queen is tied to f7 because of the smothered mate. Edward Lasker: "a peculiar mating threat, which occurs not infrequently in practical play".')
line('r1b1k2r/pp3npp/2pn4/8/4PN2/6B1/PP4PP/RN3RK1 b kq - 0 1', '1... Nxe4 2. Re1 Bf5 3. Nc3 Nd6 4. Rxe4+ Nxe4 5. Re1',
     title='4. A defender is pinned (Diagram 12)', src='edl', orient='black',
     intro='In Diagram 12 it seems at first sight as if Black could play [[KtxP=>...Nxe4]]: although White can pin the Knight with [[R-K1=>Re1]] and then attack it once more with his Knight, Black would appear to have sufficient protection available, with his Kt and B.')
quote('edl', 'But White can, by a simple sacrifice, bring the slumbering R', 'into sudden action:', subs=[('R at R1', 'rook on a1')])
note('Stockfish check on Diagram 12: the exchange Lasker describes does happen — White gets two pieces for a rook — but Black has won a pawn first, and the engine rates the final position as level. '
     'So his example shows the mechanism (a pinned piece does not defend), not a losing blunder. The other four examples lose material exactly as he says.')
quote('edl', 'These illustrations will be sufficient to give the beginner', 'in the fire of practical experience.')
points([
    ('Dan Heisman is reported to rank counting as the second level of tactics — after simple hanging pieces and before forks and pins — and to say that players under about 1400 lose many games to it. That matches Edward Lasker\'s decision in 1915 to teach it before anything else.', ['heisman', 'edl']),
    ('Lasker\'s lines were replayed and checked with Stockfish. In Diagrams 5, 6, 7 and 8 the "obvious" capture costs material exactly as he says; Diagram 12 ends level (see the note above).', ['stockfish', 'edl']),
])
drill('#/safety/count', 'Drill: checks & captures', 'Count every forcing move in the position.', 'bP')
drill('#/puzzles/removedefender', 'Puzzles: capture the defender', '', 'wN')

# =============================================================================================
chapter('time-management', 'Time in a 10-minute game', 'You are losing with three-quarters of your clock unused. Spend it on the check.', 12)

quote(W_TT, 'In chess played with a time control, time trouble', 'poor time management in time pressure.')
note(f'Time trouble is not your problem — the opposite is. In your rapid losses that ended in mate or resignation, the median clock at the end showed {F["clockMedianLeft"]}% of your time left, '
     f'and {F["lossesWithHalfClock"]} of {F["lossesTimed"]} such games ended with more than half of it unused; you lost on time {F["flagged"]} time{"s" if F["flagged"] != 1 else ""} in {F["losses"]} losses. '
     'Ten minutes over a 30-move game is 20 seconds a move. A four-question safety check takes less than that.')
points([
    ('The goal, as reported from Heisman: use <i>almost all</i> of your time by the end of the game. Moving too fast and moving too slowly are both errors.', ['heisman']),
    ('Spend unevenly: quick, principled moves when nothing is happening; real time when pieces are in contact or the king is in danger. Reported in almost the same terms from Heisman (decide non-critical moves quickly and critical ones slowly) and from GM Avetik Grigoryan\'s clock-as-budget method.', ['heisman', 'grigoryan']),
    ('In simple positions, "spending large amounts of time in simple positions on non-forcing matters is often excessive."', [W_TT]),
    ('Think on the opponent\'s time: "work out a provisional response to each of the opponent\'s moves on the opponent\'s time."', [W_TT]),
    ('If you do run short: "ensure that pieces remain protected, avoid unnecessary pawn moves, and avoid analyzing unnecessary tactics."', [W_TT]),
    ('When the <i>opponent</i> is short of time, do not start rushing yourself — least of all when you are winning: the barrage technique "is inadvisable in a winning position where a player should focus on winning on the board."', [W_TT]),
])
h2('The long think that ends in a blunder')
quote(W_KO, 'he described a situation when a player thinks very hard', 'often a blunder.', loc='"Kotov syndrome"')
points([
    ('Heisman\'s remedy, as reported, is a pair of "triggers" for when to stop thinking: either you have shown which move is best, or you have not — and good time management says play the best move you have found so far.', ['heisman']),
])
h2('A budget for 10 minutes, no increment')
note('This arithmetic is mine, built on the rule of thumb Heisman is reported to give (about 20% of your time for the first 15 moves of a normal opening): '
     '<b>moves 1–15:</b> about 2 minutes in total — known moves, principles, 5–10 seconds each. '
     '<b>Middlegame:</b> about 5–6 minutes — this is where your games are decided; allow yourself 20–40 seconds when pieces are in contact, and two or three longer thinks. '
     '<b>Keep 2 minutes</b> in reserve for the ending, because 10+0 has no increment. '
     'If you finish a game with more than three minutes left and you lost, the review question is simply: on which moves should that time have gone?')
drill('#/spar', 'Practise with the clock and the blunder alarm', 'Sparring room: 10 minutes each.', 'bN')
