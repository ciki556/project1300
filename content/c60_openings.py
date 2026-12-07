"""Part: Openings. Sources: Capablanca §6-8 (public domain), Wikipedia opening articles; the selection follows the owner's own games."""
from booklib import *
from c00_sources import wp, PROFILE, F, O, rec, pl

part('opening-basics', 'Opening principles and what you face', 'Not lines to memorise — the reasons behind the first moves, and a sound answer to what your opponents play.')

W_OP, W_DAN, W_SM, W_FL, W_2K, W_IT = wp('Chess opening'), wp('Danvers Opening'), wp("Scholar's mate"), wp('Fried Liver Attack'), wp('Two Knights Defense'), wp('Italian Game')
W_KG, W_LON, W_CHI, W_QG, W_PHI, W_SCA = wp("King's Gambit"), wp('London System'), wp('Chigorin Defense'), wp("Queen's Gambit"), wp('Philidor Defence'), wp('Scandinavian Defense')
W_SIC, W_FR, W_PIRC, W_LEG, W_4K = wp('Sicilian Defence'), wp('French Defence'), wp('Pirc Defence'), wp('Légal Trap'), wp('Four Knights Game')

# =============================================================================================
chapter('opening-principles', 'What the first ten moves are for', 'Capablanca explains an opening move by move. Every move has a reason you can check for yourself.', 18)

quote('cap', 'The main thing is to develop the pieces quickly.', 'accomplishes so much.', loc='Part I, ch. I, §6',
      subs=[('1 P - K 4 or 1 P - Q 4', '1.e4 or 1.d4')])
line(chess.STARTING_FEN,
     '1. e4 e5 2. Nf3 {This is both an attacking and a developing move.} Nc6 {This developing move at the same time defends the King\'s Pawn.} '
     '3. Nc3 Nf6 {These moves are of a purely developing nature.} '
     '4. Bb5 {It is generally advisable not to bring this Bishop out until one Knight is out, preferably the King\'s Knight. The Bishop could also have been played to [[B 4=>c4]], but it is advisable whenever possible to combine development and attack.} '
     'Bb4 {Black replies in the same manner, threatening a possible exchange of Bishop for Knight with [[Kt x P=>...Nxe4]] to follow.} '
     '5. O-O {an indirect way of preventing [[5...B x Kt=>5...Bxc3]], which more experience or study will show to be bad. At the same time the Rook is brought into action in the centre, a very important point.} '
     'O-O {Black follows the same line of reasoning.} '
     '6. d3 d6 {These moves have a two-fold object, viz.: to protect the King\'s Pawn and to open the diagonal for the development of the Queen\'s Bishop.} '
     '7. Bg5 {A very powerful move, which brings us to the middle-game stage, as there is already in view a combination to win quickly by [[Kt - Q 5=>Nd5]].}',
     title='Capablanca, Example 17: the Four Knights, explained', src='cap',
     cap=f'This is also the opening you meet most: {O["knights_black"]} of your games as Black and {O["knights_white"]} as White went into the Three or Four Knights.')
quote('cap', 'First, the complete development of the opening has taken only seven moves.', 'As a rule, eight should be enough.)')
quote('cap', 'The strategical principles expounded above are the same for all the openings', 'before bringing out the Bishops.')
h2('The centre')
quote('cap', 'The four squares, K 4 and Q 4 on each side respectively, are the centre', 'invariably ensures the initiative.', loc='§7',
      subs=[('K 4 and Q 4 on each side respectively', 'e4, d4, e5 and d5')])
quote(W_OP, 'Control of the center: At the start of the game', 'cramping effect on the opponent.')
h2('Pieces before pawns; king to safety')
quote('cap', 'The student is warned against playing Pawns in preference to pieces', 'commonly indulged in by beginners.',
      subs=[('P - K R 3 and P - Q R 3', 'h3 (…h6) and a3 (…a6)')])
