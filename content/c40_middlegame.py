"""Part: Attack, defence and plans. Sources: Capablanca ch. III-V, Wikipedia (Wilhelm Steinitz, Greek gift sacrifice,
Chess strategy, Initiative, Hole, Backward pawn, Isolated pawn), Edward Lasker."""
from booklib import *
from c00_sources import wp, PROFILE, F, O, rec, pl

part('middlegame', 'Attack, defence and plans', 'How to think when you attack, when you are attacked, and when nothing seems to be happening.')

W_ST, W_GG, W_STR, W_INIT, W_END, W_TT = wp('Wilhelm Steinitz'), wp('Greek gift sacrifice'), wp('Chess strategy'), wp('Initiative (chess)'), wp('Chess endgame'), wp('Time trouble')
W_HOLE, W_BACK, W_ISO = wp('Glossary of chess'), wp('Backward pawn'), wp('Isolated pawn')

# =============================================================================================
chapter('attack', 'How to think when you attack', 'An attack is a calculation about force: who has more pieces where it matters. When the answer is "you", go — with everything.', 25)

h2('First question: have I earned an attack?')
quote(W_ST, 'In the beginning of the game ignore the search for combinations', 'however deeply hidden.', loc='Emanuel Lasker summing up Steinitz')
quote('cap', 'As the pieces are set on the board both sides have the same position', 'is obtained in its place.', loc='Part I, ch. IV, §20')
quote(W_INIT, 'Initiative in a chess position belongs to the player who can make threats that cannot be ignored', 'rather than creating new threats.')
quote('cap', 'In the first case the attack must be carried on with sufficient force', 'failure in such cases means disaster.', loc='§21, Direct attacks en masse')
points([
    ('<b>More pieces at the point of attack than the defender has.</b> Capablanca\'s combinations "have for a foundation the proper co-ordination of the pieces, which have all been brought to bear against a weak point."', ['cap']),
    ('<b>A weak point to aim at.</b> In his examples it is the pawn cover in front of the king — "the danger of advancing the K Kt P one square, after having Castled on that side".', ['cap']),
    ('<b>The centre under control.</b> "control of the centre was an essential condition to a successful attack against the King".', ['cap']),
    ('<b>Development finished first.</b> Lasker\'s summary of Steinitz: collect small advantages first, "and only after having attained these ends search for the combination".', [W_ST]),
], title='What has to be true before you attack the king')

h2('Then: with everything')
quote('cap', 'The student should note that in the examples given the attack is carried out with every available piece', 'that means defeat.')
quote('cap', 'These positions have been given with the idea of acquainting the student', 'with machine-like precision.', loc='ch. III')

h2('The most common attacking pattern: the bishop sacrifice on h7')
quote(W_GG, 'In chess, the Greek gift sacrifice, also known as the classical bishop sacrifice', 'especially at amateur level.')
quote(W_GG, 'The Greek gift sacrifice usually has several prerequisites in order to succeed.', 'cannot easily reorganize his defense.')
line(fen_after('1. e4 e6 2. d4 d5 3. Nc3 Nf6 4. e5 Nfd7 5. Nf3 Bb4 6. Bd3 O-O'),
     '7. Bxh7+ Kxh7 8. Ng5+ Kg6 (8... Kh8 9. Qh5+ Kg8 10. Qh7#) (8... Kg8 9. Qh5 Re8 10. Qxf7+ Kh8 11. Qh5+ Kg8 12. Qh7+ Kf8 13. Qh8+ Ke7 14. Qxg7#) (8... Kh6 9. Nxf7+) 9. h4',
     title='The Greek gift, move by move', src=W_GG, expect='win',
     intro='The position after the moves 1.e4 e6 2.d4 d5 3.Nc3 Nf6 4.e5 Nfd7 5.Nf3 Bb4 6.Bd3 0-0?? (diagram) is a simple case where the Greek gift sacrifice works.')
solve('r3qrk1/1pp2ppp/p1np4/3Q4/8/P2B1N2/1PP2PPP/3R2K1 w - - 0 1', 'Bxh7+ Kxh7 Qh5+ Kg8 Ng5', src='cap', check=False,
      title='Your turn: Capablanca, Example 15', prompt='The same pattern. Check the requirements, then play it.',
      explain='Black cannot stop mate at [[K R 7=>h7]] except by sacrificing the Queen by [[Q - K 5=>...Qe4]], which would leave White with a Q for a R.')
note('Run the checklist on Example 15 before you sacrifice: the knight can reach g5 with check; the queen reaches h5; no black piece can defend h7; Black cannot regroup. '
     'If one item fails — a knight on f6, a bishop that can come to f5 — the sacrifice usually fails with it.')

