# ------------------------------------------------------------
#                       productos.py
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox

from logica.productos_logica import ProductosLogica
from config import (
    APP_TITLE, APP_WIDTH, APP_HEIGHT,
    COLOR_PRIMARY, APP_BG, APP_FONT, center_window,
)

# ---- estilos auxiliares -------------------------------------------------
def _apply_treeview_white():
    """Fuerza fondo blanco para la grilla, consistente con el resto de módulos."""
    style = ttk.Style()
    style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff")
    try:
        style.configure(".", font=APP_FONT)
    except Exception:
        pass


class ProductosFrame(tk.Frame):
    """
    Módulo Productos embebido (igual que Clientes/Pedidos).
    Vista de lista + formulario embebido. Usa APP_BG y APP_FONT.
    """
    def __init__(self, parent, user=None):
        super().__init__(parent, bg=APP_BG)
        self.user = user
        self.logica = ProductosLogica()

        _apply_treeview_white()

        # contenedor principal del módulo
        self.content = tk.Frame(self, bg=APP_BG)
        self.content.pack(fill="both", expand=True)

        self._show_lista()

    # ----- navegación interna -----
    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_lista(self):
        self._clear_content()
        vista = _ProductosLista(
            self.content, self.logica,
            on_nuevo=lambda: self._show_form(modo="nuevo"),
            on_editar=lambda pid: self._show_form(modo="editar", producto_id=pid),
        )
        vista.pack(fill="both", expand=True)

    def _show_form(self, modo="nuevo", producto_id=None):
        self._clear_content()
        form = _ProductoFormFrame(
            self.content, self.logica,
            modo=modo, producto_id=producto_id,
            on_cancel=self._show_lista, on_saved=self._show_lista,
        )
        form.pack(fill="both", expand=True)


# ===================================================================
# Vista LISTA
# ===================================================================
class _ProductosLista(tk.Frame):
    def __init__(self, parent, logica: ProductosLogica, on_nuevo, on_editar):
        super().__init__(parent, bg=APP_BG)
        self.logica = logica
        self.on_nuevo = on_nuevo
        self.on_editar = on_editar

        self._build_ui()
        self._cargar_datos_seguro()

    def _build_ui(self):
        # Encabezado: fondo APP_BG y texto negro para mejor contraste
        header = tk.Frame(self, bg=APP_BG, height=56)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Productos",
            bg=APP_BG,
            fg="#222",
            font=(APP_FONT[0], 22, "bold")
        ).pack(side="left", padx=24, pady=8)

        # Línea divisoria tenue (opcional)
        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", padx=0, pady=(0, 6))

        # Toolbar sobre fondo APP_BG (sin etiqueta "Buscar:")
        toolbar = tk.Frame(self, bg=APP_BG)
        toolbar.pack(fill="x", padx=24, pady=(6, 12))

        self.var_buscar = tk.StringVar()
        self.var_solo_activos = tk.BooleanVar(value=True)

        ttk.Entry(toolbar, textvariable=self.var_buscar, width=40)\
            .pack(side="left", padx=(0, 6))
        ttk.Button(toolbar, text="Buscar", command=self._buscar)\
            .pack(side="left", padx=4)
        ttk.Button(toolbar, text="+ Nuevo", command=self.on_nuevo)\
            .pack(side="left", padx=4)
        ttk.Button(toolbar, text="Editar", command=self._editar_sel)\
            .pack(side="left", padx=4)
        ttk.Button(toolbar, text="Estado", command=self._toggle_sel)\
            .pack(side="left", padx=4)
        ttk.Button(toolbar, text="Refrescar", command=self._cargar_datos)\
            .pack(side="left", padx=4)
        ttk.Checkbutton(toolbar, text="Solo activos",
                        variable=self.var_solo_activos,
                        command=self._cargar_datos)\
            .pack(side="left", padx=10)

        # Tabla (fondo blanco, columnas estándar)
        cols = ("producto_id", "nombre", "sabor", "precio", "stock", "estado")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        headers = {
            "producto_id": "ID", "nombre": "Nombre", "sabor": "Sabor",
            "precio": "Precio (Q)", "stock": "Stock", "estado": "Estado"
        }
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=120 if c != "nombre" else 220, anchor="center")
        self.grid.column("nombre", anchor="w")

        self.grid.bind("<Double-1>", self._editar_dblclick)

    # ---------- helpers ----------
    def _cargar_datos_seguro(self):
        try:
            self._cargar_datos()
        except Exception as e:
            import traceback; traceback.print_exc()
            messagebox.showerror("Productos", f"Error al cargar datos: {e}")

    def _cargar_datos(self):
        self.grid.delete(*self.grid.get_children())
        datos = self.logica.listar(
            busqueda=self.var_buscar.get(),
            solo_activos=self.var_solo_activos.get()
        ) or []
        for p in datos:
            estado = "ACTIVO" if p.get("estado", 0) == 1 else "INACTIVO"
            try:
                precio = f"{float(p.get('precio')):.2f}"
            except Exception:
                precio = p.get("precio")
            self.grid.insert(
                "", "end",
                values=(p.get("producto_id"), p.get("nombre"), p.get("sabor"),
                        precio, p.get("stock"), estado)
            )

    def _buscar(self):
        self._cargar_datos_seguro()

    def _get_sel_id(self):
        item = self.grid.focus()
        if not item:
            return None
        return self.grid.item(item, "values")[0]

    def _editar_sel(self):
        pid = self._get_sel_id()
        if not pid:
            messagebox.showinfo("Productos", "Selecciona un producto para editar.")
            return
        self.on_editar(pid)

    def _editar_dblclick(self, _evt=None):
        self._editar_sel()

    def _toggle_sel(self):
        pid = self._get_sel_id()
        if not pid:
            messagebox.showinfo("Productos", "Selecciona un producto para cambiar su estado.")
            return
        vals = self.grid.item(self.grid.focus(), "values")
        actual_activo = 1 if (vals and vals[-1] == "ACTIVO") else 0
        try:
            self.logica.cambiar_estado(int(pid), not bool(actual_activo))
            self._cargar_datos()
            messagebox.showinfo("Productos", "Estado actualizado.")
        except Exception as e:
            messagebox.showerror("Productos", f"No se pudo cambiar el estado: {e}")