quote(W_OP, 'Development: One of the main aims of the opening', 'Rapid mobilization is considered key.')
quote(W_OP, 'King safety: The king is somewhat exposed in the middle of the board.', 'reduce his vulnerability.')
points([
    ('<b>Develop quickly</b> — "Get them into play as fast as you can." Complete development should take about eight moves.', ['cap', W_OP]),
    ('<b>Knights before bishops</b>, and no piece twice "unless it is essential in order to obtain either material advantage or to secure freedom of action".', ['cap']),
    ('<b>Fight for the centre</b> — "No violent attack can succeed without controlling at least two of these squares".', ['cap', W_OP]),
    ('<b>Pieces in preference to pawns</b>; no early h3/a3 without a reason.', ['cap']),
    ('<b>The queen stays home at first</b> — "The queen, and to a lesser extent the rooks, are not usually played to a central position until later in the game".', [W_OP]),
    ('<b>Combine development with a threat</b> whenever you can — that is how the initiative is kept.', ['cap']),
], title='The rules, with their sources')
note('When your opponent breaks one of these rules, that is your cue. The next chapter is organised that way: what the opponent is trying, which principle it bends, and the developing move that answers it.')

# =============================================================================================
chapter('opening-map', 'Meeting what you actually face', 'Built from your own games: the openings your opponents choose, what they want, and a sound reply to each.', 30)

note(f'The selection follows your {O["games"]} rapid and blitz games. As Black you faced 1.e4 in {O["black_e4"]} games and 1.d4 in {O["black_d4"]["n"]}, and you answer 1.e4 with 1…e5; as White you opened 1.e4 in {O["white_e4"]} of {O["white"]} games. '
     f'Your weakest results are against 1.d4 ({pl(O["black_d4"]["w"], "win")}, {pl(O["black_d4"]["l"], "loss")}) and, as White, against 1…d6 and 1…g6 ({pl(O["vs_d6g6"]["w"], "win")}, {pl(O["vs_d6g6"]["l"], "loss")}).')

h2('As Black · 1.e4 e5 2.Qh5 — the early queen')
quote(W_DAN, 'The Danvers Opening violates a conventional opening principle', 'occupies the knight\'s best square.')
line(chess.STARTING_FEN,
     '1. e4 e5 2. Qh5 Nc6 {Black defends the e-pawn and prepares to meet 3.Bc4 with 3...Qe7 or 3...g6.} '
     '(2... g6 3. Qxe5+ {Also losing is 2...g6?? 3.Qxe5+, winning a rook and pawn.}) '
     '3. Bc4 g6 (3... Nf6 4. Qxf7# {ed: Scholar\'s mate.}) 4. Qf3 Nf6 5. Ne2 {White is not worse, but also has no advantage.} Bg7',
     title='The main line against 2.Qh5', src=W_DAN, orient='black')
quote(W_SM, 'It is used almost exclusively by beginners.', 'the attacker\'s position usually worsens.')
drill('#/spar/wayward-queen', 'Spar: the bot plays 2.Qh5', 'You met this in 5 games.', 'bN')

h2('As Black · 3.Bc4 and the knight jump to g5')
quote(W_IT, 'White develops the bishop to the active square c4', 'or 3...Nf6 (the Two Knights Defense).')
quote(W_2K, 'The Two Knights is a more aggressive continuation than the Giuoco Piano', 'which avoids the 4.Ng5 line.')
line(chess.STARTING_FEN,
     '1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. Ng5 d5 5. exd5 Na5 (5... Nxd5 {Black\'s move 5...Nxd5?! is risky (5...Na5 is generally considered best).} 6. Nxf7 Kxf7 7. Qf3+ Ke6 8. Nc3) 6. Bb5+ c6 7. dxc6 bxc6',
     title='Two Knights: 4.Ng5 and the Fried Liver', src=W_FL, orient='black',
     intro='White\'s move 4.Ng5 is an aggressive attacking line against the Two Knights.')
