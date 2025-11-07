# ------------------------------------------------------------
#                     reportes_logica.py
# ------------------------------------------------------------
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm


from config import DB_CONFIG
print("DB_CONFIG EN USO:", DB_CONFIG)
from db import db 

# === Carpeta de salida (según indicaste) 
REPORTS_DIR = Path(r"C:\Users\tpmas\OneDrive\Documentos\Reportes Pasteleria La dulsura")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# === Nombres de meses en español 
MESES_ES = [
    "", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
]

# === Mapa módulo -> nombre SP ===
SP_MAP = {
    "clientes":         "sp_reporte_clientes",
    "productos":        "sp_reporte_productos",
    "pedidos":          "sp_reporte_pedidos",
    "ventas":           "sp_reporte_ventas",
    "recibos_venta":    "sp_reporte_recibos_venta",
    "recibos_pedidos":  "sp_reporte_recibos_pedidos",
}

# === Helpers ==================================================
def _filename(modulo: str, mes: int, anio: int) -> Path:
    mm = f"{int(mes):02d}"
    return REPORTS_DIR / f"{mm}_{anio}_{modulo}.pdf"

def _titulo(modulo: str, mes: int, anio: int) -> str:
    # Título para el PDF
    nombre_modulo = {
        "clientes": "Clientes",
        "productos": "Productos",
        "pedidos": "Pedidos",
        "ventas": "Ventas",
        "recibos_venta": "Recibos de Ventas",
        "recibos_pedidos": "Recibos de Pedidos",
    }.get(modulo, modulo.capitalize())
    return f"Reporte de {nombre_modulo} — {MESES_ES[int(mes)]} {anio}"

def _fetch_data(sp_name: str, mes: int, anio: int) -> List[Dict]:
    """
    Ejecuta el procedimiento almacenado y devuelve una lista de dicts.
    """
    sql = f"CALL {sp_name}(%s, %s)"
    rows = db.query(sql, (int(mes), int(anio)))
    return rows or []

def _rows_to_table_data(rows: List[Dict]) -> Tuple[List[str], List[List[str]]]:
    """
    Convierte el resultset (lista de dicts) en encabezados y filas (strings).
    Si no hay datos, devuelve encabezados vacíos y una fila 'Sin datos'.
    """
    if not rows:
        return [], [["Sin datos para el período seleccionado."]]

    # Tomamos las llaves del primer registro como columnas
    headers = list(rows[0].keys())

    body = []
    for r in rows:
        row = []
        for h in headers:
            v = r.get(h, "")
            if isinstance(v, (datetime,)):
                row.append(v.strftime("%Y-%m-%d %H:%M:%S"))
            else:
                row.append("" if v is None else str(v))
        body.append(row)
    return headers, body

def _build_table(headers: List[str], data: List[List[str]]) -> Table:
    """
    Crea la tabla ReportLab con estilos básicos.
    """
    # Construir la matriz completa (encabezado + filas)
    full = []
    if headers:
        full.append(headers)
    full.extend(data)

    # Anchos automáticos (deja a ReportLab decidir); puedes afinar si fuese necesario
    table = Table(full, repeatRows=1)

    # Estilo base
    style_cmds = [
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 10),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#333333")),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#FFFFFF"), colors.HexColor("#F7F7F7")]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#BDBDBD")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]

    # Si no hay headers (solo fila "Sin datos"), ajustamos estilo
    if not headers:
        style_cmds = [
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
        ]

    table.setStyle(TableStyle(style_cmds))
    return table

# === API principal ===========================================
def generar_pdf(modulo: str, mes: int, anio: int) -> Path:
    """
    Genera y guarda el PDF para el módulo y período indicados.
    Devuelve la ruta del archivo creado.
    """
    modulo = (modulo or "").strip().lower()
    if modulo not in SP_MAP:
        raise ValueError(f"Módulo desconocido: {modulo}")

    sp_name = SP_MAP[modulo]
    rows = _fetch_data(sp_name, mes, anio)
    headers, body = _rows_to_table_data(rows)

    # Documento
    out_path = _filename(modulo, mes, anio)
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=A4,
        leftMargin=1.2*cm, rightMargin=1.2*cm,
        topMargin=1.2*cm, bottomMargin=1.2*cm,
    )

    styles = getSampleStyleSheet()
    title_style = styles["Heading1"]
    title_style.fontName = "Helvetica-Bold"
    title_style.fontSize = 16
    title_style.leading = 20

    sub_style = styles["Normal"]
    sub_style.fontSize = 10
    sub_style.textColor = colors.HexColor("#333333")

    titulo = Paragraph(_titulo(modulo, mes, anio), title_style)
    subtitulo = Paragraph(
        f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        sub_style
    )

    table = _build_table(headers, body)

    elements = [titulo, Spacer(1, 0.25*cm), subtitulo, Spacer(1, 0.5*cm), table]
    doc.build(elements)

    return out_path
