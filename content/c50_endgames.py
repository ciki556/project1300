"""Part: Endgames. Sources: Capablanca (public domain), Wikipedia endgame articles, tablebase-checked."""
from booklib import *
from c00_sources import wp, PROFILE, F, O, rec, pl

part('endgames', 'Endgames', 'Your stated weak spot — and the part of chess where exact knowledge pays most.')

W_END, W_KPK, W_OPP, W_KEY = wp('Chess endgame'), wp('King and pawn versus king endgame'), wp('Opposition (chess)'), wp('Key square')
W_LUC, W_PHI, W_STALE = wp('Lucena position'), wp('Philidor position'), wp('Stalemate')

# =============================================================================================
chapter('endgames-first', 'Why the endgame comes first', 'What changes when the pieces come off, and the short list of positions you need by 1300.', 12)

quote('cap', 'The first thing a student should do, is to familiarise', 'some of the simple mates.', loc='Part I, ch. I')
quote(W_END, 'The line between the middlegame and the endgame is often not clear', 'restrict the movement of the enemy king.')
quote(W_END, 'Alburt and Krogius give three characteristics of an endgame:', 'rarely in other stages of the game.')
note(f'Your own games agree with this order of study. In your rapid games on chess.com you have drawn by stalemate {F["stalemates"]} times and by '
     f'"insufficient material" {F["insufficient"]} times, and in {F["drawsWhileAhead"]} draws you finished at least a rook ahead. Those are half-points that the basic '
     'checkmates in the next chapter turn into wins. (Statistics computed from your games — see Home.)')
h2('How much an extra pawn is worth')
quote(W_END, 'Max Euwe and Walter Meiden give these five generalizations:', 'they are as powerful as a rook.')
h2('The positions to know')
points([
    ('<b>The basic checkmates</b> — king and queen, king and rook. Capablanca starts his book with them, before anything else.', ['cap']),
    ('<b>King and pawn against king</b> — "one of the most important and fundamental endgames, other than the basic checkmates … since most other endgames have the potential of reducing to this type of endgame via exchanges of pieces."', [W_KPK]),
    ('<b>The opposition and key squares</b> — the two ideas that decide king-and-pawn endings.', [W_OPP, W_KEY, 'cap']),
    ('<b>The Lucena and Philidor positions</b> — "Most rook and pawn versus rook endgames reach either the Lucena position … or the Philidor position … if played accurately."', [W_LUC, W_PHI]),
    ('For going deeper, the standard modern courses are Silman\'s <i>Complete Endgame Course</i>, which is arranged by rating class, and de la Villa\'s <i>100 Endgames You Must Know</i>. They were not available while this site was built; their positions are quoted in the Wikipedia articles used here.', [W_LUC, 'silman-ece', 'delavilla']),
])
drill('#/endgames', 'Open the Endgame Trainer', 'Every position from these chapters, to be played out against perfect defence.', 'wK')

# =============================================================================================
chapter('basic-mates', 'The basic checkmates', 'King and rook, king and queen — Capablanca\'s first lesson, with the stalemate traps that have already cost you half-points.', 20)

h2('Rook and king against king')
quote('cap', 'EXAMPLE 1.--The ending Rook and King against King.', 'last line on any side of the board.', loc='Part I, ch. I, §1')
line('7k/8/8/8/8/8/8/R6K w - - 0 1',
     '1. Ra7 {In this position the power of the Rook is demonstrated by the first move, [[R - R 7=>Ra7]], which immediately confines the Black King to the last rank} Kg8 '
     '2. Kg2 {The combined action of King and Rook is needed to arrive at a position in which mate can be forced. The general principle for a beginner to follow is to keep his King as much as possible on the same rank, or, as in this case, file, as the opposing King.} Kf8 '
     '3. Kf3 Ke8 4. Ke4 Kd8 5. Kd5 {When, in this case, the King has been brought to the sixth rank, it is better to place it, not on the same file, but on the one next to it towards the centre.} Kc8 '
     '(5... Ke8 6. Kd6 Kf8 {the Black King will ultimately be forced to move in front of the White King and be mated by [[R - R 8=>Ra8]]} 7. Ke6 Kg8 8. Kf6 Kh8 9. Kg6 Kg8 10. Ra8#) '
     '6. Kd6 {Not [[K - B 6=>Kc6]], because then the Black King will go back to [[Q 1=>d8]] and it will take much longer to mate. If now the King moves back to [[Q 1=>d8]], [[R - R 8=>Ra8]] mates at once.} Kb8 '
     '7. Rc7 Ka8 8. Kc6 Kb8 9. Kb6 Ka8 10. Rc8# {It has taken exactly ten moves to mate from the original position.}',
     title='Capablanca, Example 1', cap='Step through it; the comments are Capablanca\'s own words.', src='cap', expect='win')
