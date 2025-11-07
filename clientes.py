# ------------------------------------------------------------
#                         clientes.py 
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    APP_TITLE, APP_BG, COLOR_PRIMARY, APP_FONT, center_window,
)
from logica.clientes_logica import ClientesLogica


# ---- estilos auxiliares -------------------------------------------------
def _apply_treeview_white():
    """Fondo blanco para la grilla, igual que en Productos."""
    style = ttk.Style()
    style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff")
    try:
        style.configure(".", font=APP_FONT)
    except Exception:
        pass


class ClientesFrame(tk.Frame):
    """
    Módulo Clientes (mismo patrón que Productos):
    - Vista de lista
    - Formulario embebido que reemplaza a la lista (no abre ventanas nuevas)
    """
    def __init__(self, parent):
        super().__init__(parent, bg=APP_BG)
        _apply_treeview_white()

        self.content = tk.Frame(self, bg=APP_BG)
        self.content.pack(fill="both", expand=True)

        self._show_lista()

    # ----- navegación interna -----
    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_lista(self):
        self._clear_content()
        vista = _ClientesLista(
            self.content,
            on_nuevo=lambda: self._show_form(modo="nuevo"),
            on_editar=lambda cid: self._show_form(modo="editar", cliente_id=cid),
        )
        vista.pack(fill="both", expand=True)

    def _show_form(self, modo="nuevo", cliente_id=None):
        self._clear_content()
        form = _ClienteFormFrame(
            self.content,
            modo=modo,
            cliente_id=cliente_id,
            on_cancel=self._show_lista,
            on_saved=self._show_lista,
        )
        form.pack(fill="both", expand=True)


# ===================================================================
# Vista LISTA (misma barra/estilo que Productos)
# ===================================================================
class _ClientesLista(tk.Frame):
    def __init__(self, parent, on_nuevo, on_editar):
        super().__init__(parent, bg=APP_BG)
        self.on_nuevo = on_nuevo
        self.on_editar = on_editar

        self.var_buscar = tk.StringVar()
        self.var_solo_activos = tk.BooleanVar(value=True)

        self._build_ui()
        self._cargar_datos_seguro()

    def _build_ui(self):
        # Encabezado
        header = tk.Frame(self, bg=APP_BG, height=56)
        header.pack(fill="x")
        tk.Label(
            header,
            text=f"Clientes",
            bg=APP_BG, fg="#222",
            font=(APP_FONT[0], 22, "bold")
        ).pack(side="left", padx=24, pady=8)

        # Línea divisoria
        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", pady=(0, 6))

        # Toolbar
        bar = tk.Frame(self, bg=APP_BG)
        bar.pack(fill="x", padx=24, pady=(6, 12))

        e = ttk.Entry(bar, textvariable=self.var_buscar, width=40)
        e.pack(side="left", padx=(0, 6))
        e.bind("<Return>", lambda _e: self._cargar_datos_seguro())

        ttk.Button(bar, text="Buscar", command=self._cargar_datos_seguro)\
            .pack(side="left", padx=4)
        ttk.Button(bar, text="+ Nuevo", command=self.on_nuevo)\
            .pack(side="left", padx=4)
        ttk.Button(bar, text="Editar", command=self._editar_sel)\
            .pack(side="left", padx=4)
        ttk.Button(bar, text="Estado", command=self._toggle_sel)\
            .pack(side="left", padx=4)
        ttk.Button(bar, text="Refrescar", command=self._cargar_datos)\
            .pack(side="left", padx=4)

        ttk.Checkbutton(bar, text="Solo activos",
                        variable=self.var_solo_activos,
                        command=self._cargar_datos)\
            .pack(side="left", padx=10)

        # Tabla
        cols = ("cliente_id", "nombre", "telefono", "correo", "direccion", "estado")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        headers = {
            "cliente_id": "ID",
            "nombre": "Nombre",
            "telefono": "Teléfono",
            "correo": "Correo",
            "direccion": "Dirección",
            "estado": "Estado",
        }
        widths = {"cliente_id": 80, "nombre": 220, "telefono": 140, "correo": 240, "direccion": 260, "estado": 120}
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=widths.get(c, 120), anchor="w")
        self.grid.column("cliente_id", anchor="center")
        self.grid.column("estado", anchor="center")

        self.grid.bind("<Double-1>", self._editar_dblclick)

    # ---------- helpers ----------
    def _cargar_datos_seguro(self):
        try:
            self._cargar_datos()
        except Exception as e:
            import traceback; traceback.print_exc()
            messagebox.showerror("Clientes", f"Error al cargar datos: {e}")

    def _cargar_datos(self):
        self.grid.delete(*self.grid.get_children())
        try:
            rows = ClientesLogica.listar_todos(
                busqueda=self.var_buscar.get().strip(),
                solo_activos=self.var_solo_activos.get()
            ) or []
        except Exception as e:
            messagebox.showerror("Clientes", f"No se pudo obtener clientes: {e}")
            rows = []

        for r in rows:
            estado_txt = "ACTIVO" if bool(r.get("estado")) else "INACTIVO"
            self.grid.insert(
                "", "end",
                values=(
                    r.get("cliente_id"), r.get("nombre"),
                    r.get("telefono") or "", r.get("correo") or "",
                    r.get("direccion") or "", estado_txt
                )
            )

    def _get_sel_id(self):
        item = self.grid.focus()
        if not item:
            return None
        return self.grid.item(item, "values")[0]

    def _editar_sel(self, _evt=None):
        cid = self._get_sel_id()
        if not cid:
            messagebox.showinfo("Clientes", "Selecciona un cliente para editar.")
            return
        self.on_editar(int(cid))

    def _editar_dblclick(self, _evt=None):
        self._editar_sel()

    def _toggle_sel(self):
        cid = self._get_sel_id()
        if not cid:
            messagebox.showinfo("Clientes", "Selecciona un cliente para cambiar su estado.")
            return
        vals = self.grid.item(self.grid.focus(), "values")
        actual_activo = True if (vals and vals[-1] == "ACTIVO") else False
        try:
            ClientesLogica.cambiar_estado(int(cid), not actual_activo)
            self._cargar_datos()
            messagebox.showinfo("Clientes", "Estado actualizado.")
        except Exception as e:
            messagebox.showerror("Clientes", f"No se pudo cambiar el estado: {e}")


