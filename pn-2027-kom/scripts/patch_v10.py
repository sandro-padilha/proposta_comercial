import sys, copy, re, datetime as dt
import openpyxl
from openpyxl.formula.translate import Translator
SRC, OUT = sys.argv[1:3]
wb = openpyxl.load_workbook(SRC)
w = wb['WBS_Cronograma']
D = lambda y, m, d: dt.datetime(y, m, d)
# ---------------------------------------------------------------- 1) planejamento e check (conforme slides)
plan = {6: (D(2026,10,12), D(2026,11,11)), 7: (D(2026,11,9), D(2026,12,9)), 8: (D(2026,11,3), D(2027,2,12)),
        9: (D(2026,11,16), D(2027,2,26)), 10: (D(2027,3,1), D(2027,3,31)),
        12: (D(2027,3,1), D(2027,3,15)), 13: (D(2027,3,15), D(2027,3,22)), 14: (D(2027,3,22), D(2027,4,23))}
for r, (a, b) in plan.items():
    w.cell(r, 7).value = a; w.cell(r, 8).value = b
w['G5'] = '=MIN(G6:G10)'; w['H5'] = '=MAX(H6:H10)'
for c in range(1, 11): w.cell(11, c)._style = copy.copy(w.cell(5, c)._style)
w['A11'] = 2; w['B11'] = 'CHECK CONSISTÊNCIA ORÇAMENTO x PROJETO EXECUTIVO'
w['F11'] = '=H11-G11'; w['G11'] = '=MIN(G12:G14)'; w['H11'] = '=MAX(H12:H14)'
w['B5'] = 'PLANEJAMENTO E SUPRIMENTOS'
# ---------------------------------------------------------------- 2) bloco 4.1 (rede 0,25 km) com as 10 etapas padrão
last = w.max_row
assert w['A59'].value == '4.2' and w['A50'].value == '4.1'
w.move_range(f'A59:J{last}', rows=2, translate=True)        # 4.2 passa a começar na linha 61
w['G49'] = '=MIN(G50:G148)'; w['H49'] = '=MAX(H50:H148)'
name41 = w['B50'].value
for k in range(11):                                         # 4.2 (linhas 61..71) -> 4.1 (linhas 50..60)
    src_r, dst_r = 61 + k, 50 + k
    for c in range(1, 11):
        s = w.cell(src_r, c); t = w.cell(dst_r, c)
        t._style = copy.copy(s._style)
        v = s.value
        if isinstance(v, str) and v.startswith('='):
            v = Translator(v, origin=s.coordinate).translate_formula(t.coordinate)
        t.value = v
    code = w.cell(dst_r, 1).value
    w.cell(dst_r, 1).value = re.sub(r'^4\.2', '4.1', code)
w['B50'] = name41
w['G58'] = D(2027, 6, 9)            # Equipamentos em Operação (conforme slide)
# ---------------------------------------------------------------- 3) energização necessária (ASPO) conforme slides / TM
ops = [r for r in range(1, w.max_row + 1) if isinstance(w.cell(r, 2).value, str) and w.cell(r, 2).value.strip() == 'Equipamentos em Operação']
assert len(ops) == 15, ops
months = [(2027,5),(2027,5),(2027,8),(2027,4),(2027,4),(2027,4),(2027,6),(2027,6),(2027,6),(2027,6),(2027,6),(2027,6),(2027,5),(2027,5),(2027,8)]
for r, (y, m) in zip(ops, months): w.cell(r, 9).value = D(y, m, 1)
# ---------------------------------------------------------------- 4) outras abas: referências à WBS (linhas >= 59 sobem 2) + Curva do 90811
pat = re.compile(r"(WBS_Cronograma!\$?[A-Z]{1,2}\$?)(\d+)(:\$?[A-Z]{1,2}\$?)?(\d+)?")
def bump(m):
    r1 = int(m.group(2)); n1 = r1 + 2 if r1 >= 59 else r1
    if m.group(3):
        r2 = int(m.group(4)); n2 = r2 + 2 if r2 >= 59 else r2
        return f'{m.group(1)}{n1}{m.group(3)}{n2}'
    return f'{m.group(1)}{n1}'
for n in ('Curva_Orcamentaria', 'Resumo_Blocos'):
    ws = wb[n]
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and 'WBS_Cronograma!' in c.value and '#REF!' not in c.value: c.value = pat.sub(bump, c.value)
cv = wb['Curva_Orcamentaria']
assert cv['A8'].value == 90811
cv['F8'] = '=MIN(WBS_Cronograma!G51,WBS_Cronograma!G62,WBS_Cronograma!G73)'
cv['G8'] = '=MAX(WBS_Cronograma!H53,WBS_Cronograma!H64,WBS_Cronograma!H75)'
# ---------------------------------------------------------------- 5) notas
for r in range(1, w.max_row + 1):
    v = w.cell(r, 2).value
    if isinstance(v, str) and v.startswith('Programação regressiva'):
        w.cell(r, 2).value = ('Programação regressiva: data-alvo de operação (célula azul) e, na coluna I, o mês de energização necessário (ASPO – TM/Cadastro CAPEX). '
                              'A folga até o último dia desse mês está na aba Resumo_Blocos.')
pf = wb['Premissas_Fontes']
for r in range(1, pf.max_row + 1):
    v = pf.cell(r, 1).value
    if isinstance(v, str) and v.startswith('5. Equipamentos'):
        pf.cell(r, 1).value = ('5. Equipamentos (RL/RT/TripSaver) recebidos até 31/03/2027 (item 1.5 da WBS); instalações de RL/RT iniciam a partir de 20/04/2027 '
                               '(a rede de 0,25 km do 90811 inicia em 16/03/2027); O.S. da EPS emitida na semana anterior.')
wb.save(OUT)
print('ok', w.max_row, ops)
