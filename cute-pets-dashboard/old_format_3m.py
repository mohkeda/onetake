"""The old monthly workbook (النتائج الشهريه) for the last month next to the two months before it:
1) income statement, three months with % of revenue and the change against each earlier month, 2) summary box,
3) categories by month with the clustered bar chart, 4) pie of the last month's categories.
Usage: python3 old_format_3m.py m1.json m2.json m3.json out.html   (oldest first; data files as old_format_report.py)
The data files hold the business's figures: keep them out of the (public) repository."""
import math, json, sys, re
M = [json.load(open(p, encoding='utf-8')) for p in sys.argv[1:-1]]
K = len(M); last = M[-1]
f = lambda v: f'{v:,.2f}'
def pct(a, b): return f'{a / b * 100:.2f}%' if b else ''
MN = [m['MONTHS'][-1] for m in M]
def merge(sec):
    keys = []
    for m in M:
        for k, _ in m[sec]:
            if k not in keys: keys.append(k)
    return [(k, [dict(m[sec]).get(k, 0) for m in M]) for k in keys]
REV, ADM, OPX = merge('REV'), merge('ADM'), merge('OPX')
tot = lambda L: [sum(v[i] for _, v in L) for i in range(K)]
r, a, o = tot(REV), tot(ADM), tot(OPX)
e = [a[i] + o[i] for i in range(K)]; n = [r[i] - e[i] for i in range(K)]; tx = [m['TAX'] for m in M]
COGS = ('تكلفة البضاعه المباعه', 'تكلفه بضاعه الجملة')
g = [r[i] - sum(v[i] for k, v in OPX if k in COGS) for i in range(K)]
def d(old, new, cost=False):
    x = new - old
    if abs(x) < 0.005: return '<td class="n">—</td>'
    cls = 'up' if ((x < 0) if cost else (x > 0)) else 'dn'
    tag = f' ({x / abs(old) * 100:+.0f}%)' if old else ' (جديد)'
    return f'<td class="n {cls}">{f(x)}{tag}</td>'
def diffs(vs, cost): return ''.join(d(vs[j], vs[-1], cost) for j in range(K - 2, -1, -1))
DH = ''.join(f'<td class="b">الفرق عن {MN[j]}</td>' for j in range(K - 2, -1, -1))
H = '<tr class="h">' + DH + ''.join(f'<td class="b">%</td><td class="b">{MN[i]}</td>' for i in range(K - 1, -1, -1)) + '<td class="b">البيان</td></tr>'
def line(l, vs, cost=False, cls=''):
    return f'<tr class="{cls}">' + diffs(vs, cost) + ''.join(f'<td class="n">{pct(vs[i], r[i])}</td><td class="n">{f(vs[i])}</td>' for i in range(K - 1, -1, -1)) + f'<td>{l}</td></tr>'
