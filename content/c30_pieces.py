"""Part: What the pieces are worth. Sources: Capablanca §5 and §14, Wikipedia (Chess piece relative value, Chess strategy,
Exchange, The exchange, Outpost, Open file, Chess endgame), Edward Lasker."""
from booklib import *
from c00_sources import wp, PROFILE, F, O, rec, pl

part('pieces', 'What the pieces are worth', 'The point count, then the real question: what is this piece doing in this position?')

W_VAL, W_STR, W_EX, W_THEEX, W_OUT, W_OPEN, W_END = (wp('Chess piece relative value'), wp('Chess strategy'), wp('Exchange (chess)'),
                                                     wp('The exchange (chess)'), wp('Outpost (chess)'), wp('Open file'), wp('Chess endgame'))


def row(text):
    """A row of Wikipedia's valuation table, checked to be in the stored article, split into cells."""
    verbatim(W_VAL, text)
    return [c.strip() for c in text.strip('| ').split('|')]


# =============================================================================================
chapter('piece-values', 'The point count', 'Where 1-3-3-5-9 comes from, where the experts disagree, and the trade beginners get wrong.', 12)

quote(W_VAL, 'In chess, a relative value (or point value) is a numerical value', 'relative to all other pieces on the board.')
table(['Knight', 'Bishop', 'Rook', 'Queen', 'King (as a fighting piece)', 'Source', 'Year'], [
    ['3', '3', '5', '9', '—', 'Standard values (pawn = 1)', ''],
    row('| 3 | 3 | 5 | 9–10 | 4 | Lasker | 1934 |'),
    row('| 3.5 | 3.5 | 5.5 | 10 | | Euwe | 1944 |'),
    row('| 3 | 3.25 | 5 | 9 | ∞ | Fischer | 1972 |'),
    row('| 3 | 3.15 | 4.5 | 9 | | Kasparov | 1986 |'),
    row('| 3.25 | 3.25 | 5 | 9.75 | | Kaufman | 1999 |'),
    row('| 3.05 | 3.33 | 5.63 | 9.5 | | AlphaZero | 2020 |'),
    row('| 3.25 | 3.5 | 5 | 9.75 | | Kaufman | 2022 |'),
], cap='A selection from the table of published systems in Wikipedia, which lists more than twenty and gives a reference for each.', cites=[W_VAL])
quote(W_VAL, 'Piece values are valid for, and conceptually averaged over', 'will not happen.')
h2('Capablanca\'s version')
quote('cap', 'Before going on to the general principles of the openings', 'once the end-game stage is reached.', loc='Part I, ch. I, §5')
quote('edl', 'It is difficult to compare the relative value of the different pieces', 'two Rooks or three minor pieces.', loc='ch. II, footnote')
points([
    ('<b>Bishop against knight.</b> Capablanca: "the Bishop will prove the more valuable piece in most cases". The modern systems agree in direction — Fischer, Kasparov, AlphaZero and Kaufman\'s later figures all put the bishop a little above the knight — while the standard count and Edward Lasker treat them as equal.', ['cap', W_VAL, 'edl']),
    ('<b>Two bishops.</b> Capablanca: "two Bishops are almost always better than two Knights". Kaufman\'s conclusion in Wikipedia: "the paired bishops are an advantage … and this advantage increases in the endgame".', ['cap', W_VAL]),
    ('<b>Rook against minor piece.</b> Capablanca and Edward Lasker both put the rook at a minor piece plus one or two pawns; Wikipedia notes that although many tables show a 2-point gap, most theorists put the difference at about one and a half points.', ['cap', 'edl', W_VAL]),
    ('<b>Queen against two rooks.</b> Capablanca: "Two Rooks are slightly stronger than a Queen." Wikipedia\'s summary: equal in the middlegame, the rooks "somewhat more powerful" in the endgame.', ['cap', W_VAL]),
    ('<b>The king.</b> Capablanca: purely defensive in the middlegame, "an offensive piece once all the pieces are off the board". Wikipedia puts its fighting value in the endgame at "about four points" — more than a minor piece, less than a rook.', ['cap', W_VAL]),
], title='Where the sources agree and differ')