# ===================================================================
# Vista FORMULARIO (embebido) — banda de título y 3 filas
# ===================================================================
class _ClienteFormFrame(tk.Frame):
    def __init__(self, parent, modo="nuevo", cliente_id=None, on_cancel=None, on_saved=None):
        super().__init__(parent, bg=APP_BG)
        self.modo = modo
        self.cliente_id = cliente_id
        self.on_cancel = on_cancel
        self.on_saved = on_saved

        self.vars = {
            "nombre": tk.StringVar(),
            "telefono": tk.StringVar(),
            "tipo": tk.StringVar(value="MOVIL"),
            "correo": tk.StringVar(),
            "direccion": tk.StringVar(),
            "estado": tk.BooleanVar(value=True),
        }

        self._build_ui()
        if self.modo == "editar" and self.cliente_id:
            self._cargar_datos()

    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        # Banda de título
        tk.Label(
            wrap, text="Formulario de Cliente",
            bg=COLOR_PRIMARY, fg="#333",
            font=(APP_FONT[0], 11, "bold")
        ).pack(fill="x", pady=(0, 20))

        # Formulario en 3 filas
        form = tk.Frame(wrap, bg=APP_BG)
        form.pack(expand=True)
        form.columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        # Fila 1: Nombre | Teléfono | Tipo
        ttk.Label(form, text="Nombre*:", background=APP_BG).grid(row=0, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["nombre"], width=24).grid(row=0, column=1, padx=5, pady=6)

        ttk.Label(form, text="Teléfono:", background=APP_BG).grid(row=0, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["telefono"], width=20).grid(row=0, column=3, padx=5, pady=6)

        ttk.Label(form, text="Tipo:", background=APP_BG).grid(row=0, column=4, sticky="e", padx=5, pady=6)
        ttk.Combobox(form, textvariable=self.vars["tipo"], values=["MOVIL", "CASA", "TRABAJO", "OTRO"],
                     state="readonly", width=18).grid(row=0, column=5, padx=5, pady=6)

        # Fila 2: Correo | Dirección (ancha)
        ttk.Label(form, text="Correo:", background=APP_BG).grid(row=1, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["correo"], width=24).grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(form, text="Dirección:", background=APP_BG).grid(row=1, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["direccion"], width=40).grid(row=1, column=3, columnspan=3, padx=5, pady=6, sticky="ew")

        # Fila 3: Estado (edición)
        ttk.Checkbutton(form, text="Activo", variable=self.vars["estado"]).grid(row=2, column=0, sticky="w", padx=5, pady=(10, 0))

        # Botones
        btns = tk.Frame(wrap, bg=APP_BG)
        btns.pack(pady=20)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self._cancelar).pack(side="left", padx=10)

    def _cargar_datos(self):
        data = ClientesLogica.obtener_por_id(int(self.cliente_id))
        if not data:
            messagebox.showerror("Clientes", "No se encontró el cliente.")
            if self.on_cancel:
                self.on_cancel()
            return
        self.vars["nombre"].set(data.get("nombre") or "")
        self.vars["telefono"].set(data.get("telefono") or "")
        self.vars["tipo"].set(data.get("tipo") or "MOVIL")
        self.vars["correo"].set(data.get("correo") or "")
        self.vars["direccion"].set(data.get("direccion") or "")
        self.vars["estado"].set(bool(data.get("estado", True)))

    def _guardar(self):
        try:
            # Validación ligera
            if not (self.vars["nombre"].get().strip()):
                raise ValueError("El nombre es obligatorio.")
            email = self.vars["correo"].get().strip()
            if email and ("@" not in email or "." not in email.split("@")[-1]):
                raise ValueError("El correo no parece válido.")

            datos = {k: v.get().strip() if isinstance(v, tk.StringVar) else v.get()
                     for k, v in self.vars.items()}

            if self.modo == "nuevo":
                ClientesLogica.insertar(datos)
                messagebox.showinfo("Clientes", "Cliente creado.")
            else:
                ClientesLogica.actualizar(int(self.cliente_id), datos)
                messagebox.showinfo("Clientes", "Cliente actualizado.")

            if self.on_saved:
                self.on_saved()
        except Exception as e:
            messagebox.showerror("Clientes", f"Error al guardar: {e}")

    def _cancelar(self):
        if self.on_cancel:
            self.on_cancel()


