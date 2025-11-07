# ------------------------------------------------------------
#                        recibos.py
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from config import (APP_TITLE, APP_BG, COLOR_PRIMARY, APP_FONT, center_window)
from logica.recibos_ventas_logica import RecibosVentasLogica
from logica.recibos_pedidos_logica import RecibosPedidosLogica

# ---- estilos auxiliares ------------------------------------
def _apply_treeview_white():
    style = ttk.Style()
    style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff")
    try:
        style.configure(".", font=APP_FONT)
    except Exception:
        pass

# ---------------- Utilidad de ticket (actualizada) ----------
def _build_ticket_txt(
    tipo: str,
    id_recibo: int,
    doc_id: int,
    fecha: str,
    monto: float,
    total: float | None = None,
    anticipo: float | None = None,
    pago_final: float | None = None,
    saldo: float | None = None,
    etiqueta: str | None = None,   # 'ANTICIPO' | 'ENTREGA' para PEDIDO
) -> str:
    line = "-" * 38
    titulo = "VENTA" if tipo.upper() == "VENTA" else f"PEDIDO ({etiqueta or ''})".strip()

    contenido = [
        "PASTELERÍA LA DULSURA",
        f"Recibo de {titulo}",
        line,
        f"N° Recibo: {id_recibo}",
        f"{'Venta' if tipo.upper()=='VENTA' else 'Pedido'} ID: {doc_id}",
        f"Fecha pago: {fecha}",
    ]

    if tipo.upper() == "VENTA":
        contenido.append(f"Monto: Q{monto:,.2f}")
    else:
        # PEDIDO (dos casos)
        if total is not None:
            contenido.append(f"Total:    Q{total:,.2f}")

        if etiqueta == "ANTICIPO":
            contenido.append(f"Anticipo: Q{monto:,.2f}")
            if saldo is not None:
                contenido.append(f"Saldo:    Q{saldo:,.2f}")
        else:  # ENTREGA
            if anticipo is not None:
                contenido.append(f"Anticipo: Q{anticipo:,.2f}")
            if pago_final is not None:
                contenido.append(f"Pago final: Q{pago_final:,.2f}")
            contenido.append("Saldo:    Q0.00")

    contenido.extend([line, "¡Gracias por su compra!"])
    return "\n".join(contenido)

