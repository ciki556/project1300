"""Endgames, continued: rooks behind passed pawns, queen against pawn, the two bishop draws."""
from booklib import *
from booklib import PARTS, _cur
from c00_sources import wp

W_TAR, W_QP, W_OCB, W_WRP = wp('Tarrasch rule'), wp('Queen versus pawn endgame'), wp('Opposite-colored bishops endgame'), wp('Wrong rook pawn')

chapter('other-endings', 'Three more things to know', 'Rooks behind passed pawns, when a queen does not beat a pawn, and the two bishop endings that are drawn a piece or two pawns up.', 15)

h2('Rooks belong behind passed pawns')
quote(W_TAR, 'Siegbert Tarrasch (1862–1934) stated the "rule"', 'unless it is protected along its way.')
quote(W_TAR, 'The rooks belong behind passed pawns', 'in order to impede their advance.', loc='Tarrasch, on St. Petersburg 1914')
diagram('1r4R1/8/8/1P6/6p1/8/8/1R4r1', title='Both cases in one diagram', src=W_TAR, arrows='Gb1b5 Rg8g4',
        text='On the b-file, White\'s rook is behind the pawn, while Black\'s is in front of it. Other things being equal, Black cannot do much to stop the pawn\'s advance.')
quote(W_TAR, 'The rook can block it, but as soon as the rook moves elsewhere', 'behind one\'s own passed pawn.')

h2('Queen against a pawn on the seventh')
quote(W_QP, 'The chess endgame of a queen versus pawn', 'a race of pawns to promote.')
quote(W_QP, 'In order for the defending side to have a chance at a draw', 'the location of the attacking king.')
line('3Q4/1K6/8/8/8/8/3kp3/8 b - - 0 1',
     '1... Ke3 {Black threatens to queen the pawn. White prevents this by forcing the black king in front of the pawn.} 2. Qh4 Kd2 3. Qd4+ Kc2 4. Qe3 Kd1 5. Qd3+ Ke1',
     title='Central pawn: the queen wins', src=W_QP, orient='white', expect='loss',
     intro='If the pawn is a central pawn or knight pawn (i.e. on the b, d, e, or g-file), the queen wins easily, except for a few unusual positions.')
note('The method: check until the king is forced to step in front of its own pawn; that is the one move on which the pawn is not threatening to promote, so the white king takes a step closer. Repeat.')
play('3Q4/1K6/8/8/8/8/3kp3/8 b - - 0 1', side='w', goal='mate', title='Your turn: win queen against e-pawn', src=W_QP,
     task='Drive the king in front of its pawn, bring your king one step closer each time, then win the pawn and mate.')
quote(W_QP, 'The process above does not work against a rook pawn.', 'and there can be a stalemate.')
diagram('3Q4/1K6/8/8/8/8/pk6/8 w - - 0 1', title='Rook pawn: draw', src=W_QP, expect='draw',
        text='ed: when the king is driven to a1 in front of the pawn, any waiting move by White is stalemate. With a bishop pawn (c- or f-file) there is a similar stalemate trick with the king in the corner.')
points([
    ('<b>Knight pawn or centre pawn on the seventh: the queen wins.</b> <b>Rook pawn or bishop pawn: usually a draw</b>, unless the attacking king is already close.', [W_QP]),
    ('This matters in every pawn race: before you run, check which file the opponent\'s pawn is on.', [W_QP, 'cap']),
])

h2('Two bishop endings that do not win')
quote(W_WRP, 'a wrong rook pawn is a rook pawn', 'from the bishop\'s square color.')
quote(W_WRP, 'Many such positions are drawn because of a fortress', 'will not be able to promote.')
quote(W_OCB, 'The opposite-colored bishops endgame is a chess endgame', 'most difficult endings in which to convert a small material advantage to a win.')
quote(W_OCB, 'Many players in a poor position have escaped a loss', 'the squares on which their bishop operates.')
points([
    ('<b>When you are ahead:</b> avoid trading down to opposite-coloured bishops, and keep a pawn that is not a rook pawn of the wrong colour.', [W_OCB, W_WRP]),
    ('<b>When you are behind:</b> these are the two endings to aim for — "If a player is down material he should look for drawing chances in an endgame with only the bishops and pawns."', [W_OCB]),
    ('Capablanca makes the first point in one sentence: "when the Rook\'s Pawn Queens on a square of opposite colour and the opposing King is in front of the Pawn, the Bishop is absolutely worthless."', ['cap']),
])
drill('#/endgames', 'Endgame Trainer', 'Queen against pawn and the wrong-bishop draw are in the list.', 'wK')

# move this chapter to the end of the Endgames part
_ch = PARTS[-1]['chapters'].pop()
for _p in PARTS:
    if _p['id'] == 'endgames':
        _p['chapters'].append(_ch)

trainer_group('Queen and bishop endings')
trainer('qp-central', 'Queen against a centre pawn on the seventh', '3Q4/1K6/8/8/8/8/3kp3/8 b - - 0 1', side='w', goal='mate', about='The queen wins: force the king in front of its pawn.', cites=[W_QP], chapter='other-endings')
trainer('wrong-bishop', 'Wrong bishop: hold the draw', '7k/8/8/6K1/8/3B4/7P/8 w - - 0 1', side='b', goal='draw', hold=10, about='Capablanca, Example 30. Stay in the corner.', cites=['cap', W_WRP], chapter='other-endings')
