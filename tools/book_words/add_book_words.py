"""Add 字彙王 book words (not in the question answers) to data/material.json.

Usage:  python3 tools/book_words/add_book_words.py tools/book_words/uNN-uMM.tsv [--apply]
Without --apply it only checks and prints what would be added (dry run).

TSV columns (tab-separated, header row required): unit, word, pos, zh, ex
- Skips (and reports) any word already in the bank in ANY unit.
- Inserts new words after the existing words of the same unit, in TSV order.
- id = "m-<word>"; list = "Unit N". Never edits or reorders existing entries.
"""
import csv, json, sys

POS_OK = {'n.', 'v.', 'adj.', 'adv.', 'prep.', 'conj.', 'pron.'}
path = sys.argv[1]; apply = '--apply' in sys.argv
p = 'data/material.json'
d = json.load(open(p, encoding='utf-8')); ws = d['words']
before = json.dumps(ws, ensure_ascii=False)
have = {w['w'].lower(): w['unit'] for w in ws}; ids = {w['id'] for w in ws}

rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))
add, skip, errs, seen = [], [], [], set()
for r in rows:
    w = r['word'].strip(); u = int(r['unit'])
    if w.lower() in have: skip.append(f"{w} (already in Unit {have[w.lower()]})"); continue
    if w.lower() in seen: errs.append(f'duplicate in TSV: {w}'); continue
    seen.add(w.lower())
    pos = r['pos'].strip()
    if not all(x + '.' in POS_OK for x in pos.rstrip('.').split('./')): errs.append(f'bad pos: {w} {pos}')
    zh = r['zh'].strip()
    if '/' in pos and '｜' not in zh: errs.append(f'multi-pos without ｜ in zh: {w}')
    if '…' in zh.replace('…', '') or '...' in zh: errs.append(f'use a single 「…」: {w}')
    if not r['ex'].strip(): errs.append(f'missing ex: {w}')
    add.append({'id': 'm-' + w.lower().replace(' ', '-'), 'w': w, 'pos': pos, 'zh': zh,
                'list': f'Unit {u}', 'unit': u, 'ex': r['ex'].strip()})
for a in add:
    if a['id'] in ids: errs.append(f"id clash: {a['id']}")
    if not any(w['unit'] == a['unit'] for w in ws): errs.append(f"unit {a['unit']} not in bank")

print(f'to add: {len(add)}  skipped: {len(skip)}')
for s in skip: print('  skip', s)
for e in errs: print('  ERROR', e)
if errs: sys.exit(1)
if not apply: print('dry run — rerun with --apply'); sys.exit(0)

for u in sorted({a['unit'] for a in add}):
    last = max(i for i, w in enumerate(ws) if w['unit'] == u)
    ws[last + 1:last + 1] = [a for a in add if a['unit'] == u]
old = json.loads(before); idx = {w['id']: w for w in ws}
assert all(idx[w['id']] == w for w in old), 'existing entry changed!'
assert len({w['id'] for w in ws}) == len(ws)
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('applied. total words:', len(ws))