# ========================================================================
# Marco principal del módulo (contiene 4 subframes)
# ========================================================================
class RecibosFrame(tk.Frame):
    """
    Contenedor del módulo:
      - Lista Ventas (default) + Form Nuevo Recibo Venta
      - Lista Pedidos       + Form Nuevo Recibo Pedido
    Barra inferior con: [Ventas] [Pedidos] [Imprimir]
    """
    def __init__(self, parent, current_user_id: int = 1):
        super().__init__(parent, bg=APP_BG)
        _apply_treeview_white()
        self.current_user_id = current_user_id

        self.content = tk.Frame(self, bg=APP_BG)
        self.content.pack(fill="both", expand=True)

        # Comienza en LISTA de Ventas
        self._show_lista_ventas()

    # ----- navegación interna -----
    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_lista_ventas(self):
        self._clear_content()
        vista = _RecibosVentasLista(
            self.content,
            on_nuevo=lambda: self._show_form_venta(),
            on_pedidos=lambda: self._show_lista_pedidos(),
            on_imprimir=self._imprimir_desde_lista
        )
        vista.pack(fill="both", expand=True)

    def _show_form_venta(self):
        self._clear_content()
        form = _ReciboVentaForm(
            self.content,
            on_cancel=self._show_lista_ventas,
            on_saved=self._show_lista_ventas
        )
        form.pack(fill="both", expand=True)

    def _show_lista_pedidos(self):
        self._clear_content()
        vista = _RecibosPedidosLista(
            self.content,
            on_nuevo=lambda: self._show_form_pedido(),
            on_ventas=lambda: self._show_lista_ventas(),
            on_imprimir=self._imprimir_desde_lista
        )
        vista.pack(fill="both", expand=True)

    def _show_form_pedido(self):
        self._clear_content()
        form = _ReciboPedidoForm(
            self.content,
            current_user_id=self.current_user_id,
            on_cancel=self._show_lista_pedidos,
            on_saved=self._show_lista_pedidos
        )
        form.pack(fill="both", expand=True)

    # ----- imprimir (utilizado por ambas listas) -----
    def _imprimir_desde_lista(self, tipo: str, selected_row: dict):
        """
        tipo: 'venta' o 'pedido'
        selected_row es el dict de la fila seleccionada en la lista.
        """
        if not selected_row:
            messagebox.showinfo("Recibos", "Selecciona un recibo para imprimir.")
            return

        if tipo == "venta":
            rid = int(selected_row["recibo_venta_id"])
            r = RecibosVentasLogica.obtener_por_id(rid)
            if not r:
                messagebox.showerror("Recibos", "No se encontró el recibo de venta.")
                return
            contenido = _build_ticket_txt(
                tipo="VENTA",
                id_recibo=rid,
                doc_id=r["venta_id"],
                fecha=str(r["fecha_pago"]),
                monto=float(r["monto"])
            )
        else:
            rid = int(selected_row["recibo_id"])
            r = RecibosPedidosLogica.obtener_por_id(rid)
            if not r:
                messagebox.showerror("Recibos", "No se encontró el recibo de pedido.")
                return

            etiqueta = RecibosPedidosLogica.tipo_recibo(rid)  # 'ANTICIPO' | 'ENTREGA'
            t = RecibosPedidosLogica.totales_pedido(int(r["pedido_id"]))
            if etiqueta == "ANTICIPO":
                anticipo = float(r["monto"])
                saldo = max(t["total"] - anticipo, 0.0)
                contenido = _build_ticket_txt(
                    tipo="PEDIDO",
                    id_recibo=rid,
                    doc_id=r["pedido_id"],
                    fecha=str(r["fecha_pago"]),
                    monto=anticipo,
                    total=t["total"],
                    saldo=saldo,
                    etiqueta="ANTICIPO"
                )
            else:
                pago_final = float(r["monto"])
                # Anticipo registrado (de recibo(s) de anticipo)
                anti_reg = RecibosPedidosLogica.monto_anticipo_registrado(int(r["pedido_id"]))
                contenido = _build_ticket_txt(
                    tipo="PEDIDO",
                    id_recibo=rid,
                    doc_id=r["pedido_id"],
                    fecha=str(r["fecha_pago"]),
                    monto=pago_final,
                    total=t["total"],
                    anticipo=anti_reg,
                    pago_final=pago_final,
                    etiqueta="ENTREGA"
                )

        # Guardar como TXT
        fname = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt")],
            initialfile=f"recibo_{tipo}_{rid}.txt",
            title="Guardar recibo como TXT"
        )
        if not fname:
            return

        try:
            with open(fname, "w", encoding="utf-8") as f:
                f.write(contenido)
            messagebox.showinfo("Recibos", f"Recibo guardado en:\n{fname}")
        except Exception as e:
            messagebox.showerror("Recibos", f"No se pudo guardar el archivo: {e}")