h2('The threat is stronger than its execution')
quote('cap', 'It is always an advantage to threaten something', 'the necessary forces for the defence.', loc='§22, The force of the threatened attack')
points([
    ('<b>When you attack, do not trade the attackers.</b> Every exchange "eases the task of the defender".', [W_STR]),
    ('<b>If you are not sure the attack wins, improve instead.</b> Capablanca in a position where he could attack: "White could simply play B - B 2 and still have the better position" — he attacked only "with the certainty in his mind that the attack will lead to a win".', ['cap']),
])
drill('#/puzzles/f2f7', 'Puzzles: attacking f2 / f7', '', 'wN')
drill('#/puzzles/exposedking', 'Puzzles: exposed king', '', 'wN')
drill('#/puzzles/sacrifice', 'Puzzles: sacrifices', '', 'wN')

# =============================================================================================
chapter('defence', 'Facing an aggressive opponent', 'Most attacks at this level are not sound. The job is to stay calm, check what is real, and make the attacker pay.', 18)

quote('cap', 'Under no consideration must a direct attack against', 'failure in such cases means disaster.', loc='§21 — read it from the defender\'s side')
note('That sentence is the defender\'s comfort. An opponent who throws pieces at your king without the conditions from the last chapter is taking the risk Capablanca warns against. '
     'If you parry the real threats, what is left on the board is their weaknesses and your extra material.')
points([
    ('<b>1. Find out what is actually threatened.</b> Step 1 of the safety check: every check, capture and threat the attacker has. Defend against those, not against ghosts.', [wp('Blunder (chess)'), 'heisman']),
    ('<b>2. Trade the attacking pieces.</b> "Exchanging also benefits the player who is being attacked".', [W_STR]),
    ('<b>3. Hit back in the centre.</b> Against White\'s kingside pawn storm in the French structure, Black answers with …c5 and pressure on d4 — "a determined attack against White\'s centre in order to paralyse the direct attack of White against Black\'s King".', ['cap']),
    ('<b>4. Do not move the pawns in front of your king unless you must.</b> Capablanca\'s mating patterns in the earlier chapters all start from an advanced g-pawn; a flight square (luft) is useful, but "may weaken the king\'s overall safety otherwise".', ['cap', W_STR]),
    ('<b>5. Keep your pieces defended.</b> "It is important to defend one\'s pieces even if they are not directly threatened … If a defender must be added at a later time, this may cost a tempo or even be impossible due to a fork or discovered attack."', [W_STR]),
    ('<b>6. If they sacrificed, take it, survive, then use the extra material.</b> See Capablanca below.', ['cap']),
], title='A defender\'s checklist')
quote('cap', 'In the third case, there is nothing to do, once the material advantage', 'and win on material.', loc='§23, Relinquishing the initiative')
quote('cap', 'Black offers the exchange in order to gain time and to obtain', 'the benefit of numerical superiority.', loc='Capablanca – Janowski, Havana 1913')
quote('cap', 'To prevent that, and also to assume the initiative', 'against Black\'s King.', loc='§31, on the French Defence pawn structure',
      subs=[('P - Q B 4', '…c5'), ('P x P', '…cxd4'), ('P - Q B 3', 'c3'), ('Q 4', 'd4')])

h2('The early queen raid')
W_SM, W_DAN = wp("Scholar's mate"), wp('Danvers Opening')
quote(W_SM, 'In all variations, the basic idea is the same', 'the attacker\'s position usually worsens.',
      drop=[' Scholar\'s mate is sometimes referred to as the four-move checkmate, although there are other ways for checkmate to occur in four moves.'])
note(f'You meet 1.e4 e5 2.Qh5 regularly ({O["qh5"]["n"]} of your {O["black_e4"]} games with Black against 1.e4). '
     'The queen attacks e5 and, with a bishop on c4, f7. '
     'Defend both with developing moves and the queen ends up misplaced: each time it is attacked you gain a move. The Openings part gives the exact replies.')
drill('#/spar/wayward-queen', 'Spar against the early queen attack', 'The bot plays 2.Qh5 and 3.Bc4 at you.', 'bN')
drill('#/puzzles/defensive', 'Puzzles: find the defensive move', '', 'bP')

# =============================================================================================
chapter('passive-opponent', 'Making progress against a passive opponent', 'Nothing to attack and no threats to parry: how to improve a position until something gives.', 18)

quote('cap', 'Failing an opportunity, in the second case, for direct attack', 'one or more must be created.', loc='§22')
quote(W_STR, 'Other things being equal, the side that controls more space', 'particularly in the center.')
quote(W_STR, 'The easiest way to gain space is to push the pawn skeleton forward.', 'might have to be exchanged for it.')
points([
    ('<b>Finish development, then take space</b> — "A player who has all pieces developed and no tactical tricks or promising long-term plan should try to find a move that enlarges their influence, particularly in the center."', [W_STR]),
    ('<b>Look for the weak point: a pawn that cannot be defended by a pawn, or a square that cannot be covered by one.</b> Capablanca\'s example below.', ['cap', W_HOLE, W_BACK]),
    ('<b>Aim your pieces at it</b> — rooks on the open file in front of a backward pawn, a knight into the hole.', ['cap', W_STR]),
    ('<b>Do not cash in a threat too early.</b> "holding the threat in hand, forces the opponent to provide against its execution".', ['cap']),
    ('<b>Shift sides.</b> "make a demonstration on one side, so as to draw the forces of your opponent to that side, then through the greater mobility of your pieces to shift your forces quickly to the other side and break through".', ['cap']),
    ('<b>Keep the pieces on</b> if you have more space; exchanges help "the player who controls less space".', [W_STR]),
], title='What to do when nothing is happening')

