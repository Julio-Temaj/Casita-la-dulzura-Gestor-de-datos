# ------------------------------------------------------------
#                       pedidos.py (armonizado y ordenado)
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox
from logica.pedidos_logica import PedidosLogica
from config import APP_BG, APP_FONT, COLOR_PRIMARY


# ============================ MÓDULO ============================
class PedidosFrame(tk.Frame):
    def __init__(self, parent, user=None):
        super().__init__(parent, bg=APP_BG)
        self.user = user or {}
        self.logica = PedidosLogica()
        self.content = tk.Frame(self, bg=APP_BG)
        self.content.pack(fill="both", expand=True)
        self._show_lista()

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_lista(self):
        self._clear_content()
        _PedidosLista(
            self.content, self.logica, self.user,
            on_nuevo=lambda: self._show_form("nuevo"),
            on_editar=lambda pid: self._show_form("editar", pedido_id=pid)
        ).pack(fill="both", expand=True)

    def _show_form(self, modo="nuevo", pedido_id=None):
        self._clear_content()
        _PedidoFormFrame(
            self.content, self.logica, self.user,
            modo=modo, pedido_id=pedido_id,
            on_cancel=self._show_lista, on_saved=self._show_lista
        ).pack(fill="both", expand=True)


# ============================ LISTA ============================
class _PedidosLista(tk.Frame):
    def __init__(self, parent, logica, user, on_nuevo, on_editar):
        super().__init__(parent, bg=APP_BG)
        self.logica = logica
        self.user = user
        self.on_nuevo = on_nuevo
        self.on_editar = on_editar

        self.var_buscar = tk.StringVar()
        self.var_abiertos = tk.BooleanVar(value=False)

        self._build_ui()
        self._cargar_datos()

    def _build_ui(self):
        # Encabezado
        h = tk.Frame(self, bg=APP_BG, height=56)
        h.pack(fill="x")
        tk.Label(
            h, text="Pedidos", bg=APP_BG, fg="#222",
            font=(APP_FONT[0], 22, "bold")
        ).pack(side="left", padx=24, pady=8)
        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", pady=(0, 6))

        # Toolbar
        t = tk.Frame(self, bg=APP_BG)
        t.pack(fill="x", padx=24, pady=(6, 12))
        ttk.Entry(t, textvariable=self.var_buscar, width=40).pack(side="left", padx=(0, 6))
        ttk.Button(t, text="Buscar", command=self._cargar_datos).pack(side="left", padx=4)
        ttk.Button(t, text="+ Nuevo", command=self.on_nuevo).pack(side="left", padx=4)
        ttk.Button(t, text="Editar", command=self._editar_sel).pack(side="left", padx=4)
        ttk.Button(t, text="Estado", command=self._toggle_estado).pack(side="left", padx=4)
        ttk.Button(t, text="Cobrar entrega", command=self._cobrar_entrega).pack(side="left", padx=4)
        ttk.Button(t, text="Refrescar", command=self._cargar_datos).pack(side="left", padx=4)
        ttk.Checkbutton(t, text="Solo abiertos", variable=self.var_abiertos,
                        command=self._cargar_datos).pack(side="left", padx=10)

        # Tabla
        cols = ("pedido_id","fecha_pedido","cliente","descripcion",
                "fecha_entrega","total_pedido","anticipo","saldo",
                "estado_pedido","estado_pago")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        headers = {
            "pedido_id":"ID","fecha_pedido":"Fecha","cliente":"Cliente",
            "descripcion":"Descripción","fecha_entrega":"Entrega",
            "total_pedido":"Total","anticipo":"Anticipo","saldo":"Saldo",
            "estado_pedido":"Estado Pedido","estado_pago":"Estado Pago"
        }
        widths = {
            "pedido_id":70, "fecha_pedido":110, "cliente":180, "descripcion":280,
            "fecha_entrega":110, "total_pedido":100, "anticipo":100, "saldo":100,
            "estado_pedido":130, "estado_pago":120
        }
        for c in cols:
            self.grid.heading(c, text=headers[c])
        for c in cols:
            self.grid.column(c, width=widths[c], anchor="center")
        self.grid.column("cliente", anchor="w")
        self.grid.column("descripcion", anchor="w")

        # Scrollbars
        ysb = ttk.Scrollbar(self, orient="vertical", command=self.grid.yview)
        xsb = ttk.Scrollbar(self, orient="horizontal", command=self.grid.xview)
        self.grid.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
        ysb.place(relx=1.0, rely=0.24, relheight=0.70, anchor="ne")
        xsb.pack(fill="x", padx=24, pady=(0, 12))

        self.grid.bind("<Double-1>", self._editar_dblclick)

    def _cargar_datos(self):
        self.grid.delete(*self.grid.get_children())
        rows = self.logica.listar(self.var_buscar.get().strip(), self.var_abiertos.get()) or []
        for r in rows:
            self.grid.insert("", "end", values=(
                r.get("pedido_id"), r.get("fecha_pedido"), r.get("cliente"),
                r.get("descripcion"), r.get("fecha_entrega"),
                r.get("total_pedido"), r.get("anticipo"), r.get("saldo"),
                r.get("estado_pedido"), r.get("estado_pago")
            ))

    def _get_sel_id(self):
        item = self.grid.focus()
        if not item:
            return None
        return int(self.grid.item(item, "values")[0])

    def _editar_sel(self, _evt=None):
        pid = self._get_sel_id()
        if not pid:
            messagebox.showinfo("Pedidos", "Selecciona un pedido para editar.")
            return
        self.on_editar(pid)

    def _editar_dblclick(self, _evt=None):
        self._editar_sel()

    def _toggle_estado(self):
        pid = self._get_sel_id()
        if not pid:
            messagebox.showinfo("Pedidos", "Selecciona un pedido para cambiar su estado.")
            return
        vals = self.grid.item(self.grid.focus(), "values")
        actual = (vals[8] if vals and len(vals) >= 9 else "").upper()  # estado_pedido
        nuevo = "ENTREGADO" if actual == "LISTO" else ("CANCELADO" if actual == "ENTREGADO" else "LISTO")
        try:
            self.logica.cambiar_estado_pedido(int(pid), nuevo)
            self._cargar_datos()
            messagebox.showinfo("Pedidos", f"Estado cambiado a {nuevo}.")
        except Exception as e:
            messagebox.showerror("Pedidos", f"No se pudo cambiar el estado:\n{e}")

    # -------- Cobrar entrega (segundo pago) --------
    def _cobrar_entrega(self):
        pid = self._get_sel_id()
        if not pid:
            messagebox.showinfo("Pedidos", "Selecciona un pedido.")
            return

        item = self.grid.focus()
        vals = self.grid.item(item, "values") if item else None
        try:
            total = float(vals[5]) if vals and vals[5] not in (None, "", "None") else 0.0
            anti  = float(vals[6]) if vals and vals[6] not in (None, "", "None") else 0.0
            saldo = max(total - anti, 0.0)
        except Exception:
            saldo = 0.0

        dlg = tk.Toplevel(self)
        dlg.title("Cobrar entrega")
        dlg.configure(bg=APP_BG)

        tk.Label(dlg, text=f"Saldo a cobrar: Q {saldo:.2f}", bg=APP_BG)\
            .grid(row=0, column=0, columnspan=2, padx=12, pady=(12, 6))
        tk.Label(dlg, text="Monto recibido:", bg=APP_BG)\
            .grid(row=1, column=0, sticky="e", padx=8, pady=6)
        v_monto = tk.StringVar(value=f"{saldo:.2f}")
        ttk.Entry(dlg, textvariable=v_monto, width=14)\
            .grid(row=1, column=1, sticky="w", padx=8, pady=6)

        def confirmar():
            try:
                monto = float(v_monto.get())
                PedidosLogica.registrar_pago_entrega(pid, monto)
                messagebox.showinfo("Pedidos", "Pago registrado.")
                dlg.destroy()
                self._cargar_datos()
            except Exception as e:
                messagebox.showerror("Pedidos", f"No se pudo registrar el pago:\n{e}")

        ttk.Button(dlg, text="Confirmar", command=confirmar).grid(row=2, column=0, padx=8, pady=12)
        ttk.Button(dlg, text="Cancelar", command=dlg.destroy).grid(row=2, column=1, padx=8, pady=12)
        dlg.transient(self)
        dlg.grab_set()
        dlg.wait_window()


