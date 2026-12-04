"""The opening lines for the Openings part: which lines, in what order. Data only — no text.

Each line is a main sequence of moves (what the drill asks you to play) plus optional side variations shown in the
viewer. 'trap': the line contains a deliberate mistake by one side, which the program marks from the engine check.
"""
import re

OPENINGS = [
    dict(id='ruy', name='Ruy Lopez', side='w', moves='1. e4 e5 2. Nf3 Nc6 3. Bb5', wp='Ruy Lopez'),
    dict(id='italian', name='Italian Game', side='w', moves='1. e4 e5 2. Nf3 Nc6 3. Bc4', wp='Italian Game'),
    dict(id='scotch', name='Scotch Game', side='w', moves='1. e4 e5 2. Nf3 Nc6 3. d4', wp='Scotch Game'),
    dict(id='vienna', name='Vienna Game', side='w', moves='1. e4 e5 2. Nc3', wp='Vienna Game'),
    dict(id='kings-gambit', name="King's Gambit", side='w', moves='1. e4 e5 2. f4', wp="King's Gambit"),
    dict(id='queens-gambit', name="Queen's Gambit", side='w', moves='1. d4 d5 2. c4', wp="Queen's Gambit"),
    dict(id='london', name='London System', side='w', moves='1. d4 d5 2. Bf4', wp='London System'),
    dict(id='caro-kann', name='Caro–Kann Defence', side='b', moves='1. e4 c6', wp='Caro–Kann Defence'),
    dict(id='scandinavian', name='Scandinavian Defence', side='b', moves='1. e4 d5', wp='Scandinavian Defense'),
]

