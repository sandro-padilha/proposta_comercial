import sys, copy, re, datetime as dt
import openpyxl
SRC, OUT = sys.argv[1:3]
wb = openpyxl.load_workbook(SRC); wv = openpyxl.load_workbook(SRC, data_only=True)
w = wb.worksheets[0]; v = wv.worksheets[0]
FIRST = 5                                   # linha 5 = ID 1 ('Inicio Projeto') no MS Project
ID = lambda r: r - FIRST + 1
def asdate(x):
    if isinstance(x, dt.datetime): return x
    m = re.search(r'(\d{2})/(\d{2})/(\d{2})', str(x))
    return dt.datetime(2000 + int(m.group(3)), int(m.group(2)), int(m.group(1)))
assert w.cell(5, 2).value == 'Inicio Projeto'
copc = next(r for r in range(1, w.max_row + 1) if w.cell(r, 2).value == 'Analisar projetos executivos (COPC)')
inicio_end = asdate(v.cell(5, 8).value); copc_end = asdate(v.cell(copc, 8).value)
def fmt(pred_row, lag):
    s = f'{ID(pred_row)}TI'
    if lag: s += f"{lag:+d} diasd"
    return s
# cabeçalho e estilo da nova coluna K
for r in range(4, 182):
    w.cell(r, 11)._style = copy.copy(w.cell(r, 10)._style)
w['K4'] = 'Predecessoras'
w.column_dimensions['K'].width = 20
out = []
# 1) atividades de planejamento/check (itens 1.1-1.5 e 2.1-2.3): predecessora = Inicio Projeto
for r in range(7, 16):
    code = str(w.cell(r, 1).value)
    if code in ('1', '2') or w.cell(r, 2).value is None: continue
    lag = (asdate(v.cell(r, 7).value) - inicio_end).days
    w.cell(r, 11).value = fmt(5, lag); out.append((r, w.cell(r, 2).value, w.cell(r, 11).value))
# 2) primeira atividade de cada bloco de obras: predecessora = Analisar projetos executivos (COPC)
for r in range(16, 182):
    a = str(w.cell(r, 1).value)
    if re.fullmatch(r'\d\.\d\.1', a):
        lag = (asdate(v.cell(r, 7).value) - copc_end).days
        w.cell(r, 11).value = fmt(copc, lag); out.append((r, f"{a} {w.cell(r,2).value.strip()}", w.cell(r, 11).value))
for c in w['K']:
    if c.row >= 5 and c.value: c.alignment = openpyxl.styles.Alignment(horizontal='center', vertical='center')
w.auto_filter.ref = 'A4:K181'
w['B186'] = ('Predecessoras (formato MS Project): ID + tipo + defasagem, ex.: 1TI+10 diasd. ID = nº da linha − 4 (ID 1 = Inicio Projeto, linha 5; ID 6 = Analisar projetos executivos (COPC), linha 10). '
             'Defasagem em dias corridos (unidade diasd do MS Project; dias = úteis) = início da atividade − término da predecessora, para manter as datas atuais (valor negativo = antecipação).')
w['B186']._style = copy.copy(w['B185']._style)
wb.save(OUT)
for o in out: print(o)
print('copc row', copc, 'ID', ID(copc), copc_end.date())
