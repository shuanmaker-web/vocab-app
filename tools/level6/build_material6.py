"""Build data/material6.json (字彙王 Level 6 單字學習) from tools/level6/words_*.txt, and point each
Level 6 question's wid at its word. Only touches data/material6.json and data/questions6.json (wid only).
Usage: python3 tools/level6/build_material6.py"""
import json, glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
words, errs, seen = [], [], {}
for path in sorted(glob.glob(os.path.join(ROOT, 'tools', 'level6', 'words_*.txt'))):
    unit = None
    for ln, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('@unit'): unit = int(line.split()[1]); continue
        p = line.split('|')
        if len(p) != 4: errs.append(f'{path}:{ln}: need 4 fields'); continue
        w, pos, zh, ex = p
        wid = 'm6-' + re.sub(r"[^a-z0-9]+", '-', w.split('/')[0].lower()).strip('-')
        if wid in seen and w[0].isupper(): wid += '-cap'   # e.g. Parliament (英國國會) vs parliament
        if wid in seen: errs.append(f'{ln}: duplicate {w} (also U{seen[wid]})')
        seen[wid] = unit
        if '/' in pos and '｜' not in zh: errs.append(f'{ln}: {w} multi-POS needs ｜')
        if '｜' in zh and zh.count('｜') != pos.count('/'): errs.append(f'{ln}: {w} pos/zh parts mismatch')
        if '……' in zh or '(+' in zh: errs.append(f'{ln}: {w} zh format')
        key = max(re.findall(r"[A-Za-z]+", w.split('/')[0]), key=len)[:4]
        if pos != 'phr.' and not re.search(re.escape(key), ex, re.I): errs.append(f'{ln}: {w} example does not contain the word?')
        words.append({'id': wid, 'w': w, 'pos': pos, 'zh': zh, 'list': f'Unit {unit}', 'unit': unit, 'ex': ex})
if errs: print('\n'.join(errs)); sys.exit(1)
units = sorted({w['unit'] for w in words})
json.dump({'meta': {'source': '字彙王 Level 6 課本單字(照片轉錄)', 'units': units, 'words': len(words),
                    'note': f'Level 6 共 Unit 1–25;已轉錄 Unit {units[0]}–{units[-1]}(主字 + 衍生字/同/反/形似/易混淆/溫故/字根字首,不含片語)'},
           'words': words}, open(os.path.join(ROOT, 'data', 'material6.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# link questions → words (answer may be inflected: complements, eyelashes, collided …)
qp = os.path.join(ROOT, 'data', 'questions6.json'); qd = json.load(open(qp, encoding='utf-8'))
byw = {w['w'].lower(): w['id'] for w in words}
def find(a):
    a = a.lower()
    for c in [a, a[:-1], a[:-2], a[:-3], a[:-2] + 'e', a[:-1] + 'e', a[:-3] + 'y']:
        if c in byw: return byw[c]
miss = []
for q in qd['questions']:
    wid = find(q['ans'])
    if wid: q['wid'] = wid
    else: miss.append(f"U{q['unit']}#{q['no']} {q['ans']}")
json.dump(qd, open(qp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'OK: {len(words)} words, units {units}; per unit', {u: sum(w["unit"] == u for w in words) for u in units})
print('answers not found in word list:', miss or 'none')