points([
    ('If you do not want to learn the 4.Ng5 lines, play <b>3…Bc5</b>: the Giuoco Piano "avoids the 4.Ng5 line" altogether, because the queen still guards g5.', [W_2K, W_IT]),
    ('If you play 3…Nf6 and White jumps in, the move to remember is <b>5…Na5</b>, not the natural recapture: after 5…Nxd5 "White has a strong attack".', [W_FL, W_2K]),
])
drill('#/spar/fried-liver', 'Spar: defend against 4.Ng5', '', 'bN')
drill('#/spar/italian', 'Spar: the Italian with 3.Bc4', 'Your most common position as Black: 10 games.', 'bN')

h2('As Black · 2.f4 — the King\'s Gambit')
quote(W_KG, 'White offers a pawn to divert Black\'s e-pawn from the center.', 'or the Classical Defense (2...Bc5).')
line(chess.STARTING_FEN, '1. e4 e5 2. f4 d5 3. exd5 (3. fxe5 Qh4+ 4. g3 Qxe4+ {as 3.fxe5 Qh4+ 4.g3 Qxe4+ wins White\'s rook.}) exf4',
     title='Hitting back in the centre: 2…d5', src=W_KG, orient='black',
     intro='The Falkbeer Countergambit is named after the 19th-century Austrian master Ernst Falkbeer. It begins 1.e4 e5 2.f4 d5.')
note(f'You have met 2.f4 {O["kg"]["n"]} times and answered 2…d6 {O["kg_d6"]} times and 2…Nc6 {O["kg_nc6"]} times. '
     '2…d6 is the "timid move" Capablanca criticises in the next section. '
     'All three of the replies Wikipedia lists — taking the pawn, 2…d5, or 2…Bc5 — either win material or develop a piece; and 2.f4 has weakened White\'s king, which is why …Qh4+ keeps appearing.')
drill('#/spar/kings-gambit', 'Spar: the King\'s Gambit', '', 'bN')

h2('As Black · 1.d4 and the London System')
quote(W_LON, 'In addition to these moves, in the standard system', 'reinforced again by c3.')
quote(W_LON, "Black's most common response to the system involves playing c5 and Qb6", "undefended pawn).")
line(chess.STARTING_FEN, '1. d4 d5 2. Nf3 Nf6 3. Bf4 c5 4. e3 Nc6 5. c3 Qb6 {ed: the b2-pawn lost its defender when the bishop left c1. Stockfish rates this position as level.}',
     title='The standard recipe: …c5 and …Qb6', src=W_LON, orient='black')
quote(W_CHI, 'The Chigorin Defense violates several classical principles', 'piece pressure on the center.')
note(f'In {O["d4_nc6"]} of your {O["black_d4"]["n"]} games against 1.d4 a knight went to c6 within your first three moves, in front of the c-pawn; you played …c5 in the first five moves {O["d4_c5"]} time{"s" if O["d4_c5"] != 1 else ""}.'
     ' Wikipedia\'s comment above is about the same idea in the Queen\'s Gambit: playable, but "the c-pawn is blocked". '
     'In queen\'s-pawn openings the c-pawn is Black\'s lever against the centre, so the simpler habit is <b>…c5 first, then …Nc6</b>. This is your worst opening by results; it is worth ten sparring games.')
quote(W_QG, 'It is traditionally described as a gambit because White appears to sacrifice the c-pawn', 'without incurring a disadvantage.')
drill('#/spar/london', 'Spar: the London System', '', 'bN')
drill('#/spar/queens-gambit', 'Spar: the Queen\'s Gambit', '', 'bN')

h2('As White · 2…d6 — the Philidor')
quote(W_PHI, 'The solid move 2...d6 defends Black\'s pawn on e5.', 'in the centre with 3.d4.')
line(chess.STARTING_FEN,
     '1. e4 e5 2. Nf3 d6 {A timid move. Black assumes a defensive attitude at once. On principle the move is wrong. In the openings, whenever possible, pieces should be moved in preference to Pawns.} '
     '3. d4 {White takes the offensive immediately and strives to control the centre so as to have ample room to deploy his forces.} Nd7 '
     '4. Bc4 h6 {Black is forced to pay the penalty of his previous move. Such a move on Black\'s part condemns by itself any form of opening that makes it necessary.} '
     '5. Nc3 Ngf6 6. Be3 Be7 7. Qe2 {It should be noticed that White does not Castle yet.} c6 8. Rd1 Qc7 9. O-O {With this last move White completes his development, while Black is evidently somewhat hampered.}',
     title='Capablanca, Example 18: how to treat 2…d6', src='cap')