# ========================================================================
# Lista RECIBOS VENTAS
# ========================================================================
class _RecibosVentasLista(tk.Frame):
    def __init__(self, parent, on_nuevo, on_pedidos, on_imprimir):
        super().__init__(parent, bg=APP_BG)
        self.on_nuevo = on_nuevo
        self.on_pedidos = on_pedidos
        self.on_imprimir = on_imprimir

        self.var_desde = tk.StringVar()
        self.var_hasta = tk.StringVar()
        self._build_ui()
        self._cargar()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=APP_BG, height=56)
        header.pack(fill="x")
        tk.Label(header, text="Recibos de Ventas", bg=APP_BG, fg="#222",
                 font=(APP_FONT[0], 22, "bold")).pack(side="left", padx=24, pady=8)
        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", pady=(0, 6))

        # Filtros
        bar = tk.Frame(self, bg=APP_BG)
        bar.pack(fill="x", padx=24, pady=(6, 12))
        ttk.Label(bar, text="Desde (AAAA-MM-DD):", background=APP_BG).pack(side="left")
        ttk.Entry(bar, textvariable=self.var_desde, width=14).pack(side="left", padx=6)
        ttk.Label(bar, text="Hasta:", background=APP_BG).pack(side="left")
        ttk.Entry(bar, textvariable=self.var_hasta, width=14).pack(side="left", padx=6)
        ttk.Button(bar, text="Buscar", command=self._cargar).pack(side="left", padx=8)
        ttk.Button(bar, text="+ Nuevo", command=self.on_nuevo).pack(side="left", padx=8)

        # Tabla
        cols = ("recibo_venta_id", "venta_id", "fecha_pago", "monto", "created_at")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 8))

        headers = {
            "recibo_venta_id": "ID",
            "venta_id": "Venta",
            "fecha_pago": "Fecha Pago",
            "monto": "Monto",
            "created_at": "Creado",
        }
        widths = {"recibo_venta_id": 90, "venta_id": 90, "fecha_pago": 160, "monto": 120, "created_at": 160}
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=widths.get(c, 120), anchor="center" if c in ("recibo_venta_id","venta_id") else "w")
        self.grid.column("monto", anchor="e")

        # Barra inferior
        bottom = tk.Frame(self, bg=APP_BG)
        bottom.pack(fill="x", padx=24, pady=12)
        ttk.Button(bottom, text="Ventas", command=lambda: None).pack(side="left", padx=4)
        ttk.Button(bottom, text="Pedidos", command=self.on_pedidos).pack(side="left", padx=4)
        ttk.Button(bottom, text="Imprimir", command=self._imprimir_sel).pack(side="left", padx=4)

    def _cargar(self):
        self.grid.delete(*self.grid.get_children())
        try:
            rows = RecibosVentasLogica.listar(
                fecha_desde=self.var_desde.get().strip() or None,
                fecha_hasta=self.var_hasta.get().strip() or None,
                limit=1000
            ) or []
        except Exception as e:
            messagebox.showerror("Recibos", f"Error al cargar datos: {e}")
            rows = []

        for r in rows:
            self.grid.insert("", "end", values=(
                r["recibo_venta_id"], r["venta_id"], str(r["fecha_pago"]),
                f"{float(r['monto']):,.2f}", str(r["created_at"])
            ))

    def _get_selected_row(self) -> dict:
        item = self.grid.focus()
        if not item:
            return {}
        vals = self.grid.item(item, "values")
        if not vals:
            return {}
        return {
            "recibo_venta_id": vals[0],
            "venta_id": vals[1],
            "fecha_pago": vals[2],
            "monto": vals[3],
            "created_at": vals[4],
        }

    def _imprimir_sel(self):
        self.on_imprimir("venta", self._get_selected_row())

# ========================================================================
# Formulario NUEVO RECIBO VENTA (monto bloqueado = total)
# ========================================================================
class _ReciboVentaForm(tk.Frame):
    def __init__(self, parent, on_cancel, on_saved):
        super().__init__(parent, bg=APP_BG)
        self.on_cancel = on_cancel
        self.on_saved = on_saved

        self.var_venta_id = tk.StringVar()
        self.var_total = tk.StringVar(value="0.00")
        self.var_estado = tk.StringVar(value="")

        self._build_ui()

    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        tk.Label(wrap, text="Nuevo Recibo de Venta",
                 bg=COLOR_PRIMARY, fg="#333",
                 font=(APP_FONT[0], 11, "bold")).pack(fill="x", pady=(0, 20))

        form = tk.Frame(wrap, bg=APP_BG)
        form.pack()
        form.columnconfigure((0,1,2,3), weight=1)

        ttk.Label(form, text="Venta ID:", background=APP_BG).grid(row=0, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_venta_id, width=14).grid(row=0, column=1, padx=5, pady=6)
        ttk.Button(form, text="Cargar", command=self._cargar_venta).grid(row=0, column=2, padx=5, pady=6)

        ttk.Label(form, text="Total:", background=APP_BG).grid(row=1, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_total, width=18, state="readonly").grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(form, text="", background=APP_BG, foreground="#666", textvariable=self.var_estado)\
            .grid(row=2, column=0, columnspan=3, sticky="w", padx=5, pady=(6,0))

        btns = tk.Frame(wrap, bg=APP_BG); btns.pack(pady=20)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self.on_cancel).pack(side="left", padx=10)

    def _cargar_venta(self):
        try:
            vid = int(self.var_venta_id.get())
            info = RecibosVentasLogica.info_venta_para_form(vid)
            self.var_total.set(f"{float(info['total']):,.2f}")
            self.var_estado.set("Ya tiene recibo." if info["tiene_recibo"] else "Listo para generar recibo.")
        except Exception as e:
            messagebox.showerror("Recibos", f"No se pudo cargar la venta: {e}")

    def _guardar(self):
        try:
            vid = int(self.var_venta_id.get())
            new_id = RecibosVentasLogica.insertar_para_venta(vid)
            messagebox.showinfo("Recibos", f"Recibo de venta creado (ID {new_id}).")
            if self.on_saved: self.on_saved()
        except Exception as e:
            messagebox.showerror("Recibos", f"No se pudo crear el recibo: {e}")

