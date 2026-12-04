#!/usr/bin/env python3
"""Fetch pages of the Wikibooks book "Chess Opening Theory" (CC BY-SA 4.0) as raw wikitext and store a plain-text
copy of each in sources/wikibooks/, so quotes in the Openings part can be checked word for word.

    python tools/fetch_wikibooks.py "1. e4 e5 2. Nf3 Nc6 3. Bb5"      # every position along a move sequence
    python tools/fetch_wikibooks.py --lines                            # every position of every line in content/c80_openings.py

A page is named after the moves that lead to it, e.g. Chess_Opening_Theory/1._e4/1...e5/2._Nf3.
"""
import hashlib, html, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'sources' / 'wikibooks'
UA = {'User-Agent': 'project1300-study-site/1.0 (local chess study book)'}
BASE = 'Chess_Opening_Theory'


def page_title(sans, start_white=True):
    parts, ply = [BASE], 0
    for san in sans:
        n = ply // 2 + 1
        parts.append(f'{n}._{san}' if ply % 2 == 0 else f'{n}...{san}')
        ply += 1
    return '/'.join(parts)


def raw(title, tries=5):
    url = 'https://en.wikibooks.org/w/index.php?' + urllib.parse.urlencode({'title': title, 'action': 'raw'})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read().decode('utf-8')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code != 429 or attempt == tries - 1:
                raise
            time.sleep(max(int(e.headers.get('Retry-After') or 0), 5 * (attempt + 1)))


def plain(wikitext):
    """Wikitext -> plain paragraphs. Templates, references, tables and images are removed; link text is kept."""
    t = re.sub(r'<!--.*?-->', '', wikitext, flags=re.S)
    t = re.sub(r'<ref[^>/]*/>', '', t)
    t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
    for _ in range(6):                                   # nested templates
        t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\{\|.*?\|\}', '', t, flags=re.S)        # tables
    t = re.sub(r'\[\[(?:File|Image|Category):[^\]]*\]\]', '', t)
    t = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[\[([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[https?://\S+ ([^\]]*)\]', r'\1', t)
    t = re.sub(r"'{2,}", '', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = html.unescape(t)
    lines = [l.strip() for l in t.split('\n')]
    out, buf = [], []
    for l in lines:
        if not l:
            if buf:
                out.append(' '.join(buf)); buf = []
            continue
        if re.match(r'^=+.*=+$', l):
            if buf:
                out.append(' '.join(buf)); buf = []
            out.append(l)
            continue
        buf.append(l.lstrip('*#:; ').strip())
    if buf:
        out.append(' '.join(buf))
    return '\n\n'.join(p for p in out if p.strip())


def slug(title):
    s = title[len(BASE) + 1:] if title.startswith(BASE + '/') else title
    s = s.replace('/', '_').replace('...', '-').replace('.', '').replace('+', 'ch').replace('#', 'mt').replace('=', '')
    s = re.sub(r'[^A-Za-z0-9_\-]', '', s)
    return s if len(s) < 150 else s[:110] + '_' + hashlib.md5(s.encode()).hexdigest()[:10]


def get(sans, index):
    """Fetch (or reuse) the page for this move sequence. Returns the index entry or None if no page exists."""
    title = page_title(sans)
    key = slug(title)
    if key in index:
        return index[key] if index[key].get('exists') else None
    text, tried = None, [title]
    text = raw(title)
    if text is None and sans and ('+' in sans[-1] or '#' in sans[-1]):
        alt = page_title(sans[:-1] + [sans[-1].rstrip('+#')])
        tried.append(alt)
        text = raw(alt)
        if text is not None:
            title = alt
    hops = 0
    while text is not None and text.lstrip().upper().startswith('#REDIRECT') and hops < 3:
        m = re.search(r'\[\[([^\]|#]+)', text)
        title = m.group(1).strip().replace(' ', '_')
        text = raw(title); hops += 1
    if text is None:
        index[key] = dict(exists=False, title=tried[0])
        return None
    (OUT / f'{key}.txt').write_text(plain(text), encoding='utf-8')
    index[key] = dict(exists=True, title=title, file=f'{key}.txt',
                      url='https://en.wikibooks.org/wiki/' + urllib.parse.quote(title), fetched=time.strftime('%Y-%m-%d'))
    return index[key]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    idx_path = OUT / 'index.json'
    index = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    if '--lines' in sys.argv:
        sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, str(ROOT / 'content'))
        from c80_lines import LINES, OPENINGS, tokens
        seqs = [tokens(o['moves']) for o in OPENINGS]
        for l in LINES:
            seqs.append(tokens(l['moves']))
            for after, v in l.get('vars', []):
                seqs.append(tokens(l['moves'])[:after] + tokens(v))
    else:
        seqs = [re.sub(r'\d+\.+', ' ', a).split() for a in sys.argv[1:]]
    n = 0
    for sans in seqs:
        for k in range(1, len(sans) + 1):
            key = slug(page_title(sans[:k]))
            if key in index:
                if not index[key].get('exists') and k > 2:
                    break                 # no page here, so none deeper along this path either
                continue
            e = get(sans[:k], index)
            n += 1
            print(('ok   ' if e else 'none ') + page_title(sans[:k]), flush=True)
            idx_path.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding='utf-8')
            time.sleep(0.6)
            if not e and k > 2:
                break
    idx_path.write_text(json.dumps(index, indent=1, ensure_ascii=False), encoding='utf-8')
    print(f'{n} fetched; {sum(1 for v in index.values() if v.get("exists"))} pages stored')


if __name__ == '__main__':
    main()