LINES = [
    # ---------------------------------------------------------------- Ruy Lopez
    dict(id='ruy-closed', opening='ruy', name='Closed Ruy Lopez — the main line',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Be7 6. Re1 b5 7. Bb3 d6 8. c3 O-O 9. h3 Na5 10. Bc2 c5 11. d4'),
    dict(id='ruy-exchange', opening='ruy', name='Exchange Variation (4.Bxc6)',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Bxc6 dxc6 5. O-O f6 6. d4 exd4 7. Nxd4 c5 8. Nb3 Qxd1 9. Rxd1 Bg4 10. f3 Be6',
         vars=[(8, '5. Nxe5 Qd4 6. Nf3 Qxe4+')]),
    dict(id='ruy-open', opening='ruy', name='Open Variation (5…Nxe4)',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 Nf6 5. O-O Nxe4 6. d4 b5 7. Bb3 d5 8. dxe5 Be6 9. c3 Be7 10. Nbd2 O-O'),
    dict(id='ruy-berlin', opening='ruy', name='Berlin Defence (3…Nf6)',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 Nf6 4. O-O Nxe4 5. d4 Nd6 6. Bxc6 dxc6 7. dxe5 Nf5 8. Qxd8+ Kxd8 9. Nc3 Ke8'),
    dict(id='ruy-steinitz', opening='ruy', name='Steinitz Defence (3…d6) and the Tarrasch Trap',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 d6 4. d4 Bd7 5. Nc3 Nf6 6. O-O Be7 7. Re1 exd4 8. Nxd4 O-O 9. Bf1 Re8',
         vars=[(13, '7... O-O 8. Bxc6 Bxc6 9. dxe5 dxe5 10. Qxd8 Raxd8 11. Nxe5 Bxe4 12. Nxe4 Nxe4 13. Nd3 f5 14. f3 Bc5+ 15. Nxc5 Nxc5 16. Bg5')]),
    dict(id='ruy-schliemann', opening='ruy', name='Schliemann Gambit (3…f5)',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 f5 4. d3 fxe4 5. dxe4 Nf6 6. O-O d6 7. Nc3 Be7 8. Bc4'),
    dict(id='ruy-noahs-ark', opening='ruy', name="Noah's Ark Trap — Black traps the bishop", trap=True,
         moves='1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 4. Ba4 d6 5. d4 b5 6. Bb3 Nxd4 7. Nxd4 exd4 8. Qxd4 c5 9. Qd5 Be6 10. Qc6+ Bd7 11. Qd5 c4',
         vars=[(14, '8. Bd5 Rb8 9. Bc6+ Bd7')]),

    # ---------------------------------------------------------------- Italian Game
    dict(id='italian-pianissimo', opening='italian', name='Giuoco Pianissimo (4.c3 and 5.d3) — the modern main line',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. c3 Nf6 5. d3 d6 6. O-O O-O 7. Re1 a6 8. Bb3 Ba7 9. h3 h6 10. Nbd2 Re8'),
    dict(id='italian-piano', opening='italian', name='Giuoco Piano with 5.d4 — the open centre',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. c3 Nf6 5. d4 exd4 6. cxd4 Bb4+ 7. Bd2 Bxd2+ 8. Nbxd2 d5 9. exd5 Nxd5 10. Qb3 Nce7 11. O-O O-O 12. Rfe1 c6'),
    dict(id='italian-evans', opening='italian', name='Evans Gambit (4.b4)',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Bc5 4. b4 Bxb4 5. c3 Ba5 6. d4 d6 7. Qb3 Qd7 8. dxe5 Bb6'),
    dict(id='italian-two-knights', opening='italian', name='Two Knights Defence: 4.Ng5 d5 5.exd5 Na5',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. Ng5 d5 5. exd5 Na5 6. Bb5+ c6 7. dxc6 bxc6 8. Be2 h6 9. Nf3 e4 10. Ne5 Bd6 11. d4 exd3 12. Nxd3 Qc7'),
    dict(id='italian-fried-liver', opening='italian', name='The Fried Liver Attack (5…Nxd5?!)', trap=True, victim='b',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. Ng5 d5 5. exd5 Nxd5 6. Nxf7 Kxf7 7. Qf3+ Ke6 8. Nc3 Nb4 9. O-O c6 10. d4 Qf6 11. Qe2 Ke7 12. Ne4 Qg6'),
    dict(id='italian-d3', opening='italian', name='Two Knights with 4.d3 — the quiet way',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Nf6 4. d3 Be7 5. O-O O-O 6. Re1 d6 7. c3 Na5 8. Bb5 a6 9. Ba4 b5 10. Bc2 c5'),
    dict(id='italian-blackburne', opening='italian', name='Blackburne Shilling Gambit (3…Nd4) — the trap and the cure', trap=True, victim='w',
         moves='1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3#',
         vars=[(6, '4. Nxd4 exd4 5. O-O')]),

    # ---------------------------------------------------------------- Scotch Game
    dict(id='scotch-classical', opening='scotch', name='Classical Variation (4…Bc5)',
         moves='1. e4 e5 2. Nf3 Nc6 3. d4 exd4 4. Nxd4 Bc5 5. Nxc6 Qf6 6. Qd2 dxc6 7. Nc3 Be6 8. Na4 Rd8 9. Bd3 Bd4 10. O-O'),
    dict(id='scotch-mieses', opening='scotch', name='Schmidt / Mieses Variation (4…Nf6 5.Nxc6)',
         moves='1. e4 e5 2. Nf3 Nc6 3. d4 exd4 4. Nxd4 Nf6 5. Nxc6 bxc6 6. e5 Qe7 7. Qe2 Nd5 8. c4 Ba6 9. b3 g6 10. f4'),
    dict(id='scotch-four-knights', opening='scotch', name='Scotch Four Knights (4…Nf6 5.Nc3)',
         moves='1. e4 e5 2. Nf3 Nc6 3. d4 exd4 4. Nxd4 Nf6 5. Nc3 Bb4 6. Nxc6 bxc6 7. Bd3 d5 8. exd5 cxd5 9. O-O O-O 10. Bg5 c6'),
    dict(id='scotch-steinitz', opening='scotch', name='Steinitz Variation (4…Qh4)',
         moves='1. e4 e5 2. Nf3 Nc6 3. d4 exd4 4. Nxd4 Qh4 5. Nc3 Bb4 6. Be2 Qxe4 7. Nb5 Bxc3+ 8. bxc3 Kd8 9. O-O'),
    dict(id='scotch-nxd4', opening='scotch', name='4…Nxd4?! — the club player\'s reply', trap=True,
         moves='1. e4 e5 2. Nf3 Nc6 3. d4 exd4 4. Nxd4 Nxd4 5. Qxd4 Nf6 6. e5 Qe7 7. Be3 Ng8 8. Nc3 c6 9. O-O-O'),
    dict(id='scotch-gambit', opening='scotch', name='Scotch Gambit (4.Bc4)',
         moves='1. e4 e5 2. Nf3 Nc6 3. d4 exd4 4. Bc4 Nf6 5. e5 d5 6. Bb5 Ne4 7. Nxd4 Bd7 8. Bxc6 bxc6 9. O-O Be7 10. f3 Nc5'),

    # ---------------------------------------------------------------- Vienna Game
    dict(id='vienna-gambit', opening='vienna', name='Vienna Gambit (3.f4 d5)',
         moves='1. e4 e5 2. Nc3 Nf6 3. f4 d5 4. fxe5 Nxe4 5. Nf3 Be7 6. d4 O-O 7. Bd3 f5 8. exf6 Bxf6 9. O-O'),
    dict(id='vienna-frankenstein', opening='vienna', name='Frankenstein–Dracula (3.Bc4 Nxe4)',
         moves='1. e4 e5 2. Nc3 Nf6 3. Bc4 Nxe4 4. Qh5 Nd6 5. Bb3 Nc6 6. Nb5 g6 7. Qf3 f5 8. Qd5 Qe7 9. Nxc7+ Kd8 10. Nxa8 b6'),
    dict(id='vienna-bc4-quiet', opening='vienna', name='3.Bc4 with 3…Nc6 — the calm reply',
         moves='1. e4 e5 2. Nc3 Nf6 3. Bc4 Nc6 4. d3 Bb4 5. Nf3 d5 6. exd5 Nxd5 7. O-O Bxc3 8. bxc3 O-O 9. Re1'),
    dict(id='vienna-max-lange', opening='vienna', name='Max Lange Defence (2…Nc6)',
         moves='1. e4 e5 2. Nc3 Nc6 3. Bc4 Nf6 4. d3 Na5 5. Nge2 Nxc4 6. dxc4 Bc5 7. O-O d6 8. h3 O-O'),
    dict(id='vienna-anderssen', opening='vienna', name='Anderssen Defence (2…Bc5)',
         moves='1. e4 e5 2. Nc3 Bc5 3. Nf3 d6 4. d4 exd4 5. Nxd4 Nf6 6. Be2 O-O 7. O-O Re8'),
    dict(id='vienna-mieses', opening='vienna', name='Mieses Variation (3.g3 d5)',
         moves='1. e4 e5 2. Nc3 Nf6 3. g3 d5 4. exd5 Nxd5 5. Bg2 Nxc3 6. bxc3 Bd6 7. Nf3 O-O 8. O-O'),

    # ---------------------------------------------------------------- King's Gambit
    dict(id='kg-kieseritzky', opening='kings-gambit', name='Accepted: Kieseritzky Gambit (3…g5 4.h4 g4 5.Ne5)',
         moves='1. e4 e5 2. f4 exf4 3. Nf3 g5 4. h4 g4 5. Ne5 Nf6 6. d4 d6 7. Nd3 Nxe4 8. Bxf4 Bg7 9. Nc3 Nxc3 10. bxc3 O-O'),
    dict(id='kg-fischer', opening='kings-gambit', name='Accepted: Fischer Defence (3…d6)',
         moves='1. e4 e5 2. f4 exf4 3. Nf3 d6 4. d4 g5 5. h4 g4 6. Ng1 Bh6 7. Nc3 c6 8. Nge2 Qf6'),
    dict(id='kg-modern', opening='kings-gambit', name='Accepted: Modern Defence (3…d5)',
         moves='1. e4 e5 2. f4 exf4 3. Nf3 d5 4. exd5 Nf6 5. Bb5+ c6 6. dxc6 bxc6 7. Bc4 Nd5 8. O-O Bd6'),
    dict(id='kg-bishops', opening='kings-gambit', name="Bishop's Gambit (3.Bc4)",
         moves='1. e4 e5 2. f4 exf4 3. Bc4 Nf6 4. Nc3 c6 5. Bb3 d5 6. exd5 cxd5 7. d4 Bd6'),
    dict(id='kg-falkbeer', opening='kings-gambit', name='Declined: Falkbeer Countergambit (2…d5)',
         moves='1. e4 e5 2. f4 d5 3. exd5 exf4 4. Nf3 Nf6 5. Bc4 Nxd5 6. O-O Be6 7. Bb3 Be7 8. d4',
         vars=[(4, '3. fxe5 Qh4+ 4. g3 Qxe4+')]),
    dict(id='kg-classical', opening='kings-gambit', name='Declined: Classical Defence (2…Bc5)',
         moves='1. e4 e5 2. f4 Bc5 3. Nf3 d6 4. c3 Nf6 5. d4 exd4 6. cxd4 Bb4+ 7. Bd2 Bxd2+ 8. Nbxd2 O-O',
         vars=[(4, '3. fxe5 Qh4+ 4. g3 Qxe4+')]),

    # ---------------------------------------------------------------- Queen's Gambit
    dict(id='qgd-orthodox', opening='queens-gambit', name="Declined: Orthodox Defence and Capablanca's freeing manoeuvre",
         moves='1. d4 d5 2. c4 e6 3. Nc3 Nf6 4. Bg5 Be7 5. e3 O-O 6. Nf3 Nbd7 7. Rc1 c6 8. Bd3 dxc4 9. Bxc4 Nd5 10. Bxe7 Qxe7 11. O-O Nxc3 12. Rxc3 e5'),
    dict(id='qgd-exchange', opening='queens-gambit', name='Declined: Exchange Variation (4.cxd5)',
         moves='1. d4 d5 2. c4 e6 3. Nc3 Nf6 4. cxd5 exd5 5. Bg5 c6 6. e3 Be7 7. Bd3 O-O 8. Qc2 Nbd7 9. Nf3 Re8 10. O-O Nf8 11. Rab1'),
    dict(id='qga', opening='queens-gambit', name='Accepted (2…dxc4)',
         moves='1. d4 d5 2. c4 dxc4 3. Nf3 Nf6 4. e3 e6 5. Bxc4 c5 6. O-O a6 7. Qe2 b5 8. Bb3 Bb7 9. Rd1',
         vars=[(4, '3. e3 b5 4. a4 c6 5. axb5 cxb5 6. Qf3')]),
    dict(id='slav', opening='queens-gambit', name='Slav Defence (2…c6)',
         moves='1. d4 d5 2. c4 c6 3. Nf3 Nf6 4. Nc3 dxc4 5. a4 Bf5 6. e3 e6 7. Bxc4 Bb4 8. O-O O-O 9. Qe2 Nbd7'),
    dict(id='albin', opening='queens-gambit', name='Albin Countergambit (2…e5) and the Lasker Trap',
         moves='1. d4 d5 2. c4 e5 3. dxe5 d4 4. Nf3 Nc6 5. g3 Be6 6. Nbd2 Qd7 7. Bg2 O-O-O 8. O-O',
         vars=[(6, '4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+')]),
    dict(id='elephant-trap', opening='queens-gambit', name='The Elephant Trap — when 6.Nxd5 loses', trap=True,
         moves='1. d4 d5 2. c4 e6 3. Nc3 Nf6 4. Bg5 Nbd7 5. cxd5 exd5 6. Nxd5 Nxd5 7. Bxd8 Bb4+ 8. Qd2 Bxd2+ 9. Kxd2 Kxd8'),
    dict(id='chigorin', opening='queens-gambit', name='Chigorin Defence (2…Nc6)',
         moves='1. d4 d5 2. c4 Nc6 3. Nf3 Bg4 4. cxd5 Bxf3 5. gxf3 Qxd5 6. e3 e5 7. Nc3 Bb4 8. Bd2 Bxc3 9. bxc3'),

    # ---------------------------------------------------------------- London System
    dict(id='london-e6', opening='london', name='Against …e6 and …Bd6',
         moves='1. d4 d5 2. Bf4 Nf6 3. e3 e6 4. Nd2 Bd6 5. Bg3 O-O 6. Bd3 c5 7. c3 Nc6 8. Ngf3 Qe7 9. Ne5'),
    dict(id='london-c5', opening='london', name='Against …c5 and …Qb6',
         moves='1. d4 d5 2. Bf4 c5 3. e3 Nc6 4. c3 Nf6 5. Nd2 Bf5 6. Ngf3 Qb6 7. Qb3 c4 8. Qxb6 axb6 9. Be2 b5 10. a3'),
    dict(id='london-kid', opening='london', name="Against the King's Indian set-up (…g6, …Bg7)",
         moves='1. d4 Nf6 2. Bf4 g6 3. e3 Bg7 4. Nf3 O-O 5. Be2 d6 6. h3 c5 7. c3 Nc6 8. O-O'),
    dict(id='london-bf5', opening='london', name='Against the mirror …Bf5',
         moves='1. d4 d5 2. Bf4 Bf5 3. e3 e6 4. c4 Bb4+ 5. Nc3 Nf6 6. Qb3 Nc6 7. Nf3'),
    dict(id='london-jobava', opening='london', name='Jobava London (2.Nc3 and 3.Bf4)',
         moves='1. d4 d5 2. Nc3 Nf6 3. Bf4 e6 4. Nb5 Na6 5. e3 Be7 6. Nf3 O-O 7. a3 c5'),
    dict(id='london-qb6-grab', opening='london', name='The early …Qb6 — why the b2-pawn is poisoned', trap=True,
         moves='1. d4 d5 2. Bf4 c5 3. e3 Qb6 4. Nc3 Qxb2 5. Nxd5 cxd4 6. Rb1 Qxa2 7. Bb5+ Bd7 8. Nc7+ Kd8 9. Nxa8',
         vars=[(7, '4... e6 5. Nb5 Na6 6. a4')]),

    # ---------------------------------------------------------------- Caro-Kann
    dict(id='ck-advance', opening='caro-kann', name='Advance Variation (3.e5)',
         moves='1. e4 c6 2. d4 d5 3. e5 Bf5 4. Nf3 e6 5. Be2 c5 6. Be3 cxd4 7. Nxd4 Ne7 8. c4'),
    dict(id='ck-classical', opening='caro-kann', name='Classical Variation (4…Bf5)',
         moves='1. e4 c6 2. d4 d5 3. Nc3 dxe4 4. Nxe4 Bf5 5. Ng3 Bg6 6. h4 h6 7. Nf3 Nd7 8. h5 Bh7 9. Bd3 Bxd3 10. Qxd3 e6 11. Bd2 Ngf6 12. O-O-O Be7'),
    dict(id='ck-karpov', opening='caro-kann', name='Karpov Variation (4…Nd7) and the Nd6 mate',
         moves='1. e4 c6 2. d4 d5 3. Nd2 dxe4 4. Nxe4 Nd7 5. Nf3 Ngf6 6. Nxf6+ Nxf6 7. c3 Bg4 8. h3 Bxf3 9. Qxf3',
         vars=[(8, '5. Qe2 Ngf6 6. Nd6#')]),
    dict(id='ck-exchange', opening='caro-kann', name='Exchange Variation (3.exd5 cxd5 4.Bd3)',
         moves='1. e4 c6 2. d4 d5 3. exd5 cxd5 4. Bd3 Nc6 5. c3 Nf6 6. Bf4 Bg4 7. Qb3 Qd7 8. Nd2 e6 9. Ngf3 Bh5'),
    dict(id='ck-panov', opening='caro-kann', name='Panov–Botvinnik Attack (4.c4)',
         moves='1. e4 c6 2. d4 d5 3. exd5 cxd5 4. c4 Nf6 5. Nc3 e6 6. Nf3 Be7 7. cxd5 Nxd5 8. Bd3 Nc6 9. O-O O-O'),
    dict(id='ck-two-knights', opening='caro-kann', name='Two Knights Variation (2.Nc3 and 3.Nf3)',
         moves='1. e4 c6 2. Nc3 d5 3. Nf3 Bg4 4. h3 Bxf3 5. Qxf3 e6 6. d3 Nd7 7. Bd2 Ngf6 8. g3'),
    dict(id='ck-fantasy', opening='caro-kann', name='Fantasy Variation (3.f3)',
         moves='1. e4 c6 2. d4 d5 3. f3 e6 4. Nc3 Bb4 5. Bf4 Ne7 6. Qd3 b6 7. Ne2 Ba6 8. Qe3'),

    # ---------------------------------------------------------------- Scandinavian
    dict(id='scandi-qa5', opening='scandinavian', name='Main line: 3…Qa5',
         moves='1. e4 d5 2. exd5 Qxd5 3. Nc3 Qa5 4. d4 Nf6 5. Nf3 Bf5 6. Bc4 e6 7. Bd2 c6 8. Qe2 Bb4 9. O-O-O Nbd7'),
    dict(id='scandi-qd6', opening='scandinavian', name='3…Qd6',
         moves='1. e4 d5 2. exd5 Qxd5 3. Nc3 Qd6 4. d4 Nf6 5. Nf3 a6 6. g3 Bg4 7. Bg2 Nc6 8. O-O O-O-O'),
    dict(id='scandi-qd8', opening='scandinavian', name='3…Qd8',
         moves='1. e4 d5 2. exd5 Qxd5 3. Nc3 Qd8 4. d4 Nf6 5. Nf3 Bg4 6. h3 Bxf3 7. Qxf3 c6 8. Be3 e6 9. Bd3'),
    dict(id='scandi-modern', opening='scandinavian', name='Modern Scandinavian (2…Nf6)',
         moves='1. e4 d5 2. exd5 Nf6 3. d4 Nxd5 4. Nf3 Bg4 5. Be2 e6 6. O-O Be7 7. c4 Nb6 8. Nc3 O-O'),
    dict(id='scandi-portuguese', opening='scandinavian', name='Portuguese Gambit (2…Nf6 3.d4 Bg4)',
         moves='1. e4 d5 2. exd5 Nf6 3. d4 Bg4 4. f3 Bf5 5. Bb5+ Nbd7 6. c4 a6 7. Bxd7+ Qxd7'),
    dict(id='scandi-nc3', opening='scandinavian', name='When White avoids it: 2.Nc3 d4',
         moves='1. e4 d5 2. Nc3 d4 3. Nce2 e5 4. Ng3 Be6 5. Nf3 f6 6. Bb5+ c6 7. Be2 Qd7 8. d3 c5'),
]


def tokens(moves):
    return [t for t in re.sub(r'\d+\.(\.\.)?', ' ', moves).split() if t]