quote('cap', 'Since the Black King is in the centre of the board, the best way to proceed', 'but to one side of the other King.', loc='Example 2',
      subs=[('1 K - K 2, K - Q 4; 2 K - K 3', '1.Ke2 Kd5 2.Ke3')])
quote('cap', 'It should be noticed how often the White King has moved next to the Rook', 'the mobility of the opposing King.')
quote('cap', 'It has taken eleven moves to mate, and, under any conditions', 'proper handling of his pieces.')
play('8/8/8/4k3/8/8/8/4K2R w - - 0 1', side='w', goal='mate', title='Your turn: Capablanca, Example 2', cap='King in the centre. He needed eleven moves.', src='cap',
     task='Mate with king and rook. Bring your king up beside the enemy king; use the rook to take ranks away.')

h2('Queen and king against king')
quote('cap', 'EXAMPLE 4.--We now come to Queen and King against King.', 'accomplished in under ten moves.', loc='Part I, ch. I, §1')
line('8/8/8/4k3/8/8/8/4K2Q w - - 0 1',
     '1. Qc6 {A good way to begin is to make the first move with the Queen, trying to limit the Black King\'s mobility as much as possible.} Kd4 '
     '2. Kd2 {Already the Black King has only one available square} Ke5 3. Ke3 Kf5 4. Qd6 Kg5 (4... Kg4 5. Qg6+) 5. Qe6 Kh4 (5... Kh5 6. Kf4) 6. Qg6 Kh3 7. Kf3 Kh2 8. Qg2# '
     '{In this ending, as in the case of the Rook, the Black King must be forced to the edge of the board; only the Queen being so much more powerful than the Rook, the process is far easier and shorter.}',
     title='Capablanca, Example 4', src='cap', expect='win')
quote('cap', 'These are the three elementary endings and in all of these the principle is the same.', 'at least two Rooks are required.')

h2('The trap: stalemate')
quote(W_STALE, 'Stalemate is a situation in chess where the player whose turn it is to move', 'draw the game rather than lose.')
quote('cap', 'In all endings of this kind, care must be taken not to drift into a stale mate.', 'drift into a stale mate.')
diagram('7k/5Q2/8/8/8/8/8/K7 b - - 0 1', title='The classic queen stalemate', marks='Rg8 Rg7 Rh7',
        text='ed: Black to move has no legal move and is not in check: draw. The queen a knight\'s move from the cornered king takes every square. With the queen, always check that the lone king still has a move — unless it is mate.')
play(gen='KQK', side='w', goal='mate', title='Drill: queen mate from a random position', task='Mate with king and queen — without stalemating. A new position every time you restart.')
play(gen='KRK', side='w', goal='mate', title='Drill: rook mate from a random position', task='Mate with king and rook. Capablanca: "it should be done in under twenty" moves.')
drill('#/endgames', 'More mating drills in the Endgame Trainer', 'Includes the two-rook "ladder".', 'wK')

# =============================================================================================
chapter('king-and-pawn', 'King and pawn against king', 'When one extra pawn wins and when it does not: king in front, the opposition, key squares, the rule of the square.', 30)

quote(W_KPK, 'The chess endgame with a king and a pawn versus a king is one of the most important', 'so checkmate can be forced.')
h2('Capablanca\'s rule: the king goes in front')
quote('cap', 'The gain of a Pawn is the smallest material advantage', 'then the game cannot be won.', loc='Part I, ch. I, §2')
line('8/8/8/8/4k3/8/3KP3/8 w - - 0 1',
     '1. e3 Ke5 2. Kd3 Kd5 {This is a very important move. Any other move would lose, as will be shown later. As the Black King cannot be kept close up to the Pawn, it must be brought as far forward as possible and, at the same time, in front of the White King.} '
     '3. e4+ Ke5 4. Ke3 Ke6 5. Kf4 Kf6 {Again the same case. As the White King comes up, the Black King must be kept in front of it, since it cannot be brought up to the Pawn.} '
     '6. e5+ Ke6 7. Ke4 Ke7 8. Kd5 Kd7 9. e6+ Ke7 10. Ke5 Ke8 11. Kd6 Kd8 {If now White advances the Pawn, the Black King gets in front of it and White must either give up the Pawn or play [[K - K 6=>Ke6]], and a stale mate results.} '
     '12. e7+ Ke8 13. Ke6 {ed: stalemate — draw.}',
     title='Capablanca, Example 5: the defence', src='cap', expect='draw',
     intro='The position is drawn, and the way to proceed is for Black to keep the King always directly in front of the Pawn, and when it cannot be done, as for instance in this position because of the White King, then the Black King must be kept in front of the White King.')
