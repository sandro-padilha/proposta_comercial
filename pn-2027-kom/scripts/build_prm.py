from lxml import etree
"""PRM do PN 2027 (RL, RT e TripSaver) a partir do KOM, no template PRM. Slides 9 a 13 não são alterados."""
import sys, copy
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn

KOM, TPL, OUT = sys.argv[1:4]
PROJ = 'Aquisição e Instalação de RL, RT e TripSaver'
kom = Presentation(KOM)
prs = Presentation(TPL)
S = list(prs.slides)
K = list(kom.slides)

# ------------------------------------------------------------------ helpers
def shp(sl, name, nth=0):
    c = [s for s in sl.shapes if s.name == name]
    return c[nth]
def set_runs(par, text):
    rs = par.runs
    if not rs:
        r = par.add_run(); r.text = text; return r
    rs[0].text = text
    for r in rs[1:]: r._r.getparent().remove(r._r)
    return rs[0]
def set_paras(sh, texts, size=None, proto=None):
    """um texto por parágrafo; clona o parágrafo 'proto' (padrão: o 1º não vazio) e remove o resto."""
    tb = sh.text_frame._txBody
    ps = tb.findall(qn('a:p'))
    base = proto if proto is not None else next(p for p in ps if p.findall(qn('a:r')))
    base = copy.deepcopy(base)
    for p in ps: tb.remove(p)
    for t in texts:
        p = copy.deepcopy(base); tb.append(p)
    for pa, t in zip(sh.text_frame.paragraphs, texts):
        r = set_runs(pa, t)
        if size: r.font.size = Pt(size)
def kom_paras(sl, name):
    return [p.text for p in shp(sl, name).text_frame.paragraphs if p.text.strip()]
def eyebrow(sh, lead='PROJECT REVIEW MEETING'):
    p = sh.text_frame.paragraphs[0]; rs = p.runs
    rs[0].text = lead
    if len(rs) == 1:
        rs[0].text = f'{lead}   |   {PROJ}'
    else:
        rs[-1].text = PROJ
        for i, r in enumerate(rs[1:-1]): r.text = '   |   ' if i == 0 else ''
        if len(rs) == 2: rs[-1].text = '   |   ' + PROJ
    # remove parágrafos vazios extras (o template tem um 2º parágrafo vazio)
    tb = sh.text_frame._txBody
    for extra in tb.findall(qn('a:p'))[1:]:
        if not extra.findall(qn('a:r')): tb.remove(extra)
def footer(sh, n):
    p = sh.text_frame.paragraphs[0]; rs = p.runs
    rs[0].text = f'{n:02d}'
    txt = [r for r in rs[1:] if not r.text.strip().isdigit()]
    for r in rs[1:]:
        if r.text.strip().isdigit(): r._r.getparent().remove(r._r)
    txt[0].text = f'  ·  DCMD – {PROJ}'
    for r in txt[1:]: r._r.getparent().remove(r._r)
def drop(sh): sh._element.getparent().remove(sh._element)
def table(sl, name): return shp(sl, name).table

# ================================================================== 1 · Capa
s = S[0]
set_runs(shp(s, 'Capa – projeto').text_frame.paragraphs[0], PROJ)
set_runs(shp(s, 'Pílula GERENTE DO PROJETO').text_frame.paragraphs[1], 'Sandro Padilha')

