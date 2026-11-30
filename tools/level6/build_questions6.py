"""Build data/questions6.json (字彙王 Level 6 練習題本) from tools/level6/uNN-uMM.txt source files.
Only touches data/questions6.json. Ids: L6-u<unit>-<no>; wid: m6-<base word>.
Usage: python3 tools/level6/build_questions6.py   (reads every tools/level6/u*.txt)"""
import json, re, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
qs, errs = [], []
for path in sorted(glob.glob(os.path.join(ROOT, 'tools', 'level6', 'u*.txt'))):
    unit, box = None, None
    for ln, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        if line.startswith('@unit'): unit = int(line.split()[1]); box = None; continue
        p = line.split('|'); kind = p[0]
        if kind == 'BOX': box = p[1].split(';'); continue
        no, q, ans, pos, zh = int(p[1]), p[2], p[3], p[4], p[5]
        typ = {'F': 'fill', 'M': 'mcq', 'X': 'match'}[kind]
        opts = p[6].split(';') if kind == 'M' else (box[:] if kind == 'X' else None)
        where = f'{os.path.basename(path)}:{ln} U{unit}#{no}'
        if kind == 'F':
            m = re.search(r'([A-Za-z]*)_{2,}([A-Za-z]*)', q)
            if not m or not ans.lower().startswith(m.group(1).lower()) or not ans.lower().endswith(m.group(2).lower()): errs.append(f'{where}: hint letters do not match {ans}')
            full = q[:m.start()] + ans + q[m.end():]
        else:
            if q.count('______') != 1: errs.append(f'{where}: need exactly one ______')
            if ans not in opts: errs.append(f'{where}: answer {ans} not in options')
            full = q.replace('______', ans)
        if kind == 'M' and len(opts) != 4: errs.append(f'{where}: mcq needs 4 options')
        if kind == 'X' and len(opts) != 6: errs.append(f'{where}: box needs 6 options')
        if '……' in zh: errs.append(f'{where}: use a single …')
        item = {'id': f'L6-u{unit}-{no}', 'unit': unit, 'no': no, 'type': typ, 'q': q, 'ans': ans, 'wid': 'm6-' + ans.lower(), 'pos': pos, 'zh': zh, 'full': full}
        if opts: item['opts'] = opts
        qs.append(item)
ids = [q['id'] for q in qs]
if len(ids) != len(set(ids)): errs.append('duplicate ids')
for u in sorted({q['unit'] for q in qs}):
    nos = sorted(q['no'] for q in qs if q['unit'] == u)
    if nos != list(range(1, 21)): errs.append(f'Unit {u}: question numbers {nos}')
    for b in range(11, 21, 5):  # each match box: 5 answers, all different
        a = [q['ans'] for q in qs if q['unit'] == u and b <= q['no'] < b + 5]
        if len(set(a)) != 5: errs.append(f'Unit {u} match {b}-{b+4}: repeated answers {a}')
if errs: print('\n'.join(errs)); sys.exit(1)
qs.sort(key=lambda q: (q['unit'], q['no']))
units = sorted({q['unit'] for q in qs})
out = {'meta': {'source': '字彙王 Level 6 練習題(照片轉錄)', 'units': units, 'questions': len(qs),
                'note': f'Level 6 共 Unit 1–25;已轉錄 Unit {units[0]}–{units[-1]},答案與中文釋義依官方解答'}, 'questions': qs}
with open(os.path.join(ROOT, 'data', 'questions6.json'), 'w', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print(f'OK: {len(qs)} questions, units {units}')
