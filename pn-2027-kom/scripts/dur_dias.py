import sys, copy, re
import openpyxl
SRC, OUT = sys.argv[1:3]
wb = openpyxl.load_workbook(SRC); w = wb.worksheets[0]
LAST = 181
pat = re.compile(r'(?<![A-Z!])(\$?)F(\$?\d+)')
# 1) coluna L = duração em dias corridos (entradas / fórmulas originais da coluna F)
w['L4'] = 'Duração (dias corridos)'
w['L4']._style = copy.copy(w['F4']._style)
w.column_dimensions['L'].width = 16
leaf, summ = 0, 0
for r in range(5, LAST + 1):
    f = w.cell(r, 6)
    if f.value is None: continue
    l = w.cell(r, 12); l._style = copy.copy(f._style)
    l.value = f.value                      # número de entrada ou '=H-G' (dias corridos)
    is_formula_dates = isinstance(f.value, str) and f.value.startswith('=')
    if is_formula_dates: summ += 1
    else: leaf += 1
# 2) datas passam a depender da coluna L (corridos); valores permanecem iguais
for r in range(5, LAST + 1):
    for c in (7, 8):
        cell = w.cell(r, c)
        if isinstance(cell.value, str) and cell.value.startswith('='):
            cell.value = pat.sub(lambda m: f'{m.group(1)}L{m.group(2)}', cell.value)
# 3) coluna F = duração em dias úteis (dias do MS Project), a partir das datas
for r in range(5, LAST + 1):
    f = w.cell(r, 6)
    if w.cell(r, 12).value is None: continue
    l = w.cell(r, 12).value
    milestone = (l == 0)
    f.value = '=0' if milestone else f'=NETWORKDAYS(G{r},H{r})'
    f.number_format = '0'
    # F passa a ser fórmula: fonte preta (entradas ficam azuis na coluna L)
    ft = copy.copy(f.font); ft = openpyxl.styles.Font(name=ft.name, size=ft.size, bold=ft.bold, italic=ft.italic, color='000000'); f.font = ft
w['F4'] = 'Duração (dias)'
w.auto_filter.ref = 'A4:L181'
w['B187'] = ('Duração (dias): dias úteis (seg–sex, sem feriados) = NETWORKDAYS(Início; Término), unidade "dias" do MS Project; marcos = 0. '
             'As datas seguem calculadas pela coluna L (Duração em dias corridos, "diasd"), que passa a ser a entrada editável.')
w['B187']._style = copy.copy(w['B186']._style)
wb.save(OUT)
print('folhas', leaf, 'resumos', summ)