quote('cap', 'The whole mode of procedure is very important', 'too much stress on its importance.')
line('8/8/5k2/8/5K2/8/4P3/8 w - - 0 1',
     '1. Ke4 Ke6 {Black does not allow the White King to advance, therefore White is now compelled to advance his Pawn so as to force Black to move away. He is then able to advance his own King.} '
     '2. e3 Kf6 3. Kd5 Ke7 {If Black had played [[3...K - B 4=>3...Kf5]], then White would be forced to advance the Pawn to [[K 4=>e4]], since he could not advance his King without leaving Black the opportunity to play [[K - K 5=>...Ke4]], winning the Pawn.} '
     '4. Ke5 Kd7 5. Kf6 Ke8 {Now the White Pawn is too far back and it may be brought up within protection of the King.} '
     '6. e4 Kd7 {Now it would not do to play [[K - B 7=>Kf7]], because Black would play [[K - Q 3=>...Kd6]], and White would have to bring back his King to protect the Pawn.} '
     '7. e5 Ke8 8. Ke6 {[[P - K 6=>e6]] would make it a draw, as Black would then play [[K - B=>...Kf8]], and we would have a position similar to the one explained in connection with Example 5.} Kf8 '
     '9. Kd7 {King moves and the White Pawn advances to [[K 8=>e8]], becomes a Queen, and it is all over.} Kf7 10. e6+ Kf8 11. e7+ Kf7 12. e8=Q+',
     title='Capablanca, Example 6: the win', src='cap', expect='win',
     intro='In this position White wins, as the King is in front of his Pawn and there is one intervening square.')
quote('cap', 'The method to follow is to', 'essential to its own safety.', loc='Example 6')
play('8/8/5k2/8/5K2/8/4P3/8 w - - 0 1', side='w', goal='win', title='Your turn: win Example 6', src='cap')
play('8/8/8/8/4k3/8/3KP3/8 w - - 0 1', side='b', goal='draw', hold=14, title='Your turn: hold Example 5 as Black', src='cap',
     task='You are Black. Keep your king in front of the pawn — and when you cannot, in front of the white king.')

h2('The opposition')
quote(W_OPP, 'In chess, opposition (or direct opposition) is a situation', 'not always the best thing to do.')
diagram('8/1k6/8/1K6/1P6/8/8/8 w - - 0 1', title='Direct opposition', src=W_OPP,
        text='In this diagram, the player whose turn it is not to move has the opposition. If it is Black\'s turn to move, White has the opposition and wins.')
quote(W_OPP, 'In order to ensure correct play in situations like in the diagram', 'and the game drawn.')
play('8/1k6/8/1K6/1P6/8/8/8 b - - 0 1', side='w', goal='win', title='White has the opposition: win it', src=W_OPP)
play('8/1k6/8/1K6/1P6/8/8/8 w - - 0 1', side='b', goal='draw', hold=12, title='Black has the opposition: hold it', src=W_OPP,
     task='You are Black and it is White\'s move, so you have the opposition. Keep it.')

h2('Key squares: what the opposition is for')
quote(W_KPK, 'A key square is a square such that if White\'s king occupies it', 'accurate play is still required in order to promote the pawn.')
quote(W_KPK, 'Pawns other than rook pawns have a much better chance of promoting.', 'seventh and eighth ranks are key squares.')
diagram('8/8/8/8/8/6P1/2P5/8', title='Key squares: pawn on the second or third rank', marks='Gb4 Gc4 Gd4 Gf5 Gg5 Gh5', src=W_KPK,
        text='ed: green squares are the key squares for each pawn (three squares, two ranks ahead).')
diagram('8/8/8/6P1/2P5/8/8/8', title='Key squares: pawn on the fourth or fifth rank', marks='Gb6 Gc6 Gd6 Gf6 Gg6 Gh6 Gf7 Gg7 Gh7', src=W_KPK,
        text='ed: c4-pawn: b6, c6, d6. g5-pawn: six squares — f6, g6, h6 and f7, g7, h7.')
quote(W_KPK, 'Averbakh pointed out, however, that the opposition is a means to an end', 'then do so.')
solve('8/8/4k3/8/2PK4/8/8/8 w - - 0 1', 'Kc5', title='Opposition or key square?', src=W_KPK, expect='win',
      prompt='White to move. One king move wins; taking the opposition only draws.',
      explain='ed: 1.Kc5 heads for the key square b6. Wikipedia: "Taking the opposition by 1.Ke4 draws (as do any other moves)."')
