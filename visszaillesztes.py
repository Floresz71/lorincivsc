# Visszaillesztés: a lefordított .xlsx fájlok szövegeit beírja a CSV-be.
# Használat:  python visszaillesztes.py <mappa_a_lefordított_xlsx-ekkel> terkep.json Translations_javitott.csv Translations_magyar.csv
import sys, glob, json, re, os
from openpyxl import load_workbook
mappa, terkep_f, csv_be, csv_ki = sys.argv[1:5]
terkep = json.load(open(terkep_f, encoding='utf-8'))
fordit = {}
for fn in sorted(glob.glob(os.path.join(mappa, '*.xlsx'))):
    ws = load_workbook(fn, read_only=True).active
    for i, (rid, txt) in enumerate(ws.iter_rows(values_only=True, max_col=2)):
        if i == 0 or not rid or not txt: continue
        fordit[str(rid).strip()] = str(txt)
ujak = {}; hibak = []
for rid, info in terkep.items():
    t = fordit.get(rid)
    if t is None: continue
    toks = info['tokens']
    szamok = re.findall(r"\{\s*(\d+)\s*\}", t)
    if sorted(map(int, szamok)) != list(range(1, len(toks) + 1)):
        hibak.append((rid, 'helyorzo hiba', info['src'], t)); continue
    t = re.sub(r"\{\s*(\d+)\s*\}", lambda m: toks[int(m.group(1)) - 1], t)
    if t.count('#') != info['src'].count('#'):
        hibak.append((rid, '# jelek szama eltér', info['src'], t)); continue
    for i in info['ids']: ujak[i] = t
sorok = open(csv_be, encoding='utf-8', newline='').read().split('\n')
ki = []; db = 0
for s in sorok:
    if not s: continue
    k = s[:s.index(',')]
    if k in ujak: s = k + ',' + ','.join([ujak[k]] * 6); db += 1
    ki.append(s)
open(csv_ki, 'w', encoding='utf-8', newline='').write('\n'.join(ki) + '\n')
with open('hibak.txt', 'w', encoding='utf-8') as f:
    for h in hibak: f.write('\n'.join(map(str, h)) + '\n\n')
print('beírt sorok:', db, '| hibás (nem írtam be):', len(hibak), '-> hibak.txt')
