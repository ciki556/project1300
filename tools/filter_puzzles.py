"""Stream the Lichess puzzle DB (CC0) and keep a stratified sample for the site."""
import zstandard, io, csv, random, json, sys, collections
src, out = sys.argv[1], sys.argv[2]
random.seed(1300)
CATS = {  # category -> lichess theme(s)
 'hanging': ['hangingPiece'], 'mate1': ['mateIn1'], 'mate2': ['mateIn2'], 'mate3': ['mateIn3'],
 'backrank': ['backRankMate'], 'smothered': ['smotheredMate'], 'fork': ['fork'], 'pin': ['pin'], 'skewer': ['skewer'],
 'discovered': ['discoveredAttack'], 'doublecheck': ['doubleCheck'], 'removedefender': ['capturingDefender'],
 'deflection': ['deflection'], 'attraction': ['attraction'], 'trapped': ['trappedPiece'], 'intermezzo': ['intermezzo'],
 'defensive': ['defensiveMove'], 'quiet': ['quietMove'], 'pawnend': ['pawnEndgame'], 'rookend': ['rookEndgame'],
 'queenend': ['queenEndgame'], 'bishopend': ['bishopEndgame'], 'knightend': ['knightEndgame'], 'promotion': ['promotion'],
 'advancedpawn': ['advancedPawn'], 'zugzwang': ['zugzwang'], 'long': ['long'], 'verylong': ['veryLong'],
 'xray': ['xRayAttack'], 'exposedking': ['exposedKing'], 'f2f7': ['attackingF2F7'], 'sacrifice': ['sacrifice'],
}
T2C = collections.defaultdict(list)
for c, ts in CATS.items():
    for t in ts: T2C[t].append(c)
BANDS = [(400,700),(700,900),(900,1100),(1100,1300),(1300,1500),(1500,1700),(1700,1900)]
PER = {'default': 40, 'hanging': 70, 'mate1': 60, 'mate2': 60, 'fork': 60, 'pin': 50, 'pawnend': 70, 'rookend': 70, 'long': 60, 'verylong': 50}
res = collections.defaultdict(list); seen = collections.Counter()
opening = collections.defaultdict(list); oseen = collections.Counter()
def band(r):
    for i,(a,b) in enumerate(BANDS):
        if a <= r < b: return i
    return None
n = 0
with open(src,'rb') as fh:
    rd = csv.reader(io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh), encoding='utf-8'))
    header = next(rd)
    for row in rd:
        n += 1
        pid, fen, moves, rating, rdv, pop, plays, themes, url, otags = row[:10]
        rating = int(rating)
        b = band(rating)
        if b is None or int(rdv) > 90 or int(pop) < 88 or int(plays) < 800: continue
        ths = themes.split()
        rec = [pid, fen, moves, rating, themes, otags, url.replace('https://lichess.org/','')]
        for t in ths:
            for c in T2C.get(t, ()):
                k = (c, b); seen[k] += 1; cap = PER.get(c, PER['default'])
                if len(res[k]) < cap: res[k].append(rec)
                else:
                    j = random.randrange(seen[k])
                    if j < cap: res[k][j] = rec
        if otags and rating < 1700:
            fam = otags.split()[0]
            k = fam; oseen[k] += 1
            if len(opening[k]) < 40: opening[k].append(rec)
            else:
                j = random.randrange(oseen[k])
                if j < 40: opening[k][j] = rec
print('rows', n, file=sys.stderr)
json.dump({'header': header, 'cats': {f'{c}|{b}': v for (c,b),v in res.items()}, 'seen': {f'{c}|{b}': v for (c,b),v in seen.items()},
           'opening': opening, 'oseen': oseen, 'bands': BANDS}, open(out,'w'))