W = 2 * K + (K - 1) + 1
sec = lambda t: f'<tr class="s"><td colspan="{W - 1}"></td><td class="b">{t}</td></tr>'
name = re.search(r'لـ(.*?) عن', last['TITLE']); name = name.group(1) if name else ''
rows = f'<tr class="t"><td colspan="{W}" class="b c" style="direction:rtl">النتائج الشهريه لـ{name} — {MN[-1]} مقارنة بـ{" و".join(MN[:-1][::-1])}</td></tr>' + H
rows += sec('أولا الإيرادات') + ''.join(line(l, v) for l, v in REV) + line('إجمالي الإيرادات', r, cls='s b')
rows += sec('ثانيا المصروفات') + line('المصاريف الاداريه', a, True, 's b') + ''.join(line(l, v, True) for l, v in ADM)
rows += line('المصاريف التشغيليه', o, True, 's b') + ''.join(line(l, v, True) for l, v in OPX)
rows += line('إجمالي المصروفات', e, True, 's b') + line('صافي الربح / الخسارة', n, cls='g b')
rows += line('ضريبة الدخل', tx, True) + line('صافي الربح بعد الضريبة', [n[i] - tx[i] for i in range(K)], cls='g b')
page1 = f'<table class="x is">{rows}</table>'
# summary box like the old sheet
def srow(l, vs, cls, cost=False): return f'<tr class="{cls}">' + diffs(vs, cost) + ''.join(f'<td class="n b">{f(vs[i])}</td>' for i in range(K - 1, -1, -1)) + f'<td class="b">{l}</td></tr>'
sm = '<tr class="h">' + DH + ''.join(f'<td class="b">{MN[i]}</td>' for i in range(K - 1, -1, -1)) + '<td class="b">البيان</td></tr>'
sm += srow('اجمالي الايرادات', r, 'gr') + srow('مجمل الربح (بعد تكلفة البضاعه)', g, 'lg') + srow('المصاريف الاداريه', a, 'or', True)
sm += srow('المصاريف التشغيليه (بدون تكلفة البضاعه)', [o[i] - (r[i] - g[i]) for i in range(K)], 'or', True) + srow('اجمالي المصاريف', e, 'rd', True)
sm += srow('صافي الربح أو الخساره', n, 'pu') + srow('صافي الربح بعد الضريبة', [n[i] - tx[i] for i in range(K)], 'pu')
sm += f'<tr><td colspan="{K - 1}"></td>' + ''.join(f'<td class="n">{pct(n[i], r[i])}</td>' for i in range(K - 1, -1, -1)) + '<td>هامش صافي الربح</td></tr>'
sm += f'<tr><td colspan="{K - 1}"></td>' + ''.join(f'<td class="n">{pct(g[i], r[i])}</td>' for i in range(K - 1, -1, -1)) + '<td>هامش مجمل الربح</td></tr>'
page2 = f'<h3>الملخص</h3><table class="x sum">{sm}</table>'
# categories: the last file's CATS already hold the same three months
CATS = last['CATS']; MONTHS = last['MONTHS']; J = len(MONTHS)
ct = [sum(c[1][i] for c in CATS) for i in range(J)]
crow = '<tr class="h">' + (f'<td class="b">الفرق عن {MONTHS[-2]}</td>' if J > 1 else '') + ''.join(f'<td class="b">{MONTHS[i]}</td>' for i in range(J - 1, -1, -1)) + '<td class="b">التصنيف</td></tr>'
for nm, vs in CATS + [['الإجمالي', ct]]:
    crow += f'<tr class="{"s b" if nm == "الإجمالي" else ""}">' + (d(vs[-2], vs[-1]) if J > 1 else '') + ''.join(f'<td class="n">{f(vs[i])}</td>' for i in range(J - 1, -1, -1)) + f'<td>{nm}</td></tr>'
COL = ['#4f81bd', '#c0504d', '#9bbb59', '#8064a2', '#4bacc6']
Wd, Hd, L, B = 1000, 430, 70, 120; nc = max(1, len(CATS)); gw = (Wd - L - 20) / nc; bw = gw * 0.8 / J
top = max([v for _, vs in CATS for v in vs] + [1]); st = 10 ** math.floor(math.log10(top / 8)) if top > 8 else 1
st = next(m * st for m in (1, 2, 2.5, 5, 10) if m * st * 8 >= top); mx = st * 8
svg = f'<svg viewBox="0 0 {Wd} {Hd}" width="100%" style="background:#3a3a3a"><text x="{Wd/2}" y="22" fill="#fff" font-size="15" text-anchor="middle" font-weight="700">' + last.get('CATS_TITLE', 'مبيعات التصنيفات') + ' شهر بشهر</text>'
for k in range(9):
    y = Hd - B - (Hd - B - 40) * k * st / mx
    svg += f'<line x1="{L}" x2="{Wd-20}" y1="{y:.1f}" y2="{y:.1f}" stroke="#666" stroke-width="0.6"/><text x="{L-6}" y="{y+4:.1f}" fill="#ddd" font-size="10" text-anchor="end">{k*st:,.0f}</text>'
for i, (nm, vs) in enumerate(CATS):
    x0 = Wd - 20 - (i + 1) * gw + gw * 0.1
    for j, v in enumerate(vs):
        h = (Hd - B - 40) * max(v, 0) / mx; svg += f'<rect x="{x0 + j*bw:.1f}" y="{Hd-B-h:.1f}" width="{bw-0.5:.1f}" height="{h:.1f}" fill="{COL[j]}"/>'
    svg += f'<text transform="translate({x0 + gw*0.4:.1f},{Hd-B+8}) rotate(-60)" fill="#fff" font-size="10" text-anchor="start">{nm}</text>'
for j, m in enumerate(MONTHS):
    svg += f'<rect x="{Wd/2 + 150 - j*75}" y="{Hd-18}" width="10" height="10" fill="{COL[j]}"/><text x="{Wd/2 + 145 - j*75}" y="{Hd-9}" fill="#fff" font-size="11" text-anchor="end">{m}</text>'