line('5k2/8/8/8/8/2P5/8/3K4 w - - 0 1',
     '1. Kc2 (1. Kd2 Ke7 2. Kd3 Kd7 3. Kc4 Kc6 {taking the opposition (see below).}) Ke7 2. Kb3 Kd6 3. Kb4 Kc6 4. Kc4 {Opposition, and Black is in zugzwang.} Kd6 5. Kb5',
     title='Any key square, by any route (Drtina, 1908)', src=W_KPK, expect='win',
     intro='It is important that White wins if he gets his king to any key square and the path to a key square is not always direct. For instance, in the diagram, the key squares for White are b5, c5, and d5; however, Black can prevent the white king from reaching a key square directly.')
play('5k2/8/8/8/8/2P5/8/3K4 w - - 0 1', side='w', goal='win', title='Your turn: reach a key square', src=W_KPK)

h2('The rule of the square')
quote(W_KPK, 'The most basic rule applies when the pawn can queen unassisted by its king.', 'so the pawn queens.')
diagram('8/8/8/8/5P2/k7/8/K7 b - - 0 1', title='The square of the f-pawn', marks='Yb4 Yc4 Yd4 Ye4 Yb5 Yb6 Yb7 Yb8 Yc8 Yd8 Ye8 Yf8 Yf7 Yf6 Yf5', arrows='Ga3b4', src=W_KPK,
        text='ed: the yellow outline is the 5×5 square. Black to move steps into it with …Kb4 and catches the pawn; White to move pushes and the king is too late.', expect='draw')
play('8/8/8/8/5P2/k7/8/K7 b - - 0 1', side='b', goal='draw', hold=6, title='Your turn: catch the pawn', src=W_KPK, task='You are Black. Step into the square and stop the pawn.')

h2('The rook pawn is different')
quote(W_KPK, 'A rook pawn (on the a-file or h-file) has much less chance of promoting', 'the pawn cannot queen.')
h2('Summary')
quote(W_KPK, 'Edmar Mednis gave these guidelines:', 'win in all normal circumstances.')
points([
    ('Capablanca and the modern references say the same thing in different words: Capablanca\'s rule that "the King should be in front of his Pawn, with at least one intervening square" is the key-square rule for a pawn on the second to fourth rank.', ['cap', W_KPK, W_KEY]),
    ('Every position in this chapter was checked against the seven-piece tablebase; all of Capablanca\'s and Wikipedia\'s verdicts hold.', ['lichess-tb']),
])

# =============================================================================================
chapter('pawn-endings', 'Pawn endings with more pawns', 'Capablanca\'s examples: two against one, the passed pawn, counting, "a unit that holds two", and the distant opposition.', 35)

quote(W_END, 'King and pawn endgames involve only kings and pawns on one or both sides.', 'simplifying into a pawn ending.')
quote(W_END, 'Unlike most positions, king and pawn endgames can usually be analyzed to a definite conclusion', 'Accuracy is most important in these endgames.')
h2('Two pawns against one')
line('5k2/6p1/4K1P1/5P2/8/8/8/8 w - - 0 1',
     '1. Kd7 (1. f6 Kg8 {ed: not 1...gxf6, which loses. Now 2.fxg7 Kxg7 draws, as do 2.f7+ Kf8 and 2.Ke7 gxf6 3.Kxf6 Kf8.}) Kg8 2. Ke7 Kh8 3. f6 gxf6 (3... Kg8 4. f7+ Kh8 5. f8=Q#) 4. Kf7 f5 5. g7+ Kh7 6. g8=Q+ Kh6 7. Qg6#',
     title='Capablanca, Example 7', src='cap', expect='win',
     intro='In this position White cannot win by playing [[1 P - B 6=>1.f6]], because Black plays, not [[P x P=>...gxf6]], which would lose, but [[1...K - Kt 1=>1...Kg8]]')
line('8/6p1/3k4/8/3K1PP1/8/8/8 w - - 0 1',
     '1. Ke4 Ke6 (1... g6 2. Kd4 Ke6 3. Kc5 Kf6 4. Kd6 Kf7 5. g5 Kg7 6. Ke7 Kg8 7. Kf6 Kh7 8. Kf7) 2. f5+ Kf6 3. Kf4 g6 {If this Pawn is kept back we arrive at the ending shown in Example 7.} '
     '4. g5+ Kf7 5. f6 Ke6 6. Ke4 Kf7 7. Ke5 Kf8 {White cannot force his Bishop\'s Pawn into Q (find out why), but by giving his Pawn up he can win the other Pawn and the game.} '
     '8. f7 Kxf7 9. Kd6 Kf8 10. Ke6 Kg7 11. Ke7 Kg8 12. Kf6 Kh7 13. Kf7 Kh8 14. Kxg6 Kg8 {There is still some resistance in Black\'s position. In fact, the only way to win is the one given here, as will easily be seen by experiment.} '
     '15. Kh6 (15. Kf6 Kh7 16. g6+ Kh8 {ed: draws.}) Kh8 16. g6 Kg8 17. g7 Kf7 18. Kh7 '
     '{This ending, apparently so simple, should show the student the enormous difficulties to be surmounted, even when there are hardly any pieces left, when playing against an adversary who knows how to use the resources at his disposal}',
     title='Capablanca, Example 8', src='cap', expect='win',
     intro='In the above position White can\'t win by [[1 P - B 5=>1.f5]]. Black\'s best answer would be [[P - Kt 3=>...g6]] draws.')
