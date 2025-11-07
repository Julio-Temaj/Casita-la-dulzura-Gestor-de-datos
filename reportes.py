# ------------------------------------------------------------
#                         reportes.py
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from config import APP_BG, COLOR_PRIMARY, APP_FONT
from reportes_logica import generar_pdf, MESES_ES


# === Rango de años sugerido (ajústalo si deseas) ===
_ANIO_MIN = 2020
_ANIO_MAX = datetime.now().year

class ReportesFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=APP_BG)
        self._build_ui()
        self._set_default_periodo()

    # ---------------- UI ----------------
    def _build_ui(self):
        # Encabezado / Título
        header = tk.Frame(self, bg=APP_BG)
        header.pack(fill="x", padx=16, pady=(12, 6))

        tk.Label(
            header, text="Módulo de Reportes",
            bg=APP_BG, fg="#222",
            font=(APP_FONT[0], 20, "bold")
        ).pack(side="left", padx=(8, 12))

        # Línea divisoria
        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", padx=8, pady=(4, 10))

        # Barra de filtros (Mes/Año)
        filtro = tk.Frame(self, bg=APP_BG)
        filtro.pack(fill="x", padx=16, pady=(8, 14))

        # Mes
        tk.Label(filtro, text="Mes:", background=APP_BG).pack(side="left", padx=(0, 6))
        self.var_mes = tk.StringVar()
        self.cbo_mes = ttk.Combobox(
            filtro, textvariable=self.var_mes,
            values=[f"{i:02d} - {MESES_ES[i]}" for i in range(1, 12+1)],
            state="readonly", width=18
        )
        self.cbo_mes.pack(side="left", padx=(0, 16))

        # Año
        tk.Label(filtro, text="Año:", background=APP_BG).pack(side="left", padx=(0, 6))
        self.var_anio = tk.StringVar()
        self.cbo_anio = ttk.Combobox(
            filtro, textvariable=self.var_anio,
            values=[str(a) for a in range(_ANIO_MIN, _ANIO_MAX + 1)],
            state="readonly", width=10
        )
        self.cbo_anio.pack(side="left", padx=(0, 16))

        # Nota de ayuda
        nota = tk.Label(
            filtro,
            text="Selecciona Mes/Año y luego presiona un botón para generar el PDF.",
            background=APP_BG, fg="#444"
        )
        nota.pack(side="left", padx=(8, 0))

        # Contenedor de botones
        cont = tk.Frame(self, bg=APP_BG)
        cont.pack(fill="x", padx=16, pady=(4, 24))

        # Dos filas de 3 botones (orden sugerido)
        fila1 = tk.Frame(cont, bg=APP_BG)
        fila1.pack(fill="x", pady=6)
        fila2 = tk.Frame(cont, bg=APP_BG)
        fila2.pack(fill="x", pady=6)

        self._btn(fila1, "Clientes",         lambda: self._gen("clientes")).pack(side="left", padx=6)
        self._btn(fila1, "Productos",        lambda: self._gen("productos")).pack(side="left", padx=6)
        self._btn(fila1, "Pedidos",          lambda: self._gen("pedidos")).pack(side="left", padx=6)

        self._btn(fila2, "Ventas",           lambda: self._gen("ventas")).pack(side="left", padx=6)
        self._btn(fila2, "Recibos Ventas",   lambda: self._gen("recibos_venta")).pack(side="left", padx=6)
        self._btn(fila2, "Recibos Pedidos",  lambda: self._gen("recibos_pedidos")).pack(side="left", padx=6)

    def _btn(self, parent, text, cmd):
        b = ttk.Button(parent, text=text, command=cmd)
        return b

    def _set_default_periodo(self):
        hoy = datetime.now()
        self.var_mes.set(f"{hoy.month:02d} - {MESES_ES[hoy.month]}")
        self.var_anio.set(str(hoy.year))

    # ---------------- Lógica de generar ----------------
    def _leer_periodo(self) -> tuple[int, int]:
        try:
            mes_str = self.var_mes.get().split(" - ")[0]  # "MM - Nombre"
            anio_str = self.var_anio.get()
            mes = int(mes_str)
            anio = int(anio_str)
            if not (1 <= mes <= 12):
                raise ValueError("Mes inválido.")
            if not (_ANIO_MIN <= anio <= _ANIO_MAX):
                raise ValueError("Año inválido.")
            return mes, anio
        except Exception:
            raise ValueError("Selecciona un mes y año válidos.")

    def _gen(self, modulo: str):
        try:
            mes, anio = self._leer_periodo()
            out_path = generar_pdf(modulo, mes, anio)
            messagebox.showinfo(
                "Reporte generado",
                f"Se generó el PDF correctamente:\n\n{out_path}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el reporte:\n{e}")