# ================================================================== 2 · Dados Básicos
s = S[1]
eyebrow(shp(s, 'Eyebrow'))
set_runs(shp(s, 'GERENTE DO PROJETO – valor').text_frame.paragraphs[0], 'Sandro Padilha Dias Junior')
set_runs(shp(s, 'DEPARTAMENTO – valor').text_frame.paragraphs[0], 'DCMD')
set_runs(shp(s, 'OBJETIVO – valor').text_frame.paragraphs[0], 'Qualidade do Produto e Qualidade do Serviço')
esc = shp(s, 'Escopo lista')
ps = esc.text_frame._txBody.findall(qn('a:p'))
P_TXT, P_HEAD, P_BUL = ps[0], ps[2], ps[3]
escopo = [
 ('t', 'Instalação de 12 religadores (RL), 9 reguladores de tensão (RT) e 3 TripSaver, além de 1 remanejamento de RL, em 12 SIGCOs (RL: 9 em 34,5 kV e 3 em 13,8 kV · RT: 8 em 34,5 kV e 1 em 13,8 kV).'),
 ('h', 'Norte'),
 ('b', '92118 – 4 de Araguaína IV: 1 RL 13,8 kV  ·  89267 – LD Xambioá II–Araguanã: 2 RT 34,5 kV'),
 ('b', '89249 – LD Araguaína–Babaçulândia: 1 RT 34,5 kV'),
 ('h', 'Centro'),
 ('b', '90811 – LD UHE Isamu–Ponte Alta: 4 RL e 3 RT 34,5 kV, 0,25 km de RD MT e 2 chaves faca'),
 ('b', '92095 – LD Palmas–Lajeado: 1 RL 34,5 kV  ·  92094 – LD Palmas–Aparecida do Rio Negro: 3 RL 34,5 kV'),
 ('b', '92101 – 8 de Palmas IV: 1 RL 13,8 kV  ·  92102 – 6 de Palmas IV: 1 RL 13,8 kV'),
 ('b', '70838 – LD Cristalândia–Lagoa da Confusão: 1 RT 34,5 kV  ·  70978 – LD Paraíso I–Caseara: 1 RT 34,5 kV e balanceamento de fases'),
 ('h', 'Sul'),
 ('b', '91979 – LD Gurupi–Dueré: 1 RL 34,5 kV e 3 TripSaver  ·  89307 – 1 de Figueirópolis: 1 RT 13,8 kV e remanejamento de 1 RL'),
]
tb = esc.text_frame._txBody
protos = {'t': copy.deepcopy(P_TXT), 'h': copy.deepcopy(P_HEAD), 'b': copy.deepcopy(P_BUL)}
for p in tb.findall(qn('a:p')): tb.remove(p)
for kind, _ in escopo: tb.append(copy.deepcopy(protos[kind]))
for pa, (kind, t) in zip(esc.text_frame.paragraphs, escopo):
    r = set_runs(pa, t); r.font.size = Pt(10)
    if kind == 'h': r.font.bold = True
ben = shp(s, 'Benefícios lista')
set_paras(ben, ['Qualidade do produto: RT elevam o perfil de tensão para 0,945–0,97 pu',
                'Qualidade do serviço: RL reduzem DEC (−1,54) e FEC (−0,5) nos conjuntos atendidos',
                'Base: fichas do PN 2027 (12 SIGCOs)'], size=11)
o = shp(s, 'Orçamento total').text_frame.paragraphs[1].runs
o[0].text = 'R$ '; o[1].text = '5.226.849,32'
d = shp(s, 'Distribuição anual').text_frame.paragraphs[1].runs
d[0].text = 'R$ '; d[1].text = '5.226.849,32'; d[2].text = ' (202'; d[3].text = '7'
c = shp(s, 'Códigos SIGCO').text_frame.paragraphs[1]
set_runs(c, '90811-91979-92118-89267-92094-92095-92101-92102-70838-70978-89249-89307')
footer(shp(s, 'CaixaDeTexto 2'), 2)

# ================================================================== 3 · Considerações anteriores
s = S[2]
eyebrow(shp(s, 'Eyebrow'))
t = table(s, 'Tabela considerações')
row = t.rows[1].cells
set_runs(row[1].text_frame.paragraphs[0], 'A preencher: considerações registradas na ata do KOM de 04/11/2026.')
set_runs(row[2].text_frame.paragraphs[0], 'Sandro Padilha')
set_runs(row[3].text_frame.paragraphs[0], '—')
st = set_runs(row[4].text_frame.paragraphs[0], '—'); st.font.color.rgb = RGBColor(0x98, 0x98, 0x98)
set_runs(row[5].text_frame.paragraphs[0], '—')
footer(shp(s, 'CaixaDeTexto 2'), 3)

# ================================================================== 4 · Resumo (one-pager)
s = S[3]; k3 = K[2]
set_runs(shp(s, 'CaixaDeTexto 2').text_frame.paragraphs[0], PROJ)
set_paras(shp(s, 'Internos'), kom_paras(k3, 'Internos'))
set_paras(shp(s, 'Externos'), kom_paras(k3, 'Externos'), size=8)
set_paras(shp(s, 'Premissas lista'), kom_paras(k3, 'Premissas lista'))
set_paras(shp(s, 'Restrições lista'), kom_paras(k3, 'Restrições lista'))
set_paras(shp(s, 'Penalidades lista'), kom_paras(k3, 'Penalidades lista'), size=7.5)
set_paras(shp(s, 'Riscos lista'), kom_paras(k3, 'Riscos lista'))
# curva: ANTES = cadastro linear (SIACO 08/10/26); DEPOIS = curva da WBS
k_lin = [c.text for c in shp(k3, 'Tabela curva depois').table.rows[1].cells]
k_wbs = [c.text for c in shp(k3, 'Tabela curva antes').table.rows[1].cells]
assert k_lin[0] == '435.571' and k_wbs[2] == '306.656', (k_lin[:3], k_wbs[:3])
for name, vals in (('Tabela curva antes', k_lin), ('Tabela curva depois', k_wbs)):
    tt = table(s, name)
    for cell, v in zip(tt.rows[1].cells, vals): set_runs(cell.text_frame.paragraphs[0], '–' if v.strip() in ('-', '') else v)