line(chess.STARTING_FEN,
     '1. e4 e5 2. Nf3 d6 3. d4 Bg4 {A bad move, which violates one of the principles set down, according to which at least one Knight should be developed before the Bishops are brought out, and also because it exchanges a Bishop for a Knight, which in the opening is generally bad, unless there is some compensation.} '
     '4. dxe5 Bxf3 (4... dxe5 5. Qxd8+ Kxd8 6. Nxe5 {ed: Capablanca: "4...P x P loses a Pawn."}) 5. Qxf3 dxe5 6. Bc4 Qf6 (6... Nf6 7. Qb3 {If [[Kt - B 3=>...Nf6]]; [[Q - Q Kt 3=>Qb3]] wins a Pawn.}) 7. Qb3 b6 8. Nc3 c6',
     title='Capablanca, Example 19: the pin that does not work', src='cap')
note(f'You have met 2…d6 {O["philidor"]["n"]} times ({pl(O["philidor"]["w"], "win")}, {pl(O["philidor"]["l"], "loss")}).'
     ' Capablanca\'s answer and Wikipedia\'s are the same move: 3.d4, at once.')
drill('#/spar/philidor', 'Spar: the Philidor', '', 'bN')

h2('As White · 1…d5 — the Scandinavian')
quote(W_SCA, 'The goal of the Scandinavian is to prevent White from controlling the center', 'spend another tempo moving the queen')
note(f'Your games split cleanly here: after 2.exd5 you have {pl(O["scandi_exd5"]["w"], "win")} and {pl(O["scandi_exd5"]["l"], "loss")} from {O["scandi_exd5"]["n"]} games; after 2.Nc3, which lets Black push on with …d4, {pl(O["scandi_nc3"]["w"], "win")} and {pl(O["scandi_nc3"]["l"], "loss")} from {O["scandi_nc3"]["n"]}. '
     'Take the pawn, then develop the knight to c3 with a gain of time on the queen — the tempo idea from the chapter on lines.')
drill('#/spar/scandinavian', 'Spar: the Scandinavian', '', 'bN')

h2('As White · 1…d6 / 1…g6, the Sicilian, the French')
quote(W_PIRC, 'In hypermodern fashion, Black allows White to establish a centre', 'plans to undermine it later.')
quote(W_SIC, 'By advancing the c-pawn two squares, Black asserts control over the d4-square', 'the fight for the centre of the board.')
quote(W_FR, 'Black usually plays ...c5 soon after', 'gaining space on the queenside.')
points([
    (f'<b>Against 1…d6 and 1…g6: take the centre you are offered.</b> Black "allows White to establish a centre with pawns on d4 and e4" — so play 2.d4, develop behind the pawns, and castle. You have answered 2.Nf3 in {O["d6g6_nf3"]} of {O["vs_d6g6"]["n"]} games and score {pl(O["vs_d6g6"]["w"], "win")} against {pl(O["vs_d6g6"]["l"], "loss")}.', [W_PIRC, 'cap', 'your-games']),
    ('<b>Against the Sicilian and the French: know where Black will strike.</b> The Sicilian fights for d4; the French attacks your centre with …c5. Keep d4 defended and finish development before anything else.', [W_SIC, W_FR, 'cap']),
])
drill('#/spar/pirc', 'Spar: 1…d6 and 1…g6 set-ups', '', 'bN')
drill('#/spar/sicilian', 'Spar: the Sicilian', '', 'bN')

# =============================================================================================
chapter('opening-traps', 'Four traps worth knowing', 'Each one punishes a broken principle. Know them so you can spring them — and not walk into them.', 12)

