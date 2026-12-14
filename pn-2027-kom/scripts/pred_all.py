import sys, re, copy, datetime as dt
import openpyxl
SRC, OUT = sys.argv[1:3]
wb = openpyxl.load_workbook(SRC); wv = openpyxl.load_workbook(SRC, data_only=True)
w = wb.worksheets[0]; v = wv.worksheets[0]
ID = lambda r: r - 4
def D(x): return x if isinstance(x, dt.datetime) else dt.datetime.strptime(re.search(r'\d{2}/\d{2}/\d{2}', x).group(0), '%d/%m/%y')
def back(d):  # fim em fim de semana -> sexta
    while d.weekday() > 4: d -= dt.timedelta(days=1)
    return d
def fwd(d):   # início em fim de semana -> segunda
    while d.weekday() > 4: d += dt.timedelta(days=1)
    return d
def fmt(prow, lag):
    return f'{ID(prow)}TI' + (f'{lag:+d} diasd' if lag else '')
STD = {'Obras Concluídas': 'Executar Obras', 'Fiscalização': 'Obras Concluídas', 'Cadastro EO / Integração parcial': 'Fiscalização',
       'Entrega do TCI pela empreiteira / Integração final': 'Cadastro EO / Integração parcial',
       'Abertura de chamado / Atendimento GAT': 'Cadastro EO / Integração parcial', 'Comissionar Equipamentos': 'Cadastro EO / Integração parcial',
       'Equipamentos em Operação': 'Comissionar Equipamentos', 'Encerramento Técnico': 'Equipamentos em Operação', 'Encerramento Contábil': 'Encerramento Técnico'}
B41 = dict(STD); B41.update({'Executar Obras': 'Obra iniciada', 'Fechamento da obra / Cadastro': 'Obras Concluídas', 'Obra energizada': 'Fechamento da obra / Cadastro',
                              'Encerramento Técnico': 'Obra energizada'})
blocks = {}   # prefixo 'x.y' -> {nome: linha}
for r in range(16, 182):
    a = str(w.cell(r, 1).value); b = w.cell(r, 2).value
    m = re.fullmatch(r'(\d\.\d)\.(\d+)', a)
    if m and b: blocks.setdefault(m.group(1), {})[b.strip()] = r
eff_fin = {}  # linha -> data efetiva de término (modelo MS Project simplificado)
def milestone(r): return w.cell(r, 12).value == 0
log, diverg, n = [], 0, 0
for pref, tasks in blocks.items():
    mp = B41 if pref == '4.1' else STD
    order = sorted(tasks.values())
    for r in order:
        name = w.cell(r, 2).value.strip()
        sd, fd_ = D(v.cell(r, 7).value), D(v.cell(r, 8).value)
        if name not in mp:            # primeira atividade (já tem predecessora COPC)
            eff_fin[r] = fd_ if milestone(r) else back(fd_)
            continue
        pr = tasks[mp[name]]
        pf = D(v.cell(pr, 8).value)
        lag = (sd - pf).days
        if milestone(r):
            lag = 0
            eff = eff_fin[pr]
        else:
            tgt = fwd(sd)
            cand = fwd(eff_fin[pr] + dt.timedelta(days=lag))
            if cand != tgt:               # ajusta para o início efetivo coincidir com o da planilha
                lag = (tgt - eff_fin[pr]).days; diverg += 1
            eff = back(fd_)
        eff_fin[r] = eff
        w.cell(r, 11).value = fmt(pr, lag); n += 1
        log.append((r, pref, name[:34], w.cell(r, 11).value))
w['B188'] = ('Predecessoras das atividades dos blocos: Executar Obras → Obras Concluídas → Fiscalização → Cadastro EO → (TCI, GAT e Comissionar) → Equipamentos em Operação → Enc. Técnico → Enc. Contábil. '
             'Bloco 4.1 (rede MT): Obra iniciada → Executar Obras → Obras Concluídas → Fiscalização / Fechamento da obra → Obra energizada → Enc. Técnico → Enc. Contábil. Defasagens em dias corridos (diasd).')
w['B188']._style = copy.copy(w['B186']._style)
wb.save(OUT)
print('predecessoras criadas', n, 'ajustes por fim de semana', diverg)
for l in log[:12]: print(l)