# ========================================================================
# Lista RECIBOS PEDIDOS
# ========================================================================
class _RecibosPedidosLista(tk.Frame):
    def __init__(self, parent, on_nuevo, on_ventas, on_imprimir):
        super().__init__(parent, bg=APP_BG)
        self.on_nuevo = on_nuevo
        self.on_ventas = on_ventas
        self.on_imprimir = on_imprimir

        self.var_desde = tk.StringVar()
        self.var_hasta = tk.StringVar()
        self._build_ui()
        self._cargar()

    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=APP_BG, height=56)
        header.pack(fill="x")
        tk.Label(header, text="Recibos de Pedidos", bg=APP_BG, fg="#222",
                 font=(APP_FONT[0], 22, "bold")).pack(side="left", padx=24, pady=8)
        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", pady=(0, 6))

        # Filtros
        bar = tk.Frame(self, bg=APP_BG)
        bar.pack(fill="x", padx=24, pady=(6, 12))
        ttk.Label(bar, text="Desde (AAAA-MM-DD):", background=APP_BG).pack(side="left")
        ttk.Entry(bar, textvariable=self.var_desde, width=14).pack(side="left", padx=6)
        ttk.Label(bar, text="Hasta:", background=APP_BG).pack(side="left")
        ttk.Entry(bar, textvariable=self.var_hasta, width=14).pack(side="left", padx=6)
        ttk.Button(bar, text="Buscar", command=self._cargar).pack(side="left", padx=8)
        ttk.Button(bar, text="+ Nuevo", command=self.on_nuevo).pack(side="left", padx=8)

        # Tabla
        cols = ("recibo_id", "pedido_id", "usuario_id", "fecha_pago", "monto", "referencia", "created_at")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 8))

        headers = {
            "recibo_id": "ID",
            "pedido_id": "Pedido",
            "usuario_id": "Usuario",
            "fecha_pago": "Fecha Pago",
            "monto": "Monto",
            "referencia": "Tipo",
            "created_at": "Creado",
        }
        widths = {
            "recibo_id": 90, "pedido_id": 90, "usuario_id": 90,
            "fecha_pago": 160, "monto": 120, "referencia": 100, "created_at": 160
        }
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=widths.get(c, 120),
                             anchor="center" if c in ("recibo_id","pedido_id","usuario_id","referencia") else "w")
        self.grid.column("monto", anchor="e")

        # Barra inferior
        bottom = tk.Frame(self, bg=APP_BG)
        bottom.pack(fill="x", padx=24, pady=12)
        ttk.Button(bottom, text="Ventas", command=self.on_ventas).pack(side="left", padx=4)
        ttk.Button(bottom, text="Pedidos", command=lambda: None).pack(side="left", padx=4)
        ttk.Button(bottom, text="Imprimir", command=self._imprimir_sel).pack(side="left", padx=4)

    def _cargar(self):
        self.grid.delete(*self.grid.get_children())
        try:
            rows = RecibosPedidosLogica.listar(
                fecha_desde=self.var_desde.get().strip() or None,
                fecha_hasta=self.var_hasta.get().strip() or None,
                limit=1000
            ) or []
        except Exception as e:
            messagebox.showerror("Recibos", f"Error al cargar datos: {e}")
            rows = []

        for r in rows:
            self.grid.insert("", "end", values=(
                r["recibo_id"], r["pedido_id"], r["usuario_id"], str(r["fecha_pago"]),
                f"{float(r['monto']):,.2f}", (r.get("referencia") or "").upper(), str(r["created_at"])
            ))

    def _get_selected_row(self) -> dict:
        item = self.grid.focus()
        if not item:
            return {}
        vals = self.grid.item(item, "values")
        if not vals:
            return {}
        return {
            "recibo_id": vals[0],
            "pedido_id": vals[1],
            "usuario_id": vals[2],
            "fecha_pago": vals[3],
            "monto": vals[4],
            "referencia": vals[5],
            "created_at": vals[6],
        }

    def _imprimir_sel(self):
        self.on_imprimir("pedido", self._get_selected_row())

