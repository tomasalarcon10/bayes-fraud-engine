"""Build the two Excel workbooks (Spanish) from outputs/metrics.json:
excel/78_Teoria_Bayes.xlsx     - teoría masticada, fórmulas de clase, trampas y traductor de palabras
excel/78_Esqueleto_Bayes.xlsx  - árbol, Bayes secuencial, matriz de confusión, tasa base y ejercicios tipo parcial
Formulas are stored in Excel's internal (English) form; Excel in Spanish shows them as DISTR.BINOM.N, COMBINAT, etc., with ';'.
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
XL = ROOT / "excel"
F = "Arial"
BLUE, BLACK, GREEN, WHITE = "0000FF", "000000", "008000", "FFFFFF"
YELLOW = PatternFill("solid", fgColor="FFFF00")
HEAD = PatternFill("solid", fgColor="1F2430")
SOFT = PatternFill("solid", fgColor="EEF4F6")
THIN = Border(bottom=Side(style="thin", color="D0D5DD"))
SRC = "Fuente: outputs/metrics.json del repo (Sparkov, enero-abril 2026, 513.046 pagos)."


def font(cell, color=BLACK, bold=False, size=10, italic=False):
    cell.font = Font(name=F, color=color, bold=bold, size=size, italic=italic)


def title(ws, text, sub=None):
    ws["A1"] = text
    font(ws["A1"], bold=True, size=14)
    if sub:
        ws["A2"] = sub
        font(ws["A2"], color="5B6475", italic=True)


def header(ws, row, labels, col=1):
    for j, t in enumerate(labels):
        c = ws.cell(row=row, column=col + j, value=t)
        c.fill = HEAD
        font(c, WHITE, bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="center")


def put(ws, ref, v, color=BLACK, fmt=None, bold=False, fill=None, wrap=False):
    c = ws[ref]
    c.value = v
    font(c, color, bold)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if wrap:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    return c


def widths(ws, w):
    for i, x in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(i)].width = x


def rows(ws, start, data, wrap=True, fmts=None):
    for i, r in enumerate(data):
        for j, v in enumerate(r):
            c = ws.cell(row=start + i, column=1 + j, value=v)
            font(c)
            c.alignment = Alignment(wrap_text=wrap, vertical="top")
            c.border = THIN
            if fmts and fmts[j]:
                c.number_format = fmts[j]


# ---------------------------------------------------------------------------------------------
def teoria(m):
    M = m["model"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Mapa"
    title(ws, "Proyecto 78 · Bayes y detección de fraude: teoría masticada", "Probabilidad y Estadística (IIND2106) · Bloque 1: probabilidad básica, conteo y Bayes")
    rows(ws, 4, [
        ["Hoja", "Qué hay"],
        ["Conceptos", "Cada idea del tema con su definición, fórmula, cómo se escribe en Excel en español y un ejemplo con números reales del proyecto (celdas vivas)."],
        ["Trampas", "Las trampas típicas de los enunciados del parcial, cómo detectarlas y un ejemplo resuelto."],
        ["Traductor", "Frases del enunciado → símbolo de probabilidad → fórmula en Excel."],
        ["Excel_ES", "Funciones que usarás, con su nombre en Excel en español, la sintaxis con ';' y qué devuelven."],
        ["Cómo se evalúa", "Quizzes y parciales en computador, opción múltiple e insertar valor. Herramientas: Excel (en español), Wolfram, Desmos, GeoGebra y la hoja de fórmulas. Redondea solo al final y con los decimales que pide el enunciado."],
    ])
    for c in ws[4]:
        c.fill = HEAD
        font(c, WHITE, bold=True)
    widths(ws, [18, 110])

    ws = wb.create_sheet("Conceptos")
    title(ws, "Conceptos con ejemplo vivo", "Las celdas azules son datos; cámbialos y mira cómo se mueve todo. " + SRC)
    put(ws, "A4", "Datos del ejemplo", bold=True)
    inputs = [("P(F) = tasa base de fraude", M["prior"]), ("P(A | F) = P(monto alto | fraude)", M["p_given_fraud"][0]), ("P(A | F') = P(monto alto | no fraude)", M["p_given_legit"][0]),
              ("P(H | F) = P(hora atípica | fraude)", M["p_given_fraud"][2]), ("P(H | F') = P(hora atípica | no fraude)", M["p_given_legit"][2])]
    for i, (lab, v) in enumerate(inputs):
        put(ws, f"A{5 + i}", lab)
        put(ws, f"B{5 + i}", v, BLUE, "0.0000").comment = Comment(SRC, "Claude")
    header(ws, 11, ["Concepto", "Definición en palabras", "Fórmula", "En Excel (español)", "Ejemplo con los datos", "Resultado"])
    data = [
        ["Complemento", "Probabilidad de que NO ocurra.", "P(F') = 1 − P(F)", "=1-B5", "P(no fraude)", "=1-B5"],
        ["Regla de la multiplicación", "Probabilidad de que ocurran las dos cosas.", "P(A ∩ F) = P(A | F)·P(F)", "=B6*B5", "P(monto alto y fraude)", "=B6*B5"],
        ["Probabilidad total", "Sumar por todas las ramas que llevan al evento.", "P(A) = P(A|F)P(F) + P(A|F')P(F')", "=B6*B5+B7*(1-B5)", "P(monto alto)", "=B6*B5+B7*(1-B5)"],
        ["Teorema de Bayes", "Voltear la condicional: de P(A|F) a P(F|A).", "P(F|A) = P(A|F)P(F) / P(A)", "=B6*B5/(B6*B5+B7*(1-B5))", "P(fraude | monto alto)", "=B6*B5/(B6*B5+B7*(1-B5))"],
        ["Razón de verosimilitud (LR)", "Cuántas veces más probable es la evidencia si hay fraude.", "LR = P(A|F) / P(A|F')", "=B6/B7", "LR del monto alto", "=B6/B7"],
        ["Odds (momios)", "Probabilidad a favor sobre en contra.", "odds = p / (1 − p)", "=B5/(1-B5)", "Odds previos de fraude", "=B5/(1-B5)"],
        ["Bayes en odds", "Odds posteriores = odds previos × LR. Mismo resultado que Bayes.", "odds' = odds · LR ; p' = odds'/(1+odds')", "=(B5/(1-B5)*B6/B7)/(1+B5/(1-B5)*B6/B7)", "P(fraude | monto alto) por odds", "=(B5/(1-B5)*B6/B7)/(1+B5/(1-B5)*B6/B7)"],
        ["Bayes secuencial", "El posterior de un paso es el prior del siguiente (si los eventos son independientes dado F).", "P(F|A,H) = P(H|F)P(F|A) / [P(H|F)P(F|A) + P(H|F')(1−P(F|A))]", "=B8*F15/(B8*F15+B9*(1-F15))", "P(fraude | monto alto y hora atípica)", "=B8*F15/(B8*F15+B9*(1-F15))"],
        ["Independencia", "A y B son independientes si saber una no cambia la otra.", "P(A ∩ B) = P(A)·P(B)  ⇔  P(A|B) = P(A)", "=SI(ABS(PAB-PA*PB)<1E-9;\"Sí\";\"No\")", "¿Monto alto es independiente de fraude? Compara P(A|F) con P(A)", "=IF(ABS(B6-F14)<0.000001,\"Sí\",\"No: P(A|F) ≠ P(A)\")"],
        ["Excluyentes ≠ independientes", "Excluyentes: no pueden pasar juntos (P(A∩B)=0). Dos eventos excluyentes con probabilidad > 0 NUNCA son independientes.", "P(A ∩ B) = 0", "—", "Fraude y no fraude son excluyentes: P(F ∩ F') = 0, pero P(F)·P(F') da esto (≠ 0), así que no son independientes", "=B5*(1-B5)"],
        ["Al menos uno", "Más fácil por complemento: 1 − P(ninguno).", "P(al menos 1) = 1 − (1 − p)^n", "=1-(1-p)^n", "Si 20 pagos al azar, P(al menos un fraude)", "=1-(1-B5)^20"],
        ["Sensibilidad", "De los fraudes reales, cuántos marca el sistema.", "VP / (VP + FN)", "=VP/(VP+FN)", "Igual a P(alerta | fraude)", "=B6"],
        ["Especificidad", "De los legítimos, cuántos deja pasar.", "VN / (VN + FP)", "=VN/(VN+FP)", "1 − P(alerta | no fraude)", "=1-B7"],
        ["Precisión (VPP)", "De las alertas, cuántas son fraude. Es Bayes.", "VP / (VP + FP)", "=VP/(VP+FP)", "Igual a P(fraude | alerta)", "=F15"],
    ]
    for i, r in enumerate(data):
        rr = 12 + i
        for j, v in enumerate(r):
            c = ws.cell(row=rr, column=1 + j)
            c.value = ("Escribe: " + v) if j == 3 and v.startswith("=") else v
            font(c, bold=(j == 0))
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = THIN
        ws.cell(row=rr, column=6).number_format = "0.0000"
    widths(ws, [26, 44, 38, 34, 34, 14])

    ws = wb.create_sheet("Trampas")
    title(ws, "Trampas de enunciado y cómo no caer", "Las que más aparecen en los parciales de PyE")
    header(ws, 4, ["Trampa", "Cómo aparece en el enunciado", "Cómo detectarla", "Ejemplo resuelto", "Resultado"])
    tr = [
        ["Confundir P(A|F) con P(F|A)", "\"El 62% de los fraudes tiene monto alto. ¿Qué probabilidad hay de que un pago con monto alto sea fraude?\"", "La pregunta empieza por lo que YA SABES (el pago tiene monto alto): eso va después de la barra.", "P(F|A) por Bayes, no 0,62", "=Conceptos!F15"],
        ["Ignorar la tasa base", "Pruebas \"muy precisas\" sobre eventos raros.", "Si P(F) es pequeña, P(F|alerta) puede ser baja aunque la sensibilidad sea alta. Siempre multiplica por P(F).", "P(F|A) con P(F)=0,1%", "=Conceptos!B6*0.001/(Conceptos!B6*0.001+Conceptos!B7*(1-0.001))"],
        ["\"Al menos uno\"", "\"Probabilidad de que al menos una alerta sea fraude\".", "Usa el complemento: 1 − P(ninguno).", "1 − (1 − 0,3)^5", "=1-(1-0.3)^5"],
        ["\"Al menos k\" en binomial", "\"Al menos 15 de 40\".", "En Excel la acumulada da P(X ≤ k). Al menos 15 = 1 − P(X ≤ 14), NO 1 − P(X ≤ 15).", "1 − DISTR.BINOM.N(14;40;0,31;VERDADERO)", "=1-_xlfn.BINOM.DIST(14,40,0.31,TRUE)"],
        ["\"Más de\" vs \"al menos\"", "\"Más de 15\" = 16 o más.", "Más de k: 1 − P(X ≤ k). Al menos k: 1 − P(X ≤ k − 1).", "1 − DISTR.BINOM.N(15;40;0,31;VERDADERO)", "=1-_xlfn.BINOM.DIST(15,40,0.31,TRUE)"],
        ["Porcentajes \"de los que\" vs \"del total\"", "\"El 2% de las alertas...\" vs \"el 2% de los pagos...\".", "Lo que va después de \"de\" es la condición (el denominador).", "P(F ∩ A) vs P(F | A)", "=Conceptos!F13"],
        ["Cambio de unidades", "\"21 por cada mil\", \"2,1 por mil\", \"0,21%\".", "Pasa todo a proporción entre 0 y 1 antes de operar: 21 por mil = 0,021.", "21/1000", "=21/1000"],
        ["Independiente ≠ excluyente", "\"Los eventos son mutuamente excluyentes, ¿son independientes?\"", "Si son excluyentes y ambos tienen probabilidad > 0, NO son independientes: P(A∩B)=0 ≠ P(A)P(B).", "P(A)P(B) con P(A)=0,3 y P(B)=0,2", "=0.3*0.2"],
        ["Con o sin reemplazo", "\"Se revisan 8 de las 60 alertas\".", "Sin reemplazo en población finita: hipergeométrica, no binomial.", "DISTR.HIPERGEOM.N(3;8;18;60;FALSO)", "=_xlfn.HYPGEOM.DIST(3,8,18,60,FALSE)"],
        ["Redondear antes de tiempo", "\"Responda con 4 decimales\".", "Trabaja con la celda completa y redondea solo la respuesta final: REDONDEAR(x;4).", "Bayes redondeando P(A) a 2 decimales en el paso intermedio", "=ROUND(Conceptos!B6*Conceptos!B5/ROUND(Conceptos!F14,2),4)"],
        ["Árbol que no suma 1", "Ramas de un mismo nodo mal planteadas.", "Las ramas que salen de un nodo siempre suman 1; las hojas, en total, también.", "Suma de las 4 hojas del árbol (hoja Arbol del esqueleto)", "=Conceptos!B6*Conceptos!B5+(1-Conceptos!B6)*Conceptos!B5+Conceptos!B7*(1-Conceptos!B5)+(1-Conceptos!B7)*(1-Conceptos!B5)"],
    ]
    rows(ws, 5, tr, fmts=[None, None, None, None, "0.0000"])
    widths(ws, [28, 44, 52, 40, 14])

    ws = wb.create_sheet("Traductor")
    title(ws, "Traductor de palabras", "Del español del enunciado a la probabilidad y a Excel")
    header(ws, 4, ["Frase en el enunciado", "Símbolo", "En Excel (español)"])
    rows(ws, 5, [
        ["\"dado que\", \"si se sabe que\", \"entre los que\", \"de los que\"", "P(A | B): B va después de la barra", "Escribe: =P_AyB/P_B"],
        ["\"y\", \"ambos\", \"simultáneamente\"", "P(A ∩ B)", "Escribe: =P_A*P_B_dado_A"],
        ["\"o\", \"al menos uno de los dos\"", "P(A ∪ B) = P(A) + P(B) − P(A ∩ B)", "Escribe: =P_A+P_B-P_AyB"],
        ["\"no\", \"ninguno\"", "P(A') = 1 − P(A)", "Escribe: =1-P_A"],
        ["\"a lo sumo k\", \"máximo k\", \"no más de k\"", "P(X ≤ k)", "DISTR.BINOM.N(k;n;p;VERDADERO)"],
        ["\"menos de k\"", "P(X ≤ k − 1)", "DISTR.BINOM.N(k-1;n;p;VERDADERO)"],
        ["\"al menos k\", \"mínimo k\", \"k o más\"", "1 − P(X ≤ k − 1)", "1-DISTR.BINOM.N(k-1;n;p;VERDADERO)"],
        ["\"más de k\"", "1 − P(X ≤ k)", "1-DISTR.BINOM.N(k;n;p;VERDADERO)"],
        ["\"exactamente k\"", "P(X = k)", "DISTR.BINOM.N(k;n;p;FALSO)"],
        ["\"entre a y b\" (incluidos)", "P(X ≤ b) − P(X ≤ a − 1)", "DISTR.BINOM.N(b;n;p;VERDADERO)-DISTR.BINOM.N(a-1;n;p;VERDADERO)"],
        ["\"la probabilidad de que sea fraude si hubo alerta\"", "P(F | alerta) = precisión = VPP", "Bayes"],
        ["\"la proporción de fraudes que detecta\"", "P(alerta | F) = sensibilidad", "Escribe: =VP/(VP+FN)"],
        ["\"falsa alarma\", \"falso positivo\"", "P(alerta | F')", "Escribe: =FP/(FP+VN)"],
    ])
    widths(ws, [52, 40, 60])

    ws = wb.create_sheet("Excel_ES")
    title(ws, "Funciones de Excel en español para este tema", "En el parcial Excel está en español: separador ';', VERDADERO = acumulada (≤), FALSO = puntual (=)")
    header(ws, 4, ["Función (español)", "Sintaxis", "Qué devuelve", "Ejemplo", "Resultado"])
    ex = [
        ["DISTR.BINOM.N", "DISTR.BINOM.N(k; n; p; acumulado)", "Binomial: k éxitos en n intentos independientes con probabilidad p", "DISTR.BINOM.N(14;40;0,31;VERDADERO)", "=_xlfn.BINOM.DIST(14,40,0.31,TRUE)"],
        ["DISTR.HIPERGEOM.N", "DISTR.HIPERGEOM.N(k; n_muestra; éxitos_pobl; N; acumulado)", "Hipergeométrica: muestreo sin reemplazo", "DISTR.HIPERGEOM.N(3;8;18;60;FALSO)", "=_xlfn.HYPGEOM.DIST(3,8,18,60,FALSE)"],
        ["COMBINAT", "COMBINAT(n; k)", "Combinaciones de n en k (sin orden)", "COMBINAT(60;8)", "=COMBIN(60,8)"],
        ["PERMUTACIONES", "PERMUTACIONES(n; k)", "Permutaciones de n en k (con orden)", "PERMUTACIONES(10;3)", "=PERMUT(10,3)"],
        ["SUMAPRODUCTO", "SUMAPRODUCTO(rango1; rango2)", "Suma de productos: probabilidad total en una sola fórmula", "SUMAPRODUCTO({0,6;0,3;0,1};{0,01;0,03;0,08})", "=SUMPRODUCT({0.6;0.3;0.1},{0.01;0.03;0.08})"],
        ["POTENCIA", "POTENCIA(base; exponente)", "Para \"al menos uno\": 1 − POTENCIA(1−p; n)", "1-POTENCIA(0,7;5)", "=1-POWER(0.7,5)"],
        ["REDONDEAR", "REDONDEAR(x; decimales)", "Redondeo final de la respuesta", "REDONDEAR(0,123456;4)", "=ROUND(0.123456,4)"],
        ["CONTAR.SI.CONJUNTO", "CONTAR.SI.CONJUNTO(rango1; criterio1; ...)", "Contar casos que cumplen varias condiciones (tablas de contingencia)", "—", "—"],
    ]
    rows(ws, 5, ex, fmts=[None, None, None, None, "0.000000"])
    widths(ws, [22, 46, 52, 42, 14])
    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    return wb


# ---------------------------------------------------------------------------------------------
def esqueleto(m):
    M, T = m["model"], m["test"]
    wb = Workbook()
    ws = wb.active
    ws.title = "Leeme"
    title(ws, "Proyecto 78 · Esqueleto: Bayes paso a paso con datos reales", "Todo se calcula con fórmulas nativas; cambia los datos y se recalcula.")
    rows(ws, 4, [
        ["Convención", "Significado"],
        ["Texto azul", "Dato de entrada (viene del proyecto en Python o del enunciado)"],
        ["Texto negro", "Fórmula"],
        ["Texto verde", "Viene de otra hoja"],
        ["Fondo amarillo", "Celda que puedes cambiar para experimentar (interruptores 1/0, prior, umbral)"],
        ["Hojas", "Datos → Arbol → Secuencial → Matriz → Tasa_base → Ejercicios (tipo parcial, con respuesta)"],
        ["Fuente", SRC + " Eventos: monto alto, lejos de casa (>120 km), hora atípica (22:00-03:59), dispositivo nuevo."],
    ])
    for c in ws[4]:
        c.fill = HEAD
        font(c, WHITE, bold=True)
    ws["B8"].fill = YELLOW
    font(ws["B5"], BLUE)
    font(ws["B7"], GREEN)
    widths(ws, [18, 110])

    # Datos -------------------------------------------------------------
    ws = wb.create_sheet("Datos")
    title(ws, "Datos: conteos de enero-abril y probabilidades con suavizado de Laplace", SRC)
    put(ws, "A4", "Pagos con fraude (n_F)")
    put(ws, "B4", M["n_fraud"], BLUE, "#,##0")
    put(ws, "A5", "Pagos legítimos (n_F')")
    put(ws, "B5", M["n_legit"], BLUE, "#,##0")
    put(ws, "A6", "P(F) tasa base")
    put(ws, "B6", "=B4/(B4+B5)", fmt="0.0000")
    put(ws, "A7", "Suavizado de Laplace (α)")
    put(ws, "B7", 1, BLUE)
    header(ws, 9, ["Evento", "Casos con fraude", "Casos legítimos", "P(E | F)", "P(E | F')", "LR si ocurre", "LR si no ocurre"])
    names = ["Monto alto", "Lejos de casa", "Hora atípica", "Dispositivo nuevo"]
    for i, n in enumerate(names):
        r = 10 + i
        pf, pl = M["p_given_fraud"][i], M["p_given_legit"][i]
        cf = round(pf * (M["n_fraud"] + 2) - 1)
        cl = round(pl * (M["n_legit"] + 2) - 1)
        put(ws, f"A{r}", n, bold=True)
        put(ws, f"B{r}", cf, BLUE, "#,##0")
        put(ws, f"C{r}", cl, BLUE, "#,##0")
        put(ws, f"D{r}", f"=(B{r}+$B$7)/($B$4+2*$B$7)", fmt="0.0000")
        put(ws, f"E{r}", f"=(C{r}+$B$7)/($B$5+2*$B$7)", fmt="0.0000")
        put(ws, f"F{r}", f"=D{r}/E{r}", fmt="0.00")
        put(ws, f"G{r}", f"=(1-D{r})/(1-E{r})", fmt="0.0000")
    put(ws, "A15", "Por qué Laplace: si un evento nunca apareció en una clase, P = 0 y Bayes da 0 o 1 para siempre. Sumar α a cada conteo lo evita.", wrap=True)
    ws.merge_cells("A15:G15")
    ws.row_dimensions[15].height = 30
    widths(ws, [26, 16, 16, 12, 12, 12, 14])

    # Arbol -------------------------------------------------------------
    ws = wb.create_sheet("Arbol")
    title(ws, "Árbol de probabilidad: fraude y monto alto", "Primera rama: ¿es fraude? Segunda rama: ¿tiene monto alto? Las hojas son probabilidades conjuntas.")
    put(ws, "A5", "Nodo raíz", bold=True)
    put(ws, "C4", "Fraude (F)", bold=True)
    put(ws, "C5", "=Datos!B6", GREEN, "0.0000")
    put(ws, "C9", "No fraude (F')", bold=True)
    put(ws, "C10", "=1-C5", fmt="0.0000")
    put(ws, "E3", "Monto alto | F")
    put(ws, "E4", "=Datos!D10", GREEN, "0.0000")
    put(ws, "E6", "No monto alto | F")
    put(ws, "E7", "=1-E4", fmt="0.0000")
    put(ws, "E8", "Monto alto | F'")
    put(ws, "E9", "=Datos!E10", GREEN, "0.0000")
    put(ws, "E11", "No monto alto | F'")
    put(ws, "E12", "=1-E9", fmt="0.0000")
    put(ws, "G2", "Hoja (conjunta)", bold=True)
    put(ws, "G3", "P(F ∩ A)")
    put(ws, "G4", "=C5*E4", fmt="0.000000", fill=SOFT)
    put(ws, "G6", "P(F ∩ A')")
    put(ws, "G7", "=C5*E7", fmt="0.000000", fill=SOFT)
    put(ws, "G8", "P(F' ∩ A)")
    put(ws, "G9", "=C10*E9", fmt="0.000000", fill=SOFT)
    put(ws, "G11", "P(F' ∩ A')")
    put(ws, "G12", "=C10*E12", fmt="0.000000", fill=SOFT)
    put(ws, "A15", "Chequeo: las 4 hojas suman 1", bold=True)
    put(ws, "D15", "=G4+G7+G9+G12", fmt="0.000000")
    put(ws, "A16", "P(A) por probabilidad total = P(F∩A) + P(F'∩A)", bold=True)
    put(ws, "D16", "=G4+G9", fmt="0.000000")
    put(ws, "A17", "P(F | A) por Bayes = P(F∩A) / P(A)", bold=True)
    put(ws, "D17", "=G4/D16", fmt="0.0000")
    put(ws, "A18", "P(F | A') = P(F∩A') / P(A')", bold=True)
    put(ws, "D18", "=G7/(G7+G12)", fmt="0.0000")
    put(ws, "A20", "Lectura: aunque el 62% de los fraudes tiene monto alto, solo cerca de 1 de cada 3 pagos con monto alto es fraude. La tasa base pesa.", wrap=True)
    ws.merge_cells("A20:G20")
    ws.row_dimensions[20].height = 30
    for r in (4, 7, 9, 12):
        ws[f"F{r}"] = "→"
        font(ws[f"F{r}"], color="9AA3B2")
    for r in (5, 10):
        ws[f"B{r}"] = "→"
        ws[f"D{r}"] = "→"
        font(ws[f"B{r}"], color="9AA3B2")
        font(ws[f"D{r}"], color="9AA3B2")
    widths(ws, [14, 4, 16, 6, 20, 4, 18])

    # Secuencial -------------------------------------------------------
    ws = wb.create_sheet("Secuencial")
    title(ws, "Bayes secuencial: el posterior de cada paso es el prior del siguiente", "Cambia los interruptores (1 = ocurrió, 0 = no ocurrió) y el prior")
    put(ws, "A4", "Prior P(F)")
    put(ws, "B4", "=Datos!B6", GREEN, "0.0000", fill=YELLOW)
    header(ws, 6, ["Paso", "¿Ocurrió? (1/0)", "P(evidencia | F)", "P(evidencia | F')", "Numerador", "Denominador", "P(F) después", "Odds después", "LR del paso"])
    put(ws, "A7", "Inicio")
    put(ws, "G7", "=B4", fmt="0.0000")
    put(ws, "H7", "=G7/(1-G7)", fmt="0.0000")
    sw = m["example"]["events"]
    for i, n in enumerate(names):
        r = 8 + i
        put(ws, f"A{r}", n, bold=True)
        put(ws, f"B{r}", sw[i], BLUE, fill=YELLOW)
        put(ws, f"C{r}", f"=IF(B{r}=1,Datos!D{10 + i},1-Datos!D{10 + i})", fmt="0.0000")
        put(ws, f"D{r}", f"=IF(B{r}=1,Datos!E{10 + i},1-Datos!E{10 + i})", fmt="0.0000")
        put(ws, f"E{r}", f"=C{r}*G{r - 1}", fmt="0.000000")
        put(ws, f"F{r}", f"=C{r}*G{r - 1}+D{r}*(1-G{r - 1})", fmt="0.000000")
        put(ws, f"G{r}", f"=E{r}/F{r}", fmt="0.0000")
        put(ws, f"H{r}", f"=H{r - 1}*I{r}", fmt="0.0000")
        put(ws, f"I{r}", f"=C{r}/D{r}", fmt="0.00")
    put(ws, "A13", "Posterior final", bold=True)
    put(ws, "G13", "=G11", fmt="0.0000", bold=True)
    put(ws, "A14", "Mismo resultado por odds: odds_final / (1 + odds_final)", bold=True)
    put(ws, "G14", "=H11/(1+H11)", fmt="0.0000", bold=True)
    put(ws, "A15", "Respuesta a 4 decimales (REDONDEAR)", bold=True)
    put(ws, "G15", "=ROUND(G13,4)", fmt="0.0000", bold=True)
    put(ws, "A16", "Python (bayes.py) para el ejemplo por defecto", bold=True)
    put(ws, "G16", m["example"]["steps"][-1], BLUE, "0.0000")
    ch = LineChart()
    ch.title = "P(fraude) después de cada evento"
    ch.y_axis.title = "P(F)"
    ch.add_data(Reference(ws, min_col=7, min_row=7, max_row=11), titles_from_data=False)
    ch.set_categories(Reference(ws, min_col=1, min_row=7, max_row=11))
    ch.height, ch.width = 7.5, 16
    ch.roundedCorners = False
    ch.legend = None
    ch.title.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.y_axis.number_format = "0%"
    ws.add_chart(ch, "A18")
    widths(ws, [44, 14, 16, 16, 13, 13, 13, 13, 11])

    # Matriz -------------------------------------------------------------
    ws = wb.create_sheet("Matriz")
    title(ws, "Matriz de confusión (mayo-junio, 341.704 pagos)", "Conteos del proyecto en Python; las métricas son fórmulas.")
    for k, (lab, key, col) in enumerate((("Umbral 0,5", "half", "B"), ("Umbral por costo", "cost", "F"))):
        c0 = 1 + 4 * k
        L = get_column_letter
        a, b, c = L(c0), L(c0 + 1), L(c0 + 2)
        put(ws, f"{a}4", lab, bold=True)
        put(ws, f"{a}5", "Umbral")
        put(ws, f"{b}5", T[key]["threshold"], BLUE, "0.0000")
        put(ws, f"{b}7", "Fraude real", bold=True)
        put(ws, f"{c}7", "Legítimo", bold=True)
        put(ws, f"{a}8", "Alerta", bold=True)
        put(ws, f"{a}9", "Sin alerta", bold=True)
        put(ws, f"{b}8", T[key]["tp"], BLUE, "#,##0", fill=SOFT)
        put(ws, f"{c}8", T[key]["fp"], BLUE, "#,##0")
        put(ws, f"{b}9", T[key]["fn"], BLUE, "#,##0")
        put(ws, f"{c}9", T[key]["tn"], BLUE, "#,##0", fill=SOFT)
        for i, (n, f) in enumerate((("Sensibilidad = VP/(VP+FN)", f"={b}8/({b}8+{b}9)"), ("Especificidad = VN/(VN+FP)", f"={c}9/({c}9+{c}8)"),
                                    ("Precisión = VP/(VP+FP)", f"={b}8/({b}8+{c}8)"), ("Exactitud = (VP+VN)/total", f"=({b}8+{c}9)/SUM({b}8:{c}9)"),
                                    ("F1 = 2·P·S/(P+S)", f"=2*{b}13*{b}11/({b}13+{b}11)"))):
            put(ws, f"{a}{11 + i}", n)
            put(ws, f"{b}{11 + i}", f, fmt="0.00%")
    put(ws, "A18", "Umbral por costo esperado", bold=True)
    put(ws, "A19", "Costo de revisar una alerta (USD)")
    put(ws, "B19", m["review_cost_usd"], BLUE, "0.00")
    put(ws, "A20", "Costo de un fraude no detectado (USD, promedio)")
    put(ws, "B20", m["avg_fraud_usd"], BLUE, "0.00")
    put(ws, "A21", "Marcar si P(F|E) ≥ C_rev / (C_rev + C_fraude)")
    put(ws, "B21", "=B19/(B19+B20)", fmt="0.0000")
    put(ws, "A22", "Lectura: la exactitud del umbral 0,5 se ve alta porque casi todo es legítimo; con eventos raros mira sensibilidad y precisión.", wrap=True)
    ws.merge_cells("A22:G22")
    ws.row_dimensions[22].height = 30
    widths(ws, [30, 14, 14, 4, 30, 14, 14])

    # Tasa base -------------------------------------------------------------
    ws = wb.create_sheet("Tasa_base")
    title(ws, "Efecto de la tasa base", "Misma evidencia (interruptores de la hoja Secuencial), distinto prior")
    header(ws, 4, ["Prior P(F)", "Posterior P(F | evidencia)"])
    priors = [0.0001, 0.0005, 0.001, 0.002, 0.005, 0.01, 0.02, 0.025, 0.05, 0.1, 0.2, 0.3]
    for i, p in enumerate(priors):
        r = 5 + i
        put(ws, f"A{r}", p, BLUE, "0.00%")
        put(ws, f"B{r}", f"=(A{r}/(1-A{r})*PRODUCT(Secuencial!$I$8:$I$11))/(1+A{r}/(1-A{r})*PRODUCT(Secuencial!$I$8:$I$11))", fmt="0.00%")
    ch = LineChart()
    ch.title = "Posterior según el prior"
    ch.y_axis.title = "P(F | evidencia)"
    ch.x_axis.title = "Prior"
    ch.add_data(Reference(ws, min_col=2, min_row=5, max_row=16), titles_from_data=False)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=16))
    ch.height, ch.width = 7.5, 16
    ch.roundedCorners = False
    ch.legend = None
    ch.title.overlay = False
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ws.add_chart(ch, "D4")
    widths(ws, [14, 24])

    # Ejercicios -------------------------------------------------------------
    ws = wb.create_sheet("Ejercicios")
    title(ws, "Ejercicios tipo parcial (con respuesta)", "Intenta primero en la hoja en blanco de tu cuaderno; los datos en azul vienen del enunciado.")
    ex = [
        ("1. Bayes con unidades cruzadas",
         "Una fintech colombiana procesa pagos con tarjeta. Según su comité de riesgo, 25 de cada 10.000 pagos son fraudulentos. Su modelo marca el 93% de los fraudes, pero también genera falsas alarmas en 21 de cada mil pagos legítimos. Si un pago fue marcado, ¿cuál es la probabilidad de que sea fraude? Responda con 4 decimales.",
         [("P(F)", "=25/10000"), ("P(alerta | F)", 0.93), ("P(alerta | F')", "=21/1000")],
         "=ROUND(B{0}*B{1}/(B{1}*B{0}+B{2}*(1-B{0})),4)",
         "Trampa: \"21 de cada mil\" es 0,021, no 0,21; y se pide P(F|alerta), no 0,93."),
        ("2. Dos alertas seguidas",
         "Con los datos del punto 1, un segundo modelo independiente (dado el estado real) tiene sensibilidad 80% y falsas alarmas del 5%. Si ambos modelos marcan el pago, ¿cuál es la probabilidad de fraude? 4 decimales.",
         [("Posterior del punto 1 (sin redondear)", "=B{p1}*B{p1b}/(B{p1b}*B{p1}+B{p1c}*(1-B{p1}))"), ("P(alerta2 | F)", 0.80), ("P(alerta2 | F')", 0.05)],
         "=ROUND(B{1}*B{0}/(B{1}*B{0}+B{2}*(1-B{0})),4)",
         "Trampa: el posterior del punto 1 es el nuevo prior; usa la celda completa, no el valor redondeado."),
        ("3. Al menos 15 fraudes de 40 alertas",
         "En un día llegan 40 alertas y cada una es fraude con probabilidad 0,31, de forma independiente. ¿Cuál es la probabilidad de que al menos 15 sean fraude? 4 decimales.",
         [("n", 40), ("p", 0.31), ("k", 15)],
         "=ROUND(1-_xlfn.BINOM.DIST(B{2}-1,B{0},B{1},TRUE),4)",
         "Trampa: al menos 15 = 1 − P(X ≤ 14). En Excel: 1-DISTR.BINOM.N(14;40;0,31;VERDADERO)."),
        ("4. Auditoría sin reemplazo",
         "De 60 alertas del mes, 18 resultaron fraude. Un auditor revisa 8 alertas al azar sin reemplazo. ¿Probabilidad de encontrar exactamente 3 fraudes? 4 decimales.",
         [("N", 60), ("Éxitos en la población", 18), ("Muestra", 8), ("k", 3)],
         "=ROUND(_xlfn.HYPGEOM.DIST(B{3},B{2},B{1},B{0},FALSE),4)",
         "Trampa: sin reemplazo → hipergeométrica: DISTR.HIPERGEOM.N(3;8;18;60;FALSO). Con binomial saldría distinto."),
        ("5. Probabilidad total por canal",
         "El 60% de los pagos llega por la app, el 30% por la web y el 10% por datáfono. La tasa de fraude es 1% en la app, 3% en la web y 8% en datáfono. Si un pago es fraude, ¿qué probabilidad hay de que haya llegado por la web? 4 decimales.",
         [("P(app)", 0.6), ("P(web)", 0.3), ("P(datáfono)", 0.1), ("P(F|app)", 0.01), ("P(F|web)", 0.03), ("P(F|datáfono)", 0.08)],
         "=ROUND(B{1}*B{4}/(B{0}*B{3}+B{1}*B{4}+B{2}*B{5}),4)",
         "Trampa: primero P(F) total = Σ P(canal)·P(F|canal) (SUMAPRODUCTO); luego Bayes."),
        ("6. Umbral por costo en pesos",
         "Revisar una alerta cuesta COP 20.000 y un fraude no detectado cuesta en promedio USD 542 (TRM 4.000 COP/USD). ¿A partir de qué probabilidad de fraude conviene marcar un pago? 4 decimales.",
         [("Costo revisión (COP)", 20000), ("Costo fraude (USD)", 542), ("TRM (COP por USD)", 4000)],
         "=ROUND(B{0}/(B{0}+B{1}*B{2}),4)",
         "Trampa: pasar todo a la misma moneda antes de comparar."),
    ]
    header(ws, 4, ["Ejercicio", "Dato", "Valor"])
    r = 5
    anchors = {}
    for k, (name, text, data, formula, trap) in enumerate(ex):
        put(ws, f"A{r}", name, bold=True, fill=SOFT)
        ws.merge_cells(f"A{r}:F{r}")
        r += 1
        put(ws, f"A{r}", text, wrap=True)
        ws.merge_cells(f"A{r}:F{r}")
        ws.row_dimensions[r].height = 58
        r += 1
        cells = []
        for lab, v in data:
            put(ws, f"A{r}", lab)
            if isinstance(v, str) and "{p1}" in v:
                v = v.format(p1=anchors[0][0], p1b=anchors[0][1], p1c=anchors[0][2])
                put(ws, f"B{r}", v, fmt="0.000000")
            else:
                put(ws, f"B{r}", v, BLUE, "0.0000" if isinstance(v, float) or (isinstance(v, str) and "/" in v) else "#,##0")
            cells.append(r)
            r += 1
        anchors[k] = cells
        put(ws, f"A{r}", "Respuesta", bold=True)
        put(ws, f"B{r}", formula.format(*cells), fmt="0.0000", bold=True, fill=YELLOW)
        r += 1
        put(ws, f"A{r}", trap, wrap=True)
        font(ws[f"A{r}"], color="B3412E", italic=True)
        ws.merge_cells(f"A{r}:F{r}")
        ws.row_dimensions[r].height = 30
        r += 2
    widths(ws, [42, 16, 14, 14, 14, 14])
    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    return wb


def main():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    XL.mkdir(exist_ok=True)
    teoria(m).save(XL / "78_Teoria_Bayes.xlsx")
    esqueleto(m).save(XL / "78_Esqueleto_Bayes.xlsx")


if __name__ == "__main__":
    main()