h2('The trade that looks equal and is not')
quote(W_VAL, 'Positions in which a bishop and knight can be exchanged for a rook and pawn are fairly common.', 'until the position is greatly simplified (i.e. late middlegame or endgame).')
line('r2q1rk1/1b1nppbp/p4np1/1pp1N3/3P4/1BN1P3/PP2QPPP/R1B2RK1 w - - 0 1', '1. Nxf7 Rxf7 2. Bxf7+ Kxf7',
     title='Six points for six — and a mistake', src=W_VAL, cap='Diagram credited in the article to Silman.',
     intro='This seems like an even exchange (6 points for 6 points), but it is not, as two minor pieces are better than a rook and pawn in the middlegame.')
quote(W_VAL, 'Minor pieces get into play earlier than rooks', 'until later in the game.')
note('This is the capture on f7 (or f2) with bishop and knight that turns up again and again below 1300. '
     'By the point count it is level; by every source above it favours the side that keeps the two pieces, as long as the middlegame lasts.')

# =============================================================================================
chapter('piece-activity', 'Reading what a piece is worth right now', '"The value of a piece can often be measured by the number of squares it commands." How to apply that to each piece.', 25)

quote(W_VAL, 'There are shortcomings of assigning each type of piece a single, static value.', 'greatly depends on the position.')
quote(W_VAL, 'World Correspondence Chess Champion Hans Berliner gives the following valuations', 'than that of a bad bishop.',
      drop=[])
note('Berliner\'s percentages are one researcher\'s estimates, but they put numbers on what the rest of this chapter says in words: '
     'open lines raise the value of bishops, rooks and queens; a closed position raises the knight; the edge of the board lowers it.')

h2('Knight against bishop — Capablanca')
quote('cap', 'It is generally thought by amateurs that the Knight is the more valuable piece', 'which the Knight is unable to return.', loc='Part I, ch. II, §14')
diagram('8/8/8/N2b4/8/8/8/8', title='Capablanca, Example 32: the bishop stalemates the knight', marks='Rb7 Rc6 Rc4 Rb3', src='cap',
        text='ed: every square the knight could go to (red) is covered by the bishop. A knight can never do this to a bishop.')
quote('cap', 'The weaker the player the more terrible the Knight is to him', 'as compared to the Bishop.')
diagram('4k3/3n4/2p5/1pPp4/pP1P4/P7/8/2B1K3 w - - 0 1', title='Capablanca, Example 33: when the knight is better', src='cap',
        text='This is about the only case when the Knight is more valuable than the Bishop.')
quote('cap', 'It is what is called a "block position,"', 'by the number of squares it commands.')
quote('cap', 'When the opponent has a Bishop, keep your Pawns', 'that of your own Bishop.')
diagram('4k3/3n1ppp/8/8/8/8/5PPP/2B1K3 w - - 0 1', title='Example 34: pawns on one side only', src='cap',
        text='In the following position the Pawns are on one side of the board, and there is no advantage in having either a Knight or a Bishop. The game should surely end in a draw.')
diagram('4k3/pppn1ppp/8/8/8/8/PPP2PPP/2B1K3 w - - 0 1', title='Example 35: pawns on both sides', src='cap',
        text='It is now preferable to have the Bishop, though the position, if properly played out, should end in a draw. The advantage of having the Bishop lies as much in its ability to command, at long range, both sides of the board from a central position as in its ability to move quickly from one side of the board to the other.')
diagram('4k3/pppn1p2/8/8/8/8/2P2PPP/2B1K3 w - - 0 1', title='Example 37: pawns on both sides and a passed pawn each', src='cap',
        text='Here is a position in which to have the Bishop is a decided advantage, since not only are there Pawns on both sides of the board, but there is a passed Pawn')
points([
    ('Wikipedia\'s summary of modern strategy matches Capablanca: "When bishops are blocked in by pawns, as seen in closed positions, knights are typically superior for their ability to hop over pawn chains. In open positions where bishops have good scope, knights are often inferior—outpost knights are a common exception."', [W_STR, 'cap']),
    ('Stockfish check: it rates Examples 34 and 35 as level, which matches Capablanca\'s "should end in a draw". But it also calls the block position of Example 33 level and gives the bishop only a small edge in Example 37 — so read his "excellent chances of winning" and "decided advantage" as judgements about which side is easier to play in practice, not as proven wins.', ['stockfish', 'cap']),
], title='Cross-check')