quote('cap', 'I shall now give a few positions or traps to be avoided in the openings', 'beginners are often caught.', loc='Part I, ch. I, §8')
solve('r2qkbnr/ppp2pp1/2np3p/4p3/2BPP1b1/2N2N2/PPP2PPP/R1BQK2R w KQkq - 0 1', 'dxe5 Nxe5 Nxe5 Bxd1 Bxf7+ Ke7 Nd5#', src='cap', check=False,
      title='Capablanca, Example 20: the queen sacrifice', prompt='White to move. The knight on f3 is pinned to the queen — or is it?',
      explain='Black should have recaptured with the Pawn.')
quote(W_LEG, 'The Legal Trap or Blackburne Trap (also known as Legal Mate) is a chess opening trap', 'if Black accepts the sacrifice.')
line('rn1qkbnr/ppp1pppp/8/8/2B3b1/2N2N2/PPPP1PPP/R1BQK2R b KQkq - 0 1', '1... Nf6 2. Bxf7+ Kxf7 3. Ne5+ Kg8 4. Nxg4',
     title='Capablanca, Example 21: the bishop on g4 is loose', src='cap', orient='white',
     intro='Black, having the move, should play [[P - K 3=>...e6]]. But suppose he plays [[Kt - K B 3=>...Nf6]] instead, then comes--')
quote('cap', 'But White\'s move in the text secures an immediate material advantage', 'speculative advantage in position.')
line(chess.STARTING_FEN, '1. e4 e5 2. Qh5 Nc6 3. Bc4 Nf6 4. Qxf7#', title='Scholar\'s mate', src=W_SM,
     intro='In all variations, the basic idea is the same: the queen and bishop combine in a simple mating attack, occurring on f7 for White or on f2 for Black.')
line(chess.STARTING_FEN, '1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. Ng5 d5 5. exd5 Nxd5 6. Nxf7 Kxf7 7. Qf3+ Ke6 8. Nc3',
     title='The Fried Liver', src=W_FL,
     intro='After 6...Kxf7, play usually continues 7.Qf3+ Ke6 (7...Kg8?? leads to a mate in 3 after 8.Bxd5+ while other moves immediately lose the knight on d5) 8.Nc3 (diagram).')
points([
    ('All four turn on f7 (or f2): "protected only by the king" at the start of the game.', [W_IT, 'cap']),
    ('Two of the four also turn on a loose bishop on g4. A pin against the queen is not a pin if the pinned piece can move with check or mate.', ['cap', W_LEG]),
    ('Capablanca\'s advice on taking the material: "the beginner at any rate should never miss such an opportunity for the sake of a speculative advantage in position."', ['cap']),
])
drill('#/puzzles/f2f7', 'Puzzles: attacking f2 / f7', '', 'wN')

# =============================================================================================
# Sparring line-ups
T_PRINC = ('Develop a piece with every move, knights before bishops, and castle; complete development in about eight moves.', ['cap'])
spar_group('You are Black — after 1.e4 e5', 'The lines your opponents choose most, from your own games.')
spar('wayward-queen', 'Early queen: 2.Qh5', 'b', 'e4 e5 Qh5', freq=rec(O['qh5'], False), chapter='opening-map',
     book={'e4 e5 Qh5 Nc6': 'Bc4', 'e4 e5 Qh5 Nc6 Bc4 g6': 'Qf3', 'e4 e5 Qh5 Nc6 Bc4 g6 Qf3 Nf6': 'Ne2', 'e4 e5 Qh5 Nc6 Bc4 Nf6': 'Qxf7#',
           'e4 e5 Qh5 g6': 'Qxe5+', 'e4 e5 Qh5 Nf6': 'Qxe5+', 'e4 e5 Qh5 Nc6 Bc4 Qe7': 'Nf3', 'e4 e5 Qh5 d6': 'Bc4'},
     start='The queen attacks e5 and eyes f7. Defend with developing moves.',
     tips=[('The queen sortie "violates a conventional opening principle by developing the queen too early, subjecting it to attack and loss of tempo."', [W_DAN]),
           ('Main line: 2…Nc6 3.Bc4 g6 4.Qf3 Nf6. "Also losing is 2...g6?? 3.Qxe5+, winning a rook and pawn."', [W_DAN])])