play('8/6p1/3k4/8/3K1PP1/8/8/8 w - - 0 1', side='w', goal='win', title='Your turn: win Example 8', src='cap')

h2('Which pawn to push; where to act')
quote('cap', 'White can win by advancing any of the three Pawns on the first move', 'has no Pawn opposing it.', loc='Example 9',
      drop=[])
play('8/6pp/3k4/8/3K1PPP/8/8/8 w - - 0 1', side='w', goal='win', title='Your turn: three against two (Example 9)', src='cap',
     task='Win. Capablanca\'s rule: advance the pawn that has no pawn opposing it.')
line('8/p6p/4k3/8/4K3/8/P5PP/8 w - - 0 1',
     '1. g4 {It is generally advisable to advance the Pawn that is free from opposition.} a5 {Black makes an advance on the other side, and now White considers whether or not he should stop the advance. In this case either way wins, but generally the advance should be stopped when the opposing King is far away.} '
     '2. a4 Kf6 3. h4 Ke6 {If [[3...K - Kt 3=>3...Kg6]], then simple counting will show that White goes to the other side with his King, wins the P at [[Q R 4=>a5]], and then Queens his single Pawn long before Black can do the same.} '
     '4. g5 Kf7 5. Kf5 Kg7 6. h5 Kf7 {If [[6...P - R 3=>6...h6]]; [[7 P - Kt 6=>7.g6]], and then the two Pawns defend themselves and White can go to the other side with his King, to win the other Pawn.} '
     '7. Ke5 {Now it is time to go to the other side with the King, win the Black Pawn and Queen the single Pawn.}',
     title='Capablanca, Example 10: pawns on both wings', src='cap', expect='win',
     intro='In these cases the general rule is to act immediately on the side where you have the superior forces.')

h2('A unit that holds two')
line('8/p5p1/7p/6k1/8/7K/PP5P/8 w - - 0 1',
     '1. a4 a5 {applying one of the cardinal principles of the high strategy of chess-- A unit that holds two.} 2. Kg2 Kf4 3. b4 axb4 4. a5 b3 5. a6 b2 6. a7 b1=Q 7. a8=Q Qe4+ 8. Qxe4+ Kxe4 '
     '{This brings the game to a position which is won by Black, and which constitutes one of the classical endings of King and Pawns.}',
     title='Capablanca, Example 22: the wrong pawn move', src='cap',
     intro='In the position shown above, White can draw by playing [[P - Kt 4=>b4]] according to the general rule that governs such cases, i.e. to advance the Pawn that is free from opposition.')
quote('cap', 'In this case one Pawn would hold two of the opponent\'s Pawns.', 'in the hands of a master.', loc='Part I, ch. II, §9')
line('8/6p1/7p/8/4k3/8/6KP/8 w - - 0 1',
     '1. Kg3 Ke3 2. Kg2 (2. Kg4 Kf2 3. h4 g6) Kf4 3. Kf2 Kg4 4. Kg2 Kh4 5. Kg1 Kh3 {The first part has been completed.} 6. Kh1 h5 7. Kg1 h4 {This ends the second part.} '
     '8. Kh1 {The third part will consist in timing the advance of the [[Kt P=>g-pawn]] so as to play [[P - Kt 6=>...g3]] when the White King is at [[R 1=>h1]].} g5 9. Kg1 g4 10. Kh1 g3 11. hxg3 (11. Kg1 g2) hxg3 12. Kg1 g2 13. Kf2 Kh2 '
     '{It is in this analytical way that the student should try to learn. He will thus train his mind to follow a logical sequence in reasoning out any position.}',
     title='Capablanca, Example 23: a classical ending, won in three stages', src='cap', expect='loss', orient='black',
     intro='In this position White\'s best line of defence consists in keeping his Pawn where it stands at [[R 2=>h2]]. As soon as the Pawn is advanced it becomes easier for Black to win.')
play('8/6p1/7p/8/4k3/8/6KP/8 w - - 0 1', side='b', goal='win', title='Your turn: win the classical ending as Black', src='cap',
     task='You are Black. Stage 1: king to h3 with the pawns untouched. Stage 2: h-pawn to h4. Stage 3: time …g3 for when the white king is on h1.')