set_runs(table(s, 'Tabela curva depois').rows[0].cells[3].text_frame.paragraphs[0], 'Abr')
# aquisições conforme o KOM (2 linhas)
ka = shp(k3, 'Tabela aquisições').table
ta = table(s, 'Tabela aquisições')
for i in (1, 2):
    for cell, kc in zip(ta.rows[i].cells, ka.rows[i].cells): set_runs(cell.text_frame.paragraphs[0], kc.text)
tr3 = ta._tbl.tr_lst[3]; ta._tbl.remove(tr3)
fr = shp(s, 'Tabela aquisições'); fr.height = Emu(sum(r.height for r in ta.rows))
footer(shp(s, 'Rodapé'), 4)

# ================================================================== 5 · Curva orçamentária (detalhe)
s = S[4]; k4 = K[3]
eyebrow(shp(s, 'Eyebrow'))
set_runs(shp(s, 'Curva 1 – título').text_frame.paragraphs[0], 'SIACO – 08/10/2026')
set_runs(shp(s, 'Curva 2 – título').text_frame.paragraphs[0], 'WBS/SIACO – 30/10/2026')
ktabs = sorted([sh for sh in k4.shapes if sh.has_table], key=lambda x: x.top)
k_top, k_bot = ktabs[0].table, ktabs[1].table          # topo = SIACO linear; baixo = WBS
assert k_top.rows[1].cells[3].text == '9.228' and k_bot.rows[4].cells[5].text == '306.656'
ttabs = sorted([sh for sh in s.shapes if sh.has_table], key=lambda x: x.top)
def fill_curve(frame, ksrc):
    tt = frame.table; tbl = tt._tbl
    # estilos por coluna, a partir de células de corpo com texto
    col_rpr = {}
    for r in list(tt.rows)[1:-1]:
        for j, cell in enumerate(r.cells):
            rs = cell.text_frame.paragraphs[0].runs
            if rs and rs[0].text.strip() and j not in col_rpr: col_rpr[j] = copy.deepcopy(rs[0]._r.find(qn('a:rPr')))
    for j in range(len(tt.columns)):
        if j not in col_rpr:
            near = max([c for c in col_rpr if c < j] or [min(col_rpr)])
            col_rpr[j] = copy.deepcopy(col_rpr[near])
    body = list(tbl.tr_lst)[1:-1]; total = tbl.tr_lst[-1]
    need = len(ksrc.rows) - 2
    while len(body) < need:
        nr = copy.deepcopy(body[-1]); total.addprevious(nr); body.append(nr)
    while len(body) > need:
        tbl.remove(body.pop())
    rows = list(tt.rows)
    def put(cell, text, j):
        p = cell.text_frame.paragraphs[0]
        if not p.runs:
            r = p.add_run()
            if j in col_rpr:
                old = r._r.find(qn('a:rPr'))
                if old is not None: r._r.remove(old)
                r._r.insert(0, copy.deepcopy(col_rpr[j]))
        set_runs(p, text)
    for i in range(1, len(ksrc.rows)):
        kc = [c.text for c in ksrc.rows[i].cells]
        is_total = i == len(ksrc.rows) - 1
        vals = (['TOTAL', '', ''] if is_total else [kc[0], kc[1], 'DCMD']) + kc[3:]
        for j, (cell, v) in enumerate(zip(rows[i].cells, vals)):
            v = v.strip()
            if v == '-': v = '–' if is_total else ''
            put(cell, v, j)
    frame.height = Emu(sum(r.height for r in tt.rows))
fill_curve(ttabs[0], k_top); fill_curve(ttabs[1], k_bot)
for fr_ in ttabs:
    for ri, r in enumerate(fr_.table.rows):
        r.height = Emu(150000)
        sz = '600' if ri == 0 else '550'
        for cell in r.cells:
            tcpr = cell._tc.find(qn('a:tcPr'))
            if tcpr is not None: tcpr.set('marT', '9144'); tcpr.set('marB', '9144')
            for el in cell._tc.iter(qn('a:rPr'), qn('a:endParaRPr'), qn('a:defRPr')): el.set('sz', sz)
            for r_ in list(cell._tc.iter(qn('a:r'))):
                if not (r_.findtext(qn('a:t')) or ''): r_.getparent().remove(r_)
            for p_ in cell._tc.iter(qn('a:p')):
                if p_.find(qn('a:endParaRPr')) is None:
                    e = etree.SubElement(p_, qn('a:endParaRPr')); e.set('lang', 'pt-BR'); e.set('sz', sz)
    fr_.height = Emu(sum(r.height for r in fr_.table.rows))
footer(shp(s, 'Rodapé'), 5)