h2('The bishop\'s blind spot')
quote('cap', 'It is the greatest weakness of the Bishop', 'close to the corner square.', loc='Example 30')
play('7k/8/8/6K1/8/3B4/7P/8 w - - 0 1', side='b', goal='draw', hold=10, title='Hold the draw: bishop and wrong rook pawn', src='cap',
     task='You are Black, a bishop and a pawn down. Stay in or next to the corner.')

h2('Knights: outposts and the rim')
quote(W_STR, 'Since knights can easily be chased away by pawn moves', '"A knight on the rim is dim!"')
quote(W_OUT, 'In chess, an outpost is a square protected by a pawn', 'cannot be attacked by an opponent\'s pawn.')
h2('Rooks: open files and the seventh rank')
quote(W_OPEN, 'An open file in chess is a file with no pawns of either color on it.', "penetrate the opponent's position.",
      drop=[' In the diagram, the e-file is an open file.'])
quote(W_STR, 'Rooks have more scope of movement on half-open files', 'a sign of a winning position.')
quote('cap', 'The power of the Knight decreases as the pieces are changed off.', 'on the contrary, increases.')
h2('A checklist for any piece')
points([
    ('<b>How many squares does it command?</b> Capablanca\'s measure. A bishop behind its own pawns, a knight on the edge and a rook on a closed file are all worth less than their points.', ['cap', W_STR]),
    ('<b>Can it be driven away?</b> A knight on an outpost cannot be attacked by a pawn; a knight in front of enemy pawns will be chased.', [W_OUT, W_STR]),
    ('<b>Are your pawns on its colour?</b> "Whenever you have a Bishop … keep your Pawns on squares of the opposite colour to that of your own Bishop."', ['cap']),
    ('<b>Is the position open or closed?</b> Open: bishops and rooks gain. Closed: knights gain.', [W_VAL, W_STR, 'cap']),
    ('<b>How much is left on the board?</b> As pieces come off, knights lose value and rooks gain; the king becomes an attacking piece.', ['cap', W_VAL]),
])

# =============================================================================================
chapter('when-to-trade', 'When to trade', 'Every exchange changes what the remaining pieces are worth. The rules of thumb, and who they help.', 12)

quote(W_STR, 'To exchange pieces means to capture a hostile piece', 'the player with the better pawn structure.')
quote(W_END, 'Generally, the player having a material advantage tries to exchange pieces', 'exchanging pawns in the endgame.')
points([
    ('<b>Ahead in material: trade pieces, keep pawns.</b> "Exchanging pieces is usually desirable to a player with an existing advantage in material, since it brings the endgame closer"; in the endgame the stronger side "tries to exchange pieces but avoids exchanging pawns".', [W_STR, W_END]),
    ('<b>Behind, or attacking: avoid trades.</b> The mirror image of the rule above — every exchange "eases the task of the defender".', [W_STR]),
    ('<b>Under attack or short of space: trade.</b> "Exchanging also benefits the player who is being attacked, the player who controls less space".', [W_STR]),
    ('<b>Trade your worse piece for their better one.</b> "A player may decide to take an opponent\'s well-posted or well-developed pieces in exchange for undeveloped, poorly developed, immobile, or otherwise poorly posted pieces".', [W_EX]),
    ('<b>Think before giving up the bishop pair,</b> and before trading a bishop for a knight in an open position (or the reverse in a closed one).', [W_EX, 'cap', W_VAL]),
    ('<b>Count first.</b> Every exchange on a defended square is a counting problem: number of attackers and defenders, <i>and</i> their values.', ['edl']),
], title='The rules of thumb, with their sources')
quote(W_STR, 'When playing against stronger players, many beginners attempt', 'the more complicated middlegame.')
h2('"The exchange"')
quote(W_THEEX, 'In chess, the exchange is the material difference of a rook for a minor piece', 'is said to be up the exchange')
note(f'Your own results back the first rule. You have lost {F["blownLeads"]} rapid games from positions where you had been at least a piece ahead. '
     'When you are a piece up, each pair of pieces that comes off makes the extra one count for more — and takes away the opponent\'s chances to complicate.')
drill('#/book/technique', 'Next: converting an advantage', 'How to bring a won game home.', 'wK')