h2('Making a passed pawn, and counting')
line('8/ppp4k/8/PPP5/8/8/8/7K w - - 0 1',
     '1. b6 axb6 (1... cxb6 2. a6 {If [[B P x P=>...cxb6]]; [[P - R 6=>a6]]}) 2. c6 bxc6 3. a6 {and as in this case the White Pawn is nearer to Queen than any of the Black Pawns, White will win.}',
     title='Capablanca, Example 24: the breakthrough', src='cap', expect='win',
     intro='In the above position the way of obtaining a passed Pawn is to advance the centre Pawn.')
line('8/p5kp/8/1P6/8/1K6/P7/8 w - - 0 1',
     '1. a4 h5 2. a5 h4 3. b6 axb6 {Now comes a little calculation. White can capture the Pawn, but if he does so, he will not, when Queening, command the square where Black will also Queen his Pawn. Therefore, instead of taking, he plays:} '
     '4. a6 h3 5. a7 h2 6. a8=Q {The student would do well to acquaint himself with various simple endings of this sort, so as to acquire the habit of counting, and thus be able to know with ease when he can or cannot get there first.}',
     title='Capablanca, Example 25: which pawn queens first?', src='cap', expect='win',
     intro='The first thing is to find out, by counting, whether the opposing King can be in time to stop the passed Pawn from Queening. When, as in this case, it cannot be done, the point is to count which Pawn comes in first.')

h2('The opposition at a distance')
quote('cap', 'When Kings have to be moved, and one player can, by force', 'is said to have the opposition.', loc='Part I, ch. II, §13')
quote('cap', 'In practice they are all one and the same.', '"has the opposition."')
quote('cap', 'In all simple forms of opposition,', 'the player who has the move has the opposition.')
line('4k3/8/8/1p5p/1P5P/8/8/4K3 w - - 0 1',
     '1. Ke2 {The proper way to begin is to move straight up.} Ke7 (1... Kd8 {Now if [[2 K - Q 3=>2.Kd3]], [[K - Q 2=>...Kd7]], or if [[2 K - K 3=>2.Ke3]], [[K - K 2=>...Ke7]], and Black obtains the opposition in both cases.} '
     '2. Kf3 {it is seen that in such cases when the opponent makes a so-called waiting move, you must advance, leaving a rank or file free between the Kings.} Ke7 3. Ke3 {which brings the position back to the first variation shown.}) '
     '2. Ke3 Ke6 3. Ke4 Kf6 {Now White can exercise the option of either playing [[K - Q 5=>Kd5]] and thus passing with his King, or of playing [[K - B 4=>Kf4]] and prevent the Black King from passing, thereby keeping the opposition. Mere counting will show that the former course will only lead to a draw, therefore White takes the latter course} '
     '4. Kf4 Kg6 (4... Ke6 5. Kg5) 5. Ke5 Kg7 {Now by counting it will be seen that White wins by capturing Black\'s Knight Pawn.}',
     title='Capablanca, Example 27: whoever moves, wins', src='cap', expect='win',
     intro='Whoever has the move wins. Notice that the Kings are directly in front of one another, and that the number of intervening squares is even.')
play('4k3/8/8/1p5p/1P5P/8/8/4K3 w - - 0 1', side='w', goal='win', title='Your turn: Example 27 as White', src='cap')
line('8/8/8/4p1p1/8/5P2/6K1/3k4 w - - 0 1',
     '1. Kh1 {The position of the Pawns does not permit White to draw by means of the actual or close opposition, hence he takes the distant opposition} '
     '(1. Kf1 Kd2 2. Kf2 Kd3 {and White cannot continue to keep the lateral opposition essential to his safety, because of his own Pawn at [[B 3=>f3]].}) '
     'Kd2 (1... g4 2. Kg2 {White does not play [[P x P=>fxg4]], because [[P - K 5=>...e4]] will win} Kd2 3. fxg4 e4 {and mere counting will show that both sides Queen, drawing the game.}) '
     '2. Kh2 Kd3 3. Kh3 Ke2 4. Kg2 Ke3 5. Kg3 Kd4 6. Kg4 {attacking the Pawn and forcing Black to play [[6... K - K 6=>6...Ke3]] when he can go back to [[Kt 3=>g3]] as already shown, and always keep the opposition.}',
     title='Capablanca, Example 28: the opposition as a defence', src='cap', expect='draw',
     intro='White is a Pawn behind and apparently lost, yet he can manage to draw as follows:')
quote('cap', 'If the student will now take the trouble to go back to the examples of King', 'in itself ensures the win.',
      drop=['[3]'])
drill('#/puzzles/pawnend', 'Pawn-endgame puzzles', 'Real game positions from the Lichess database.', 'wP')

# =============================================================================================
chapter('rook-endings', 'Rook endings: Lucena and Philidor', 'The two positions every rook-and-pawn ending is steering towards.', 25)