# ================================================================== 6 · Premissas, Restrições e Penalidades
s = S[5]; k5 = K[4]
eyebrow(shp(s, 'Eyebrow'))
prem = [shp(k5, f'Premissa {i}').text_frame.text.strip() for i in range(1, 10)]
Y_PREM = 2010000
for i in range(1, 12):
    nb, nt, tx = shp(s, f'Premissa {i} – nº'), shp(s, f'Premissa {i} – nº texto'), shp(s, f'Premissa {i}')
    if i > len(prem):
        for x in (nb, nt, tx): drop(x)
        continue
    y = Y_PREM
    nb.top = Emu(y); nt.top = Emu(y); nt.height = Emu(274320)
    tx.top = Emu(y - 20000)
    set_paras(tx, [prem[i - 1]], size=10)
    lines = -(-len(prem[i - 1]) // 88)
    Y_PREM += max(330000, lines * 160000 + 150000)
    tx.text_frame.vertical_anchor = None
restr = kom_paras(k5, 'Restrições lista')
restr = [r.replace('(até 31/12/27)', '(até 17/11/27)') for r in restr]
set_paras(shp(s, 'Restrições lista'), restr, size=10)
pen = [p.replace('..', '.') for p in kom_paras(k5, 'Penalidades lista')]
set_paras(shp(s, 'Penalidades lista'), pen, size=9.5)
footer(shp(s, 'CaixaDeTexto 55'), 6)

# ================================================================== 7 · Conceito (só rodapé)
footer(shp(S[6], 'CaixaDeTexto 2'), 7)

# ================================================================== 8 · Riscos (6 linhas, conforme KOM)
s = S[7]; k6 = K[5]
eyebrow(shp(s, 'Eyebrow'))
risks = []
for i in range(1, 7):
    t = [p.text for p in shp(k6, f'Risco {i} – título').text_frame.paragraphs]
    pl = sorted([x for x in k6.shapes if x.name == f'Risco {i} – plano'], key=lambda x: x.left)
    risks.append((t[0], t[1] if len(t) > 1 else '', [p.text for p in pl[0].text_frame.paragraphs if p.text.strip()],
                  [p.text for p in pl[1].text_frame.paragraphs if p.text.strip()]))
proto = {n: copy.deepcopy(shp(s, n)._element) for n in ('Risco 1 – fundo', 'Risco 1 – nº', 'Risco 1 – nº texto', 'Risco 1 – título')}
pa_, pb_ = sorted([x for x in s.shapes if x.name == 'Risco 1 – plano'], key=lambda x: x.left)
proto['pa'] = copy.deepcopy(pa_._element); proto['pb'] = copy.deepcopy(pb_._element)
for x in list(s.shapes):
    if x.name.startswith('Risco '): drop(x)
tree = s.shapes._spTree
Y0, PITCH, H = 1278256, 790000, 676656
lay = {'Risco 1 – fundo': (369619, 0, H), 'Risco 1 – nº': (525067, 146304, None), 'Risco 1 – nº texto': (525067, 146304, None),
       'Risco 1 – título': (1055419, 54864, 566928), 'pa': (4484419, 54864, 566928), 'pb': (8233459, 54864, 566928)}
ids = max(int(e.get('id')) for e in tree.iter(qn('p:cNvPr')))
for k, (tt_, dd, mit, cont) in enumerate(risks, 1):
    y = Y0 + (k - 1) * PITCH
    for key in ('Risco 1 – fundo', 'Risco 1 – nº', 'Risco 1 – nº texto', 'Risco 1 – título', 'pa', 'pb'):
        el = copy.deepcopy(proto[key]); tree.append(el)
        ids += 1; el.find('.//' + qn('p:cNvPr')).set('id', str(ids))
        sh = s.shapes[-1]
        x, dy, h = lay[key]
        sh.left = Emu(x); sh.top = Emu(y + dy)
        if h: sh.height = Emu(h)
        nm = sh.name.replace('Risco 1', f'Risco {k}') if key.startswith('Risco') else f'Risco {k} – plano'
        sh.name = nm
        if key == 'Risco 1 – nº texto': set_runs(sh.text_frame.paragraphs[0], str(k))
        if key == 'Risco 1 – título':
            ps_ = sh.text_frame.paragraphs
            set_runs(ps_[0], tt_); set_runs(ps_[1], dd)
        if key == 'pa': set_paras(sh, mit)
        if key == 'pb': set_paras(sh, cont)
footer(shp(s, 'Rodapé'), 8)
# rodapé e eyebrow ficam acima das linhas
for nm in ('Rodapé', 'Eyebrow'):
    el = shp(s, nm)._element; tree.remove(el); tree.append(el)

# ================================================================== 14 · Obrigado
s = S[13]
for x in list(s.shapes):
    if x.has_text_frame and x.text_frame.text.startswith('Solicito'): drop(x)

prs.save(OUT)
print('ok')