# ====================== FORMULARIO SIMPLE ======================
class _PedidoFormFrame(tk.Frame):
    def __init__(self, parent, logica, user, modo="nuevo", pedido_id=None, on_cancel=None, on_saved=None):
        super().__init__(parent, bg=APP_BG)
        self.logica = logica
        self.user = user
        self.modo = modo
        self.pedido_id = pedido_id
        self.on_cancel = on_cancel
        self.on_saved = on_saved

        self.vars = {
            "cliente_id": tk.StringVar(),
            "descripcion": tk.StringVar(),
            "color": tk.StringVar(),
            "leyenda": tk.StringVar(),
            "especificaciones": tk.StringVar(),
            "fecha_entrega": tk.StringVar(),
            "hora_entrega": tk.StringVar(),
            "notas": tk.StringVar(),
            "total_pedido": tk.StringVar(),
            "anticipo": tk.StringVar(value="0"),
        }

        self._build_ui()
        if self.modo == "editar" and self.pedido_id:
            self._cargar_datos()

    # --------- Interfaz simple y ordenada ----------
    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        # Título
        tk.Label(
            wrap, text="Formulario de Pedido",
            bg=COLOR_PRIMARY, fg="#333",
            font=(APP_FONT[0], 11, "bold")
        ).pack(fill="x", pady=(0, 16))

        # Contenedor principal
        form = tk.Frame(wrap, bg=APP_BG)
        form.pack(expand=True)
        form.columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        # Fila 0: Cliente ID + Descripción
        ttk.Label(form, text="Cliente ID*:", background=APP_BG)\
            .grid(row=0, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["cliente_id"], width=16)\
            .grid(row=0, column=1, sticky="w", padx=6, pady=6)
        ttk.Label(form, text="Descripción*:", background=APP_BG)\
            .grid(row=0, column=2, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["descripcion"])\
            .grid(row=0, column=3, columnspan=3, sticky="ew", padx=6, pady=6)

        # Fila 1: Color / Leyenda / Especificaciones
        ttk.Label(form, text="Color:", background=APP_BG)\
            .grid(row=1, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["color"], width=18)\
            .grid(row=1, column=1, sticky="w", padx=6, pady=6)
        ttk.Label(form, text="Leyenda:", background=APP_BG)\
            .grid(row=1, column=2, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["leyenda"])\
            .grid(row=1, column=3, sticky="ew", padx=6, pady=6)
        ttk.Label(form, text="Especificaciones:", background=APP_BG)\
            .grid(row=1, column=4, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["especificaciones"])\
            .grid(row=1, column=5, sticky="ew", padx=6, pady=6)

        # Fila 2: Fecha y hora
        ttk.Label(form, text="Fecha entrega (YYYY-MM-DD):", background=APP_BG)\
            .grid(row=2, column=0, columnspan=2, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["fecha_entrega"], width=18)\
            .grid(row=2, column=2, sticky="w", padx=6, pady=6)
        ttk.Label(form, text="Hora entrega:", background=APP_BG)\
            .grid(row=2, column=3, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["hora_entrega"], width=14)\
            .grid(row=2, column=4, sticky="w", padx=6, pady=6)

        # Fila 3: Total y anticipo
        ttk.Label(form, text="Total Q*:", background=APP_BG)\
            .grid(row=3, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["total_pedido"], width=16)\
            .grid(row=3, column=1, sticky="w", padx=6, pady=6)
        ttk.Label(form, text="Anticipo Q:", background=APP_BG)\
            .grid(row=3, column=2, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["anticipo"], width=16)\
            .grid(row=3, column=3, sticky="w", padx=6, pady=6)

        # Fila 4: Notas
        ttk.Label(form, text="Notas:", background=APP_BG)\
            .grid(row=4, column=0, sticky="e", padx=6, pady=6)
        ttk.Entry(form, textvariable=self.vars["notas"])\
            .grid(row=4, column=1, columnspan=5, sticky="ew", padx=6, pady=6)

        # Botones
        btns = tk.Frame(wrap, bg=APP_BG)
        btns.pack(pady=10)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self._cancelar).pack(side="left", padx=10)

    # --------- Lógica ---------
    def _cargar_datos(self):
        data = self.logica.obtener(int(self.pedido_id))
        if not data:
            messagebox.showerror("Pedidos", "No se encontró el pedido.")
            if self.on_cancel:
                self.on_cancel()
            return
        for key in self.vars:
            val = data.get(key)
            self.vars[key].set("" if val is None else str(val))

    def _guardar(self):
        try:
            if not self.vars["cliente_id"].get().strip():
                raise ValueError("Cliente ID es obligatorio.")
            if not self.vars["descripcion"].get().strip():
                raise ValueError("La descripción es obligatoria.")

            data = {k: v.get().strip() for k, v in self.vars.items()}
            data["cliente_id"] = int(data["cliente_id"])
            data["total_pedido"] = float(data["total_pedido"]) if data["total_pedido"] else None
            data["anticipo"] = float(data["anticipo"] or 0)
            for f in ("color","leyenda","especificaciones","fecha_entrega","hora_entrega","notas"):
                if data[f] == "": data[f] = None

            if self.modo == "nuevo":
                self.logica.crear(data, recibido_por=int(self.user.get("usuario_id") or 0))
                messagebox.showinfo("Pedidos", "Pedido creado.")
            else:
                self.logica.actualizar(int(self.pedido_id), data)
                messagebox.showinfo("Pedidos", "Pedido actualizado.")

            if self.on_saved:
                self.on_saved()
        except Exception as e:
            messagebox.showerror("Pedidos", f"Error al guardar: {e}")

    def _cancelar(self):
        if self.on_cancel:
            self.on_cancel()