spar('italian', 'Italian Game: 3.Bc4', 'b', 'e4 e5 Nf3 Nc6 Bc4', freq=rec(O['italian']), chapter='opening-map',
     tips=[('The bishop on c4 "attacks Black\'s pawn on f7, protected only by the king. Black usually responds with 3...Bc5 (the Giuoco Piano) or 3...Nf6 (the Two Knights Defense)."', [W_IT]),
           ('3…Bc5 "avoids the 4.Ng5 line".', [W_2K]), T_PRINC])
spar('fried-liver', 'Two Knights: 4.Ng5', 'b', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5', chapter='opening-map',
     book={'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5': 'exd5', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5': 'Nxf7', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Nxd5 Nxf7 Kxf7': 'Qf3+',
           'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Na5': 'Bb5+', 'e4 e5 Nf3 Nc6 Bc4 Nf6 Ng5 d5 exd5 Na5 Bb5+ c6': 'dxc6'},
     start='f7 is attacked twice. One move defends properly.',
     tips=[('"Black\'s move 5...Nxd5?! is risky (5...Na5 is generally considered best)."', [W_FL]),
           ('After 4…d5 5.exd5 Na5 6.Bb5+ c6 7.dxc6 bxc6 "Black gambits a pawn for a lead in development."', [W_2K])])
spar('four-knights', 'Four Knights: 3.Nc3', 'b', 'e4 e5 Nf3 Nc6 Nc3', freq=f"{O['knights_black']} games as Black", chapter='opening-principles',
     tips=[('Capablanca\'s Example 17 is this opening: 3…Nf6 4.Bb5 Bb4 5.O-O O-O 6.d3 d6 — "These moves are of a purely developing nature."', ['cap']),
           ('"The Four Knights often leads to quiet positional play".', [W_4K])])
spar('ruy-lopez', 'Ruy Lopez: 3.Bb5', 'b', 'e4 e5 Nf3 Nc6 Bb5', freq=rec(O['ruy']), chapter='opening-principles', tips=[T_PRINC])
spar('kings-gambit', 'King\'s Gambit: 2.f4', 'b', 'e4 e5 f4', freq=rec(O['kg']), chapter='opening-map',
     book={'e4 e5 f4 exf4': 'Nf3', 'e4 e5 f4 d5': 'exd5', 'e4 e5 f4 Bc5': 'Nf3', 'e4 e5 f4 d6': 'Nf3'},
     tips=[('"A downside to the King\'s Gambit is that it weakens White\'s own king\'s position. Black can also decline the gambit, usually by the Falkbeer Countergambit (2...d5) or the Classical Defense (2...Bc5)."', [W_KG]),
           ('After 2…d5, "3.fxe5 Qh4+ 4.g3 Qxe4+ wins White\'s rook."', [W_KG])])
spar('vienna', 'Vienna / Bishop\'s Opening: 2.Nc3 and Bc4', 'b', 'e4 e5 Nc3', freq=f"2.Nc3 in {O['vienna']} games, 2.Bc4 in {O['bishops']}", chapter='opening-principles',
     book={'e4 e5 Nc3 Nc6': 'Bc4', 'e4 e5 Nc3 Nf6': 'Bc4'}, tips=[T_PRINC])
spar_group('You are Black — after 1.d4', f"Your weakest area by results: {pl(O['black_d4']['w'], "win")}, {pl(O['black_d4']['l'], "loss")}.")
spar('london', 'London System: Bf4', 'b', 'd4 d5 Bf4', freq='1.d4: ' + rec(O['black_d4']), chapter='opening-map',
     book={'d4 d5 Bf4 c5': 'e3', 'd4 d5 Bf4 Nf6': 'e3', 'd4 d5 Bf4 Nc6': 'e3', 'd4 d5 Bf4 c5 e3 Nc6': 'c3', 'd4 d5 Bf4 Nf6 e3 c5': 'c3', 'd4 d5 Bf4 c5 e3 Nc6 c3 Qb6': 'Qb3'},
     tips=[('"Black\'s most common response to the system involves playing c5 and Qb6 (pressuring White\'s now undefended pawn)."', [W_LON]),
           ('A knight on c6 in front of the c-pawn means "the c-pawn is blocked" — play …c5 first.', [W_CHI])])
