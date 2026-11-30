"""Part: Getting better. How to learn from your own games, and how to organise the work.
Fully read: Capablanca, Wikipedia. Modern coaches: reported, not quoted."""
from booklib import *
from c00_sources import wp

part('improve', 'Getting better', 'Your analysis tool finds the mistakes. This part is about turning them into rating points.')

W_BOT, W_PRAC, W_ANN, W_BL, W_TT = wp('Mikhail Botvinnik'), wp('Deliberate practice'), wp('Chess annotation symbols'), wp('Blunder (chess)'), wp('Time trouble')

# =============================================================================================
chapter('analyse-your-games', 'How to analyse your own games', 'Five steps, about fifteen minutes a game. The engine comes fourth.', 15)

quote('cap', 'It is in this analytical way that the student should try to learn.', 'in reasoning out any position.', loc='Part I, ch. II')
note('Capablanca gives a model of the method in his book: he asks Sir George Thomas to write down the reasons for his own moves in one of his games, and then comments on the reasons, not only on the moves '
     '("A Player\'s Motives Criticised in a Specimen Game", ch. IV, §25). That is the whole idea of analysing your own games: the moves are already in your analysis tool; what only you can supply is <i>why you played them</i>.')
quote(W_BOT, 'Botvinnik was commissioned to annotate two games from the match', 'the need for objectivity.')
h2('The five steps')
points([
    ('<b>1. Straight after the game, write down what you were thinking</b> at the two or three moments that decided it — before you look at anything. Reported from several coaches\' guides: note your reasoning and mark the key moments first.', ['pruijssers', 'chesscom-analyze']),
    ('<b>2. Go through the game once without the engine.</b> Where did you feel unsure? Where did the position turn? What would you play now? Reported as the central point of chess.com\'s own guide, of GM Roeland Pruijssers\' guide, and of Botvinnik\'s approach as chess.com describes it.', ['pruijssers', 'chesscom-analyze']),
    ('<b>3. Only then switch on the engine</b> and compare, much as you would check an answer key (Pruijssers\' advice, as summarised). Your tool\'s report goes here.', ['pruijssers']),
    ('<b>4. For each big mistake, find the reason, not just the better move.</b> GM Noël Studer is reported as calling this the step almost everyone skips: without it your decision-making does not change and the mistake comes back.', ['studer']),
    ('<b>5. Put it on a list.</b> GM Axel Smith\'s method, as reported from <i>Pump Up Your Rating</i>: keep a list of your mistakes and sort them into categories. The My Games page on this site is that list.', ['smith-pump']),
])
h2('Reading the engine\'s report')
table(['Mark', 'Meaning (Wikipedia, Chess annotation symbols)'], [
    ['??', verbatim(W_ANN, 'The double question mark "??" indicates a blunder, a critically bad mistake. Typical moves that receive double question marks are those that overlook a tactic that wins substantial material, overlook a checkmate, or miss a winning move after a severe mistake by the opponent.')],
    ['?', verbatim(W_ANN, 'A single question mark "?" indicates that the annotator thinks that the move is a mistake and should not have been played.')],
    ['?!', verbatim(W_ANN, 'A question mark followed by an exclamation mark "?!" usually indicates that the annotator believes the move to be dubious or questionable but to possibly have merits or be difficult to refute.')],
], cites=[W_ANN])
points([
    ('<b>Start with the blunders, and only those.</b> At your level they decide the game; inaccuracies do not. A move marked ?? "may result in an immediately lost position, turn a won position into a draw, lose an important piece or otherwise severely worsen the player\'s position."', [W_ANN]),
    ('<b>For every blunder, ask which step of the safety check would have caught it.</b> "Especially among amateur and novice players, blunders often occur because of a faulty thought process where players do not consider the opponent\'s forcing moves."', [W_BL]),
    ('<b>Look at the clock too.</b> Where did the time go — and how much was left when the game ended?', [W_TT, 'studer']),
    ('<b>Losses first.</b> And be honest in the notes: Botvinnik found that knowing his analysis would be read "made him aware of the need for objectivity".', [W_BOT]),
])
h2('A checklist for each game')
checklist('review', [
    'Before opening the analysis: two or three sentences on what I thought decided the game.',
    'Played through once without the engine; marked the moves where I was unsure.',
    'Engine report: listed the blunders (??) only.',
    'For each blunder: what was I thinking, and which of the four safety-check questions would have stopped it?',
    'Checked the clock: time left at the end; any move that took too long or too little.',
    'Logged the two or three decisive mistakes under My Games.',
    'One sentence: what I will do differently in the next game.',
], resettable=True)
note('The checklist wording is mine; each item is one of the sourced steps above. Tick it off game by game — the ticks reset with the button.')
drill('#/games', 'Open My Games', 'Recent games from chess.com, the mistake log, and what it says you should train.', 'wR')