quote(W_END, 'Generally (but not always), if the defending king can reach the queening square', '"piece and pawn versus piece" endgames.')
h2('The Lucena position: building a bridge')
quote(W_LUC, 'The Lucena position is a position in chess endgame theory', 'they can forcibly win the game.')
line('1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1',
     '1. Rd1+ Ke7 2. Rd4 {It is important that the white rook go initially to the fourth rank if Black uses his most active defense: repeatedly checking the white king.} Ra1 '
     '3. Kc7 Rc1+ 4. Kb6 Rb1+ 5. Kc6 {Or 5.Ka6 Ra1+.} Rc1+ (5... Ke6 6. Rd6+ (6. Rd5 {there is a trap for White: if 6.Rd5?? (to build a bridge on the fifth rank) then 6...Rxb7! draws.} Rxb7) Ke7 7. Rd5 Rc1+ 8. Kb6 Rb1+ 9. Rb5) '
     '6. Kb5 Rb1+ 7. Rb4 {The black rook can no longer check the white king without exchanging rooks, and Black cannot prevent the pawn from queening. Aron Nimzowitsch described this way for White to shield their king and pawn with their rook as "building a bridge".}',
     title='The Lucena position', src=W_LUC, expect='win',
     intro='In the Lucena position, the side with the pawn has a winning method that always works for any pawn except a rook pawn (i.e. on the a- or h-file).')
play('1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1', side='w', goal='win', title='Your turn: build the bridge', src=W_LUC)

h2('The Philidor position: the third-rank defence')
quote(W_PHI, 'The Philidor position (or Philidor\'s position) is a chess endgame involving', 'positioning of the defending rook.')
quote(W_PHI, 'The diagram shows an example of Philidor\'s position.', 'keeping the opposing king off that rank.')
line('8/8/8/8/4pk2/R7/7r/4K3 b - - 0 1',
     '1... Rb2 (1... e3 2. Ra8 {If 1...e3, advancing the pawn immediately, then 2.Ra8 draws since Black\'s king cannot escape checks without losing the e-pawn}) 2. Rc3 Ra2 3. Rb3 e3 {There is little else for Black to try. If Black retreats the rook, the white king can advance, drawing easily.} '
     '4. Rb8 {Since now Black\'s king cannot move to e3, it is safe to move the rook away to the far end of the board (the defender\'s seventh or eighth rank).} '
     '(4. Rb4+ {Note that 4.Rb4+?? loses immediately to 4...Kf3 when Black will checkmate or force the exchange of rooks followed by ...Kf2 and promotion of the pawn.} Kf3) '
     'Kf3 5. Rf8+ Ke4 6. Re8+ {The black king cannot hide from the checks without giving up the pawn; nor can he approach the rook:} Kf4 7. Rf8+ Ke5 8. Re8+',
     title='The Philidor position', src=W_PHI, expect='draw', orient='white',
     intro='Black would like to get his king to the e3-square and threaten checkmate to force the white king away from the queening square of the pawn, e1. The white rook on the third rank prevents that.')
quote(W_PHI, 'So Black\'s only winning chance is to advance the pawn.', 'then check the opposing king from behind.')
play('8/8/8/8/4pk2/R7/7r/4K3 b - - 0 1', side='w', goal='draw', hold=14, title='Your turn: hold the Philidor position', src=W_PHI,
     task='You are White. Rook on the third rank until the pawn comes to e3 — then to the far end and check from behind.')
points([
    ('Both lines were checked against the tablebase: the Lucena position is a win, the Philidor position a draw, and the trap moves marked "??" in the text really do change the result.', ['lichess-tb', W_LUC, W_PHI]),
])
drill('#/puzzles/rookend', 'Rook-endgame puzzles', 'Real game positions from the Lichess database.', 'wR')