# ========================================================================
# Formulario NUEVO RECIBO PEDIDO (monto auto y bloqueado; ANTICIPO/ENTREGA)
# ========================================================================
class _ReciboPedidoForm(tk.Frame):
    def __init__(self, parent, current_user_id: int, on_cancel, on_saved):
        super().__init__(parent, bg=APP_BG)
        self.on_cancel = on_cancel
        self.on_saved = on_saved
        self.current_user_id = int(current_user_id)

        self.var_pedido_id = tk.StringVar()
        self.var_total = tk.StringVar(value="0.00")
        self.var_anticipo = tk.StringVar(value="0.00")
        self.var_saldo = tk.StringVar(value="0.00")
        self.var_monto = tk.StringVar(value="0.00")
        self.var_etiqueta = tk.StringVar(value="")  # ANTICIPO | ENTREGA

        self._build_ui()

    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        tk.Label(wrap, text="Nuevo Recibo de Pedido",
                 bg=COLOR_PRIMARY, fg="#333",
                 font=(APP_FONT[0], 11, "bold")).pack(fill="x", pady=(0, 20))

        form = tk.Frame(wrap, bg=APP_BG); form.pack()
        form.columnconfigure((0,1,2,3), weight=1)

        ttk.Label(form, text="Pedido ID:", background=APP_BG).grid(row=0, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_pedido_id, width=14).grid(row=0, column=1, padx=5, pady=6)
        ttk.Button(form, text="Cargar", command=self._cargar_pedido).grid(row=0, column=2, padx=5, pady=6)

        ttk.Label(form, text="Total:", background=APP_BG).grid(row=1, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_total, width=16, state="readonly").grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(form, text="Anticipo:", background=APP_BG).grid(row=1, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_anticipo, width=16, state="readonly").grid(row=1, column=3, padx=5, pady=6)

        ttk.Label(form, text="Saldo:", background=APP_BG).grid(row=2, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_saldo, width=16, state="readonly").grid(row=2, column=1, padx=5, pady=6)

        ttk.Label(form, text="Monto (auto):", background=APP_BG).grid(row=2, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.var_monto, width=16, state="readonly").grid(row=2, column=3, padx=5, pady=6)

        ttk.Label(form, textvariable=self.var_etiqueta, background=APP_BG, foreground="#666")\
            .grid(row=3, column=0, columnspan=4, sticky="w", padx=5, pady=(6,0))

        btns = tk.Frame(wrap, bg=APP_BG); btns.pack(pady=20)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self.on_cancel).pack(side="left", padx=10)

    def _cargar_pedido(self):
        try:
            pid = int(self.var_pedido_id.get())
            # Lee totales actuales del pedido
            t = RecibosPedidosLogica.totales_pedido(pid)
            self.var_total.set(f"{t['total']:,.2f}")
            self.var_anticipo.set(f"{t['anticipo']:,.2f}")
            self.var_saldo.set(f"{t['saldo']:,.2f}")

            # Calcula el próximo recibo (tipo y monto)
            info = RecibosPedidosLogica.proximo_tipo_y_monto(pid)
            self.var_monto.set(f"{float(info['monto']):,.2f}")
            self.var_etiqueta.set(f"Este recibo será: {info['tipo']}")
        except Exception as e:
            messagebox.showerror("Recibos", f"No se pudo cargar el pedido: {e}")

    def _guardar(self):
        try:
            pid = int(self.var_pedido_id.get())
            resultado = RecibosPedidosLogica.insertar_para_pedido(
                pedido_id=pid,
                usuario_id=self.current_user_id
            )
            messagebox.showinfo("Recibos", f"Recibo de pedido creado (ID {resultado['recibo_id']}).")
            if self.on_saved: self.on_saved()
        except Exception as e:
            messagebox.showerror("Recibos", f"No se pudo crear el recibo: {e}")

# -------------------- Ejecutar aislado --------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.title(f"{APP_TITLE} - Recibos")
    root.configure(bg=APP_BG)
    center_window(root, width=980, height=600)

    # Simular usuario actual = 1 para pedidos
    app = RecibosFrame(root, current_user_id=1)
    app.pack(fill="both", expand=True)
    root.mainloop()