# ===================================================================
# Vista FORMULARIO (embebido)
# ===================================================================
class _ProductoFormFrame(tk.Frame):
    def __init__(self, parent, logica: ProductosLogica, modo="nuevo", producto_id=None,
                 on_cancel=None, on_saved=None):
        super().__init__(parent, bg=APP_BG)
        self.logica = logica
        self.modo = modo
        self.producto_id = producto_id
        self.on_cancel = on_cancel
        self.on_saved = on_saved

        self.vars = {
            "nombre": tk.StringVar(),
            "sabor": tk.StringVar(),
            "precio": tk.StringVar(),
            "stock": tk.StringVar(),
            "peso": tk.StringVar(),
            "lote": tk.StringVar(),
            "fecha_produccion": tk.StringVar(),
            "fecha_caducidad": tk.StringVar(),
        }

        self._build_ui()
        if self.modo == "editar" and self.producto_id:
            self._cargar_datos()

    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        # Banda de título (paleta del sistema)
        title = tk.Label(
            wrap, text="Formulario de Producto",
            bg=COLOR_PRIMARY, fg="#333", font=(APP_FONT[0], 11, "bold")
        )
        title.pack(fill="x", pady=(0, 20))

        # ---- FORM CENTRADO EN 3 FILAS ----
        form = tk.Frame(wrap, bg=APP_BG)
        form.pack(expand=True)  # centra vertical y horizontal
        form.columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        # ===== Fila 1: Nombre | Sabor | Precio =====
        ttk.Label(form, text="Nombre*:", background=APP_BG).grid(row=0, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["nombre"], width=22).grid(row=0, column=1, padx=5, pady=6)

        ttk.Label(form, text="Sabor:", background=APP_BG).grid(row=0, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["sabor"], width=22).grid(row=0, column=3, padx=5, pady=6)

        ttk.Label(form, text="Precio Q*:", background=APP_BG).grid(row=0, column=4, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["precio"], width=18).grid(row=0, column=5, padx=5, pady=6)

        # ===== Fila 2: Stock | Peso | Lote =====
        ttk.Label(form, text="Stock*:", background=APP_BG).grid(row=1, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["stock"], width=18).grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(form, text="Peso:", background=APP_BG).grid(row=1, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["peso"], width=18).grid(row=1, column=3, padx=5, pady=6)

        ttk.Label(form, text="Lote:", background=APP_BG).grid(row=1, column=4, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["lote"], width=18).grid(row=1, column=5, padx=5, pady=6)

        # ===== Fila 3: Fechas =====
        ttk.Label(form, text="Fecha Producción (YYYY-MM-DD):", background=APP_BG)\
            .grid(row=2, column=0, columnspan=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["fecha_produccion"], width=22)\
            .grid(row=2, column=2, padx=5, pady=6)

        ttk.Label(form, text="Fecha Caducidad (YYYY-MM-DD):", background=APP_BG)\
            .grid(row=2, column=3, columnspan=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["fecha_caducidad"], width=22)\
            .grid(row=2, column=5, padx=5, pady=6)

        # Botones centrados
        btns = tk.Frame(wrap, bg=APP_BG)
        btns.pack(pady=20)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self._cancelar).pack(side="left", padx=10)

    def _cargar_datos(self):
        data = self.logica.obtener(int(self.producto_id))
        if not data:
            messagebox.showerror("Productos", "No se encontró el producto.")
            if self.on_cancel: self.on_cancel()
            return
        self.vars["nombre"].set(data.get("nombre") or "")
        self.vars["sabor"].set(data.get("sabor") or "")
        self.vars["precio"].set("" if data.get("precio") is None else str(data.get("precio")))
        self.vars["stock"].set("" if data.get("stock") is None else str(data.get("stock")))
        self.vars["peso"].set("" if data.get("peso") is None else str(data.get("peso")))
        self.vars["lote"].set(data.get("lote") or "")
        self.vars["fecha_produccion"].set("" if data.get("fecha_produccion") is None else str(data.get("fecha_produccion")))
        self.vars["fecha_caducidad"].set("" if data.get("fecha_caducidad") is None else str(data.get("fecha_caducidad")))

    def _guardar(self):
        try:
            datos = {k: v.get().strip() for k, v in self.vars.items()}
            datos["precio"] = float(datos["precio"] or 0)
            datos["stock"] = int(datos["stock"] or 0)
            datos["peso"] = None if datos["peso"] == "" else datos["peso"]
            for f in ("fecha_produccion", "fecha_caducidad"):
                if datos[f] == "": datos[f] = None

            if self.modo == "nuevo":
                self.logica.crear(datos)
                messagebox.showinfo("Productos", "Producto creado.")
            else:
                self.logica.actualizar(int(self.producto_id), datos)
                messagebox.showinfo("Productos", "Producto actualizado.")

            if self.on_saved: self.on_saved()
        except Exception as e:
            messagebox.showerror("Productos", f"Error al guardar: {e}")

    def _cancelar(self):
        if self.on_cancel:
            self.on_cancel()