# =============================================================================================
chapter('training-plan', 'A training plan to 1300', 'What to do with the hours you have, and what the sources say counts as training.', 12)

quote(W_PRAC, 'it is now quite clear that the number of hours of merely engaging in activities', 'than deliberate practice', loc='K. Anders Ericsson, quoted in Wikipedia')
quote('cap', 'Once again I must call attention to the fact that a book cannot by itself teach how to play.', 'will the student be able to learn.', loc='Part I, ch. II, §12')
points([
    ('<b>Playing is not the same as training.</b> Ericsson: hours of "merely engaging in activities, such as playing music, chess and soccer" help far less than practice aimed at a specific weakness with feedback.', [W_PRAC]),
    ('<b>Your own games are the core.</b> ChessDojo\'s programme is reported as calling game analysis the most substantial route to improvement, with playing and annotating your own games as a central task.', ['chessdojo']),
    ('<b>Play slower when you can.</b> The same programme is reported to set minimum time controls of 30 minutes plus increment for players under 800 and 45 plus 15 from 800 to 1200 — far slower than 10 minutes. Heisman and Silman are likewise reported as recommending longer games for players who hang pieces. If rapid is what you have time for, 15+10 gives the safety check more room than 10+0.', ['chessdojo', 'heisman', 'silman-hanging']),
    ('<b>Tactics: easy and repeated, plus slow and exact.</b> Heisman\'s reported advice is to repeat easy problems until you recognise them at sight; the Woodpecker Method repeats one fixed set in shrinking time; Studer and Yusupov are reported as insisting on solving fully before moving.', ['heisman', 'woodpecker', 'studer', 'yusupov']),
    ('<b>Endgames by playing them out.</b> Capablanca on the rook mate: "While it may be monotonous, it is worth while for the beginner to practice such things, as it will teach him the proper handling of his pieces."', ['cap']),
    ('<b>Openings last.</b> Capablanca\'s book gives the endgame first, then the middlegame, then the openings — "so that the advance may not only be gradual but homogeneous".', ['cap']),
], title='What the sources agree on')
h2('A week built from this site')
note('This plan is my arrangement of the material; the proportions follow the points above (your games first, tactics and the safety habit daily, endgames by practice, openings last). Adjust it to your time.<br><br>'
     '<b>Every day you play (about 40 minutes besides the games):</b> the six steps on the Home page — vision sprint, Blunder Check, puzzles (some of them blind), one or two endgame positions, a chapter, and a review of one game.<br>'
     '<b>Monday to Friday:</b> two 10-minute games at most, each followed by the review checklist. A third game only after the first two are logged.<br>'
     '<b>Once a week:</b> one longer game (15+10 or slower), or a sparring game here with the blunder alarm on and the clock at 15 minutes; then a full review.<br>'
     '<b>Every two weeks:</b> open My Games and look at the ranking of your mistakes. Re-read the chapter for the top one and do its drills daily until it drops.<br>'
     '<b>Order of the book:</b> Stop blundering → Calculation → Endgames (basic mates and king-and-pawn first) → Pieces → Attack and defence → Openings.')
table(['Milestone', 'What should be true'], [
    ['About 900', 'The safety check runs on most moves: the Blunder Alarm in sparring games fires less than once a game. Queen and rook mates are clean in the trainer.'],
    ['About 1050', 'King-and-pawn positions in the trainer are mastered. You use more than half your clock in a typical game. "Hung a piece" is no longer the top line of your mistake log.'],
    ['About 1200', 'Lucena and Philidor are mastered. Three-move puzzles go at 70% or better, blind mates in two at 80%. You have a set reply to each opening in the map.'],
    ['1300', 'Won positions get won: the "failed to convert" line in the log is rare. Most of your losses are now to better play rather than to one-move oversights.'],
], cap='These checkpoints are mine, tied to the tools on this site rather than to any source; ratings are approximate.')
drill('#/', 'Back to Home: today\'s session', '', 'wP')