# =============================================================================================
# Endgame Trainer
trainer_group('Basic checkmates')
trainer('kq-random', 'Queen mate — random position', gen='KQK', goal='mate', about='A new position every time. Watch for stalemate.', cites=['cap'], chapter='basic-mates')
trainer('kr-random', 'Rook mate — random position', gen='KRK', goal='mate', about='Capablanca: it should be done in under twenty moves.', cites=['cap'], chapter='basic-mates')
trainer('krr-random', 'Two rooks — the ladder', gen='KRRK', goal='mate', about='"In order to force a mate without the aid of the King, at least two Rooks are required."', cites=['cap'], chapter='basic-mates')
trainer('kq-cap', 'Queen mate — Capablanca, Example 4', '8/8/8/4k3/8/8/8/4K2Q w - - 0 1', goal='mate', about='He mates in eight.', cites=['cap'], chapter='basic-mates')
trainer('kr-cap1', 'Rook mate — Capablanca, Example 1', '7k/8/8/8/8/8/8/R6K w - - 0 1', goal='mate', about='He mates in ten.', cites=['cap'], chapter='basic-mates')
trainer('kr-cap2', 'Rook mate — Capablanca, Example 2', '8/8/8/4k3/8/8/8/4K2R w - - 0 1', goal='mate', about='King in the centre: eleven moves.', cites=['cap'], chapter='basic-mates')
trainer_group('King and pawn against king')
trainer('kp-win', 'King in front of the pawn: win', '8/8/5k2/8/5K2/8/4P3/8 w - - 0 1', about='Capablanca, Example 6.', cites=['cap'], chapter='king-and-pawn')
trainer('kp-hold', 'King in front of the pawn: hold as Black', '8/8/8/8/4k3/8/3KP3/8 w - - 0 1', side='b', goal='draw', hold=14, about='Capablanca, Example 5.', cites=['cap'], chapter='king-and-pawn')
trainer('kp-opp-win', 'Win with the opposition', '8/1k6/8/1K6/1P6/8/8/8 b - - 0 1', about='Black is to move, so White has the opposition.', cites=[W_OPP], chapter='king-and-pawn')
trainer('kp-opp-hold', 'Hold with the opposition', '8/1k6/8/1K6/1P6/8/8/8 w - - 0 1', side='b', goal='draw', hold=12, about='White is to move, so you have the opposition.', cites=[W_OPP], chapter='king-and-pawn')
trainer('kp-keysq', 'Key square, not opposition', '8/8/4k3/8/2PK4/8/8/8 w - - 0 1', about='Only one first move wins.', cites=[W_KPK], chapter='king-and-pawn')
trainer('kp-route', 'Reach a key square by the long route', '5k2/8/8/8/8/2P5/8/3K4 w - - 0 1', about='Drtina, 1908.', cites=[W_KPK], chapter='king-and-pawn')
trainer('kp-square', 'Rule of the square: catch the pawn', '8/8/8/8/5P2/k7/8/K7 b - - 0 1', side='b', goal='draw', hold=6, about='Step into the square.', cites=[W_KPK], chapter='king-and-pawn')
trainer_group('Pawn endings')
trainer('pe-7', 'Two against one, on the edge', '5k2/6p1/4K1P1/5P2/8/8/8/8 w - - 0 1', about='Capablanca, Example 7. The obvious pawn push only draws.', cites=['cap'], chapter='pawn-endings')
trainer('pe-8', 'Two against one', '8/6p1/3k4/8/3K1PP1/8/8/8 w - - 0 1', about='Capablanca, Example 8.', cites=['cap'], chapter='pawn-endings')
trainer('pe-9', 'Three against two', '8/6pp/3k4/8/3K1PPP/8/8/8 w - - 0 1', about='Capablanca, Example 9: advance the pawn that has no pawn opposing it.', cites=['cap'], chapter='pawn-endings')
trainer('pe-10', 'Pawns on both wings', '8/p6p/4k3/8/4K3/8/P5PP/8 w - - 0 1', about='Capablanca, Example 10: act on the side where you have more.', cites=['cap'], chapter='pawn-endings')
trainer('pe-23', 'The classical ending, as Black', '8/6p1/7p/8/4k3/8/6KP/8 w - - 0 1', side='b', about='Capablanca, Example 23: win in three stages.', cites=['cap'], chapter='pawn-endings')
trainer('pe-24', 'The breakthrough', '8/ppp4k/8/PPP5/8/8/8/7K w - - 0 1', about='Capablanca, Example 24.', cites=['cap'], chapter='pawn-endings')
trainer('pe-25', 'Which pawn queens first?', '8/p5kp/8/1P6/8/1K6/P7/8 w - - 0 1', about='Capablanca, Example 25: count before you move.', cites=['cap'], chapter='pawn-endings')
trainer('pe-27', 'Distant opposition: win', '4k3/8/8/1p5p/1P5P/8/8/4K3 w - - 0 1', about='Capablanca, Example 27.', cites=['cap', W_OPP], chapter='pawn-endings')
trainer('pe-28', 'Distant opposition: save the game', '8/8/8/4p1p1/8/5P2/6K1/3k4 w - - 0 1', goal='draw', hold=14, about='Capablanca, Example 28: a pawn down, one move draws.', cites=['cap'], chapter='pawn-endings')
trainer_group('Rook endings')
trainer('re-lucena', 'Lucena: build the bridge', '1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1', about='The winning method in rook and pawn against rook.', cites=[W_LUC], chapter='rook-endings')
trainer('re-philidor', 'Philidor: third-rank defence', '8/8/8/8/4pk2/R7/7r/4K3 b - - 0 1', side='w', goal='draw', hold=14, about='The drawing method.', cites=[W_PHI], chapter='rook-endings')