h2('Weak pawns and holes')
quote('cap', 'In the position of the diagram we have an exceedingly bad Pawn formation', 'consequently must be avoided.', loc='§31, Example 63',
      subs=[('Q B P', 'c-pawn'), ("White's Q B 5", 'c5'), ("K P, K B P and K Kt P", 'e-, f- and g-pawns'), ("Black's K B 3", 'f6')])
table(['Term', 'Definition (Wikipedia)'], [
    ['hole', verbatim(W_HOLE, "A square that is inside or near a player's territory that cannot be controlled by a pawn. It is a gap in a player's pawn configuration, and especially dangerous when the hole is close to the center or near the king. A knight landing on a hole may be part of an attack. An example of a hole is the e4-square in the Stonewall Attack.")],
    ['backward pawn', verbatim(W_BACK, 'a backward pawn is a pawn located on a half-open file that cannot be defended by another pawn and cannot be safely advanced.')],
    ['isolated pawn', verbatim(W_ISO, 'an isolated pawn is a pawn that has no friendly pawn on an adjacent file. Isolated pawns are usually a weakness because they cannot be protected by other pawns.')],
], cites=[W_HOLE, W_BACK, W_ISO])
quote('cap', 'Very often in a game a master only plays to cut off', 'on one side than on the other.', loc='§24, Cutting off pieces from the scene of action')
quote('cap', 'The winning of a Pawn among good players of even strength', 'the winning of the game.', loc='§19')
note('Against a passive opponent the win usually comes from a pawn, not from mate. Space gives your pieces more squares; more squares let you attack a weak pawn more times than it can be defended; '
     'the extra pawn then wins the ending by the methods in the Endgames part.')

# =============================================================================================
chapter('technique', 'Converting an advantage', f'You have lost {F["blownLeads"]} rapid games from a piece ahead. What the sources say about bringing a won game home.', 15)

points([
    ('<b>Trade pieces, not pawns.</b> "Exchanging pieces is usually desirable to a player with an existing advantage in material, since it brings the endgame closer and thereby leaves the opponent with less ability to recover ground."', [W_STR, W_END]),
    ('<b>Do not rush because the opponent is short of time.</b> Speeding up "is inadvisable in a winning position where a player should focus on winning on the board."', [W_TT]),
    ('<b>Keep running the safety check.</b> Being ahead changes nothing about what the opponent\'s next move threatens — Capablanca\'s example below is a won position lost in three careless moves.', ['cap']),
    ('<b>Bring the king.</b> Once the pieces are off, the king "becomes an offensive piece"; "The handling of the King becomes of paramount importance once the end-game stage is reached."', ['cap']),
    (f'<b>Know the finish cold.</b> The basic mates and the king-and-pawn rules are what your extra material turns into. {F["stalemates"]} of your draws were stalemates.', ['cap', 'your-games']),
])
h2('The danger of a safe position')
quote('cap', 'No reason can be given for Black\'s loss of the game except', 'the danger that actually existed.', loc='Part I, ch. V, §27')
line('2R5/p4p1k/5p1p/6r1/5K2/4P2P/Pr4P1/7R w - - 0 1',
     '1. g4 Rxa2 {The mistakes begin. This is the first. Black sees that he can take a Pawn without any danger, and does not stop to think whether there is anything better.} '
     '2. Rd1 Ra4+ {Mistake number two, and this time such a serious one as to almost lose the game.} '
     '3. Rd4 Raa5 {Mistake number three and this time fatal.} 4. Rdd8 Rg7 5. h4 h5 6. Rh8+ Kg6 7. gxh5+ Rxh5 8. Rxh5 Kxh5 9. Rh8+ Kg6 10. h5#',
     title='Marshall – Kupchik, Havana 1913', src='cap', orient='black',
     intro='It is evident that Marshall (White) is under great difficulties in the above position. Not only is he bound to lose a Pawn, but his position is rather poor.')
quote('cap', 'This shows that even an apparently simple ending has to be played with care.', 'it has only taken three moves.')
h2('After the storm')
quote('cap', 'Then, once it is passed, to act quickly with all forces', 'numerical superiority.')
drill('#/endgames', 'Endgame Trainer', 'Make the basic mates automatic — random positions, perfect defence.', 'wK')
drill('#/spar', 'Sparring with the blunder alarm on', 'Practise staying careful when you are ahead.', 'bN')