spar('queens-gambit', 'Queen\'s Gambit: 2.c4', 'b', 'd4 d5 c4', chapter='opening-map',
     book={'d4 d5 c4 e6': 'Nc3', 'd4 d5 c4 dxc4': 'e3', 'd4 d5 c4 c6': 'Nf3', 'd4 d5 c4 Nc6': 'Nf3', 'd4 d5 c4 dxc4 e3 b5': 'a4'},
     tips=[('"Black cannot retain the pawn without incurring a disadvantage."', [W_QG]),
           ('"2...e6 is Black\'s classical main reply"; "2...c6, the Slav Defense, is the main alternative".', [W_QG])])
spar_group('You are White — defences to 1.e4')
spar('philidor', 'Philidor: 2…d6', 'w', 'e4 e5 Nf3 d6', freq=rec(O['philidor']), chapter='opening-map',
     tips=[('"A timid move. Black assumes a defensive attitude at once." Capablanca answers 3.d4: "White takes the offensive immediately and strives to control the centre".', ['cap']),
           ('"White\'s usual response is to immediately challenge Black in the centre with 3.d4."', [W_PHI])])
spar('petrov', 'Petrov: 2…Nf6', 'w', 'e4 e5 Nf3 Nf6', freq=rec(O['petrov'], False), chapter='opening-principles', tips=[T_PRINC])
spar('scandinavian', 'Scandinavian: 1…d5', 'w', 'e4 d5', freq=rec(O['scandi'], False), chapter='opening-map',
     book={'e4 d5 exd5': 'Qxd5', 'e4 d5 Nc3': 'd4', 'e4 d5 exd5 Qxd5 Nc3': 'Qa5', 'e4 d5 e5': 'c5'},
     tips=[('"After 2...Qxd5 3.Nc3 Black must spend another tempo moving the queen".', [W_SCA]),
           (f"Your own record: 2.exd5 — {pl(O['scandi_exd5']['w'], "win")}, {pl(O['scandi_exd5']['l'], "loss")} in {O['scandi_exd5']['n']} games; 2.Nc3 — {pl(O['scandi_nc3']['w'], "win")}, {pl(O['scandi_nc3']['l'], "loss")} in {O['scandi_nc3']['n']}.", ['your-games'])])
spar('sicilian', 'Sicilian: 1…c5', 'w', 'e4 c5', freq=rec(O['sicilian'], False), chapter='opening-map',
     tips=[('"By advancing the c-pawn two squares, Black asserts control over the d4-square and begins the fight for the centre of the board."', [W_SIC]), T_PRINC])
spar('french', 'French: 1…e6', 'w', 'e4 e6 d4 d5', freq=rec(O['french'], False), chapter='opening-map',
     tips=[('"Black usually plays ...c5 soon after, attacking White\'s pawn centre and gaining space on the queenside."', [W_FR]), T_PRINC])
spar('pirc', 'Pirc / Modern: 1…d6, 1…g6', 'w', 'e4 d6 d4 Nf6 Nc3 g6', freq=rec(O['vs_d6g6']), chapter='opening-map',
     tips=[('"In hypermodern fashion, Black allows White to establish a centre with pawns on d4 and e4, but plans to undermine it later."', [W_PIRC]),
           ('Take the centre with 2.d4, develop behind it, and castle.', ['cap'])])
spar_group('Free game')
spar('free-white', 'From the starting position — you are White', 'w', '', tips=[T_PRINC])
spar('free-black', 'From the starting position — you are Black', 'b', '', tips=[T_PRINC])
