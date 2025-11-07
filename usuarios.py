# ------------------------------------------------------------
#                         usuarios.py
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    APP_TITLE, APP_BG, COLOR_PRIMARY, APP_FONT, center_window,
)
from logica.usuarios_logica import UsuariosLogica, ESTADOS_VALIDOS

# ---- estilos auxiliares (igual que Clientes) -------------------------
def _apply_treeview_white():
    style = ttk.Style()
    style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff")
    try:
        style.configure(".", font=APP_FONT)
    except Exception:
        pass


class UsuariosFrame(tk.Frame):
    """
    Módulo Usuarios:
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
        vista = _UsuariosLista(
            self.content,
            on_nuevo=lambda: self._show_form(modo="nuevo"),
            on_editar=lambda uid: self._show_form(modo="editar", usuario_id=uid),
        )
        vista.pack(fill="both", expand=True)

    def _show_form(self, modo="nuevo", usuario_id=None):
        self._clear_content()
        form = _UsuarioFormFrame(
            self.content,
            modo=modo,
            usuario_id=usuario_id,
            on_cancel=self._show_lista,
            on_saved=self._show_lista,
        )
        form.pack(fill="both", expand=True)


# ===================================================================
# Vista LISTA
# ===================================================================
class _UsuariosLista(tk.Frame):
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
            text=f"Usuarios",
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

        ttk.Button(bar, text="Buscar", command=self._cargar_datos_seguro).pack(side="left", padx=4)
        ttk.Button(bar, text="+ Nuevo", command=self.on_nuevo).pack(side="left", padx=4)
        ttk.Button(bar, text="Editar", command=self._editar_sel).pack(side="left", padx=4)
        ttk.Button(bar, text="Estado", command=self._toggle_sel).pack(side="left", padx=4)
        ttk.Button(bar, text="Refrescar", command=self._cargar_datos).pack(side="left", padx=4)

        ttk.Checkbutton(bar, text="Solo activos",
                        variable=self.var_solo_activos,
                        command=self._cargar_datos).pack(side="left", padx=10)

        # Tabla
        cols = ("usuario_id", "username", "nombre_completo", "rol", "correo", "estado", "ultimo_acceso_at")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        headers = {
            "usuario_id": "ID",
            "username": "Usuario",
            "nombre_completo": "Nombre",
            "rol": "Rol",
            "correo": "Correo",
            "estado": "Estado",
            "ultimo_acceso_at": "Último acceso",
        }
        widths = {
            "usuario_id": 70, "username": 160, "nombre_completo": 220, "rol": 100,
            "correo": 240, "estado": 120, "ultimo_acceso_at": 160
        }
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=widths.get(c, 120), anchor="w")
        self.grid.column("usuario_id", anchor="center")
        self.grid.column("rol", anchor="center")
        self.grid.column("estado", anchor="center")

        self.grid.bind("<Double-1>", self._editar_dblclick)

    # ---------- helpers ----------
    def _cargar_datos_seguro(self):
        try:
            self._cargar_datos()
        except Exception as e:
            import traceback; traceback.print_exc()
            messagebox.showerror("Usuarios", f"Error al cargar datos: {e}")

    def _cargar_datos(self):
        self.grid.delete(*self.grid.get_children())
        try:
            rows = UsuariosLogica.listar_todos(
                busqueda=self.var_buscar.get().strip(),
                solo_activos=self.var_solo_activos.get()
            ) or []
        except Exception as e:
            messagebox.showerror("Usuarios", f"No se pudo obtener usuarios: {e}")
            rows = []

        for r in rows:
            self.grid.insert(
                "", "end",
                values=(
                    r.get("usuario_id"),
                    r.get("username") or "",
                    r.get("nombre_completo") or "",
                    r.get("rol") or "",
                    r.get("correo") or "",
                    r.get("estado") or "",
                    r.get("ultimo_acceso_at") or ""
                )
            )

    def _get_sel_id(self):
        item = self.grid.focus()
        if not item:
            return None
        return self.grid.item(item, "values")[0]

    def _editar_sel(self, _evt=None):
        uid = self._get_sel_id()
        if not uid:
            messagebox.showinfo("Usuarios", "Selecciona un usuario para editar.")
            return
        self.on_editar(int(uid))

    def _editar_dblclick(self, _evt=None):
        self._editar_sel()

    def _toggle_sel(self):
        uid = self._get_sel_id()
        if not uid:
            messagebox.showinfo("Usuarios", "Selecciona un usuario para cambiar su estado.")
            return
        vals = self.grid.item(self.grid.focus(), "values")
        estado = (vals[5] if vals and len(vals) > 5 else "INACTIVO") or "INACTIVO"
        activar = (estado != "ACTIVO")
        try:
            UsuariosLogica.cambiar_estado(int(uid), activar)
            self._cargar_datos()
            messagebox.showinfo("Usuarios", "Estado actualizado.")
        except Exception as e:
            messagebox.showerror("Usuarios", f"No se pudo cambiar el estado: {e}")


# ===================================================================
# Vista FORMULARIO (embebido)
# ===================================================================
class _UsuarioFormFrame(tk.Frame):
    def __init__(self, parent, modo="nuevo", usuario_id=None, on_cancel=None, on_saved=None):
        super().__init__(parent, bg=APP_BG)
        self.modo = modo
        self.usuario_id = usuario_id
        self.on_cancel = on_cancel
        self.on_saved = on_saved

        self.vars = {
            "username": tk.StringVar(),
            "nombre_completo": tk.StringVar(),
            "correo": tk.StringVar(),
            "rol": tk.StringVar(value="CAJA"),   # Solo GERENTE/CAJA
            "estado": tk.StringVar(value="ACTIVO"),  # Combobox con ACTIVO/INACTIVO/BLOQUEADO
            "password": tk.StringVar(),
            "password_confirm": tk.StringVar(),
            "reset_password": tk.BooleanVar(value=(modo == "nuevo")),  # En nuevo, se requiere
        }

        self._build_ui()
        if self.modo == "editar" and self.usuario_id:
            self._cargar_datos()

    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        # Banda de título
        tk.Label(
            wrap, text="Formulario de Usuario",
            bg=COLOR_PRIMARY, fg="#333",
            font=(APP_FONT[0], 11, "bold")
        ).pack(fill="x", pady=(0, 20))

        # Formulario
        form = tk.Frame(wrap, bg=APP_BG)
        form.pack(expand=True)
        form.columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        # Fila 1: username | nombre
        ttk.Label(form, text="Usuario*:", background=APP_BG).grid(row=0, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["username"], width=24, state=("disabled" if self.modo == "editar" else "normal"))\
            .grid(row=0, column=1, padx=5, pady=6)

        ttk.Label(form, text="Nombre:", background=APP_BG).grid(row=0, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["nombre_completo"], width=28).grid(row=0, column=3, columnspan=3, padx=5, pady=6, sticky="ew")

        # Fila 2: correo | rol | estado
        ttk.Label(form, text="Correo:", background=APP_BG).grid(row=1, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(form, textvariable=self.vars["correo"], width=24).grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(form, text="Rol:", background=APP_BG).grid(row=1, column=2, sticky="e", padx=5, pady=6)
        ttk.Combobox(
            form, textvariable=self.vars["rol"],
            values=["GERENTE", "CAJA"], state="readonly", width=16
        ).grid(row=1, column=3, padx=5, pady=6, sticky="w")

        ttk.Label(form, text="Estado:", background=APP_BG).grid(row=1, column=4, sticky="e", padx=5, pady=6)
        ttk.Combobox(
            form, textvariable=self.vars["estado"],
            values=sorted(list(ESTADOS_VALIDOS)), state="readonly", width=16
        ).grid(row=1, column=5, padx=5, pady=6, sticky="w")

        # Fila 3: contraseña (crear o restablecer)
        # Checkbox para activar/desactivar los campos de contraseña en edición
        if self.modo == "editar":
            ttk.Checkbutton(form, text="Restablecer contraseña", variable=self.vars["reset_password"],
                            command=self._toggle_pwd_fields).grid(row=2, column=0, sticky="w", padx=5, pady=(10, 0))

        ttk.Label(form, text=("Contraseña*:" if self.modo == "nuevo" else "Contraseña:"), background=APP_BG)\
            .grid(row=3, column=0, sticky="e", padx=5, pady=6)
        self.e_pwd = ttk.Entry(form, textvariable=self.vars["password"], width=24, show="*")
        self.e_pwd.grid(row=3, column=1, padx=5, pady=6)

        ttk.Label(form, text=("Confirmar*:" if self.modo == "nuevo" else "Confirmar:"), background=APP_BG)\
            .grid(row=3, column=2, sticky="e", padx=5, pady=6)
        self.e_pwd2 = ttk.Entry(form, textvariable=self.vars["password_confirm"], width=24, show="*")
        self.e_pwd2.grid(row=3, column=3, padx=5, pady=6)

        if self.modo == "editar":
            # En edición, por defecto deshabilitar hasta marcar "Restablecer contraseña"
            self._toggle_pwd_fields()

        # Botones
        btns = tk.Frame(wrap, bg=APP_BG)
        btns.pack(pady=20)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self._cancelar).pack(side="left", padx=10)

    def _toggle_pwd_fields(self):
        enabled = self.vars["reset_password"].get()
        state = "normal" if enabled else "disabled"
        self.e_pwd.configure(state=state)
        self.e_pwd2.configure(state=state)

    def _cargar_datos(self):
        data = UsuariosLogica.obtener_por_id(int(self.usuario_id))
        if not data:
            messagebox.showerror("Usuarios", "No se encontró el usuario.")
            if self.on_cancel:
                self.on_cancel()
            return

        self.vars["username"].set(data.get("username") or "")
        self.vars["nombre_completo"].set(data.get("nombre_completo") or "")
        self.vars["correo"].set(data.get("correo") or "")
        # Rol: nunca ADMIN en UI (si viniera por DB, cae como CAJA para edición)
        rol = data.get("rol") or "CAJA"
        self.vars["rol"].set("CAJA" if rol == "ADMIN" else rol)
        self.vars["estado"].set(data.get("estado") or "ACTIVO")

    def _guardar(self):
        try:
            # Validación ligera
            username = self.vars["username"].get().strip()
            if not username:
                raise ValueError("El nombre de usuario es obligatorio.")
            email = self.vars["correo"].get().strip()
            if email and ("@" not in email or "." not in email.split("@")[-1]):
                raise ValueError("El correo no parece válido.")

            datos = {}
            for k, v in self.vars.items():
                if isinstance(v, (tk.StringVar, tk.BooleanVar)):
                    datos[k] = v.get()

            if self.modo == "nuevo":
                # En nuevo, password requerido y rol limitado a GERENTE/CAJA
                if not datos.get("password"):
                    raise ValueError("La contraseña es obligatoria.")
                UsuariosLogica.insertar(datos)
                messagebox.showinfo("Usuarios", "Usuario creado.")
            else:
                # En edición, solo hashear si reset_password=True
                UsuariosLogica.actualizar(int(self.usuario_id), datos)
                messagebox.showinfo("Usuarios", "Usuario actualizado.")

            if self.on_saved:
                self.on_saved()
        except Exception as e:
            messagebox.showerror("Usuarios", f"Error al guardar: {e}")

    def _cancelar(self):
        if self.on_cancel:
            self.on_cancel()