svg += '</svg>'
CT = last.get('CATS_TITLE', 'مبيعات التصنيفات'); note = last.get('CATS_NOTE') or ''
page3 = f'<h3>{CT} — آخر ثلاثة أشهر</h3><div>{svg}</div><table class="x cat" style="margin-top:10px">{crow}</table>' + (f'<p style="text-align:center;color:#555;font-size:10px">{note}</p>' if note else '')   # chart first, the short table under it
oc = sorted(((nm, vs[-1]) for nm, vs in CATS if vs[-1] > 0), key=lambda t: -t[1]); ot = sum(v for _, v in oc) or 1
PC = ['#9bbb59','#8064a2','#4bacc6','#f79646','#4f81bd','#c0504d','#2c4d75','#772c2a','#5f7530','#4d3b62','#276a7c','#b65708','#729aca','#cd7371','#afc97a','#a491c0','#6fbdd3','#f9ab6b','#3b6596','#9e4a48']
cx, cy, R = 400, 330, 230; a0 = -math.pi / 2; pie = f'<svg viewBox="0 0 800 700" width="100%"><text x="400" y="40" text-anchor="middle" font-size="20" font-weight="700">حصص {"البراندات" if last.get("CATS_TITLE") else "التصنيفات"} — {MONTHS[-1]}</text>'
for k, (nm, v) in enumerate(oc):
    a1 = a0 + 2 * math.pi * v / ot; big = 1 if a1 - a0 > math.pi else 0
    pie += f'<path d="M{cx},{cy} L{cx + R*math.cos(a0):.1f},{cy + R*math.sin(a0):.1f} A{R},{R} 0 {big} 1 {cx + R*math.cos(a1):.1f},{cy + R*math.sin(a1):.1f} Z" fill="{PC[k % len(PC)]}" stroke="#fff" stroke-width="1"/>'
    am = (a0 + a1) / 2; share = v / ot * 100
    if share >= 1.2:
        rr = R + 34; col = PC[k % len(PC)]
        pie += f'<text x="{cx + rr*math.cos(am):.1f}" y="{cy + rr*math.sin(am):.1f}" font-size="{12 if share < 6 else 14}" text-anchor="middle" fill="{col}">{nm}</text><text x="{cx + rr*math.cos(am):.1f}" y="{cy + rr*math.sin(am) + 15:.1f}" font-size="12" text-anchor="middle" fill="{col}">{share:.1f}%</text>'
    a0 = a1
pie += '</svg>'
small = '، '.join(f'{nm} {v / ot * 100:.1f}%' for nm, v in oc if v / ot * 100 < 1.2)
page4 = f'<div class="pie">{pie}<p style="font-size:11px;color:#555;text-align:center">أقل من 1.2%: {small}</p></div>'
css = '''@page{size:A4;margin:9mm}body{font-family:Calibri,"Noto Naskh Arabic","DejaVu Sans",Arial,sans-serif;font-size:9.5px;color:#000}
.pg{page-break-after:always;direction:rtl}.pg:last-child{page-break-after:auto}h3{text-align:center;margin:6px 0}
table.x{border-collapse:collapse;margin:0 auto;direction:ltr}table.x td{border:1px solid #000;padding:1px 4px;white-space:nowrap;text-align:left}
table.x td:last-child{text-align:right;direction:rtl}table.is{width:100%;font-size:7.6px}table.is td{padding:1px 3px}table.sum{width:92%;font-size:11px}table.sum td{padding:3px 6px}table.cat{width:80%;font-size:8.5px}table.cat td{padding:0 5px}
td.n{direction:ltr}td.b,tr.b td{font-weight:700}td.c{text-align:center!important}.up{color:#006100;background:#c6efce}.dn{color:#9c0006;background:#ffc7ce}
tr.h td{background:#f2f2f2;font-weight:700;text-align:center}tr.s td{background:#f2f2f2}tr.g td{background:#d9ead3}tr.t td{font-size:12px}
tr.lg td{background:#ebf1de}tr.gr td{background:#92d050}tr.or td{background:#fac090}tr.rd td{background:#ff0000;color:#fff}tr.pu td{background:#7f5fa0;color:#fff}
tr td.up{background:#c6efce!important;color:#006100!important}tr td.dn{background:#ffc7ce!important;color:#9c0006!important}.pie{border:1px solid #999;width:70%;margin:20px auto;padding:6px}'''
pages = [page1, page2] + ([page3, page4] if CATS else [])
html = f'<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><style>{css}</style></head><body>' + ''.join(f'<div class="pg">{p}</div>' for p in pages) + '</body></html>'
open(sys.argv[-1], 'w', encoding='utf-8').write(html)
print('net', [round(x, 2) for x in n])
