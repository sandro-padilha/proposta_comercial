import sys, re, copy
import openpyxl
SRC, OUT = sys.argv[1:3]
wb = openpyxl.load_workbook(SRC); w = wb.worksheets[0]
last = w.max_row; assert w['B16'].value == 'REGIONAL NORTE'
w.move_range(f'A16:L{last}', rows=1, translate=True)         # abre a linha 16 para 'Execução de obras'
w['E3'] = '=E183'; w['E183'] = '=SUM(E7:E182)'
w.auto_filter.ref = 'A4:L182'
# outras abas: referências à WBS (linhas >= 16) sobem 1
pat = re.compile(r"(WBS_Cronograma!\$?[A-Z]{1,2}\$?)(\d+)(:\$?[A-Z]{1,2}\$?)?(\d+)?")
def bump(m):
    r1 = int(m.group(2)); n1 = r1 + 1 if r1 >= 16 else r1
    if m.group(3):
        r2 = int(m.group(4)); n2 = r2 + 1 if r2 >= 16 else r2
        return f'{m.group(1)}{n1}{m.group(3)}{n2}'
    return f'{m.group(1)}{n1}'
for n in ('Curva_Orcamentaria', 'Resumo_Blocos'):
    for row in wb[n].iter_rows():
        for c in row:
            if isinstance(c.value, str) and 'WBS_Cronograma!' in c.value and '#REF!' not in c.value: c.value = pat.sub(bump, c.value)
# nova linha 16 (resumo 'Execução de obras')
for c in range(1, 13): w.cell(16, c)._style = copy.copy(w.cell(17, c)._style)
reg = [r for r in range(17, 183) if str(w.cell(r, 2).value).startswith('REGIONAL')]
assert len(reg) == 3, reg
w['B16'] = 'Execução de obras'
w['F16'] = '=NETWORKDAYS(G16,H16)'; w['L16'] = '=H16-G16'
w['G16'] = '=MIN(' + ','.join(f'G{r}' for r in reg) + ')'; w['H16'] = '=MAX(' + ','.join(f'H{r}' for r in reg) + ')'
# EDT conforme o MS Project
def conv(c, row):
    c = str(c)
    if c in ('1',) or c.startswith('1.'): return '2' + c[1:]
    if c == '2' or c.startswith('2.'): return '3' + c[1:]
    if c == '3' or c.startswith('3.'): return '4.1' + c[1:]
    if c == '4' or c.startswith('4.'): return '4.2' + c[1:]
    if c == '5' or c.startswith('5.'): return '4.3' + c[1:]
    raise ValueError(c)
w['A5'] = '1'
for r in range(6, 183):
    if r == 16: w['A16'] = '4'; continue
    v = w.cell(r, 1).value
    if v is None: continue
    w.cell(r, 1).value = conv(v, r)
w['B190'] = ('Estrutura e IDs idênticos ao MS Project: a linha 0 do projeto (resumo) não consta na planilha; ID 1 = Inicio Projeto (linha 5); ID = nº da linha − 4. '
             'A linha 16 (Execução de obras) e os EDT 4.1 / 4.2 / 4.3 espelham o cronograma do Project.')
w['B190']._style = copy.copy(w['B186']._style)
wb.save(OUT)
print('ok', reg, w.max_row)
