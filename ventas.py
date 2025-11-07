# ------------------------------------------------------------
#                           ventas.py
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from config import (
    APP_TITLE, APP_BG, COLOR_PRIMARY, APP_FONT, center_window,
)
from logica.ventas_logica import VentasLogica

def _apply_treeview_white():
    style = ttk.Style()
    style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff")
    try:
        style.configure(".", font=APP_FONT)
    except Exception:
        pass


class VentasFrame(tk.Frame):
    def __init__(self, parent, user=None):
        super().__init__(parent, bg=APP_BG)
        _apply_treeview_white()
        self.user = user or {}
        self.content = tk.Frame(self, bg=APP_BG)
        self.content.pack(fill="both", expand=True)
        self._show_lista()

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_lista(self):
        self._clear_content()
        vista = _VentasLista(
            self.content,
            current_user=self.user,
            on_nuevo=lambda: self._show_form(modo="nuevo"),
        )
        vista.pack(fill="both", expand=True)

    def _show_form(self, modo="nuevo", venta_id=None):
        self._clear_content()
        form = _VentaFormFrame(
            self.content,
            modo=modo,
            venta_id=venta_id,
            current_user=self.user,
            on_cancel=self._show_lista,
            on_saved=self._show_lista,
        )
        form.pack(fill="both", expand=True)


# ===================================================================
# LISTA (sin Editar y sin Cobrar)
# ===================================================================
class _VentasLista(tk.Frame):
    def __init__(self, parent, current_user, on_nuevo):
        super().__init__(parent, bg=APP_BG)
        self.current_user = current_user or {}
        self.on_nuevo = on_nuevo

        self.var_buscar = tk.StringVar()
        self.var_solo_con_cliente = tk.BooleanVar(value=False)

        self._build_ui()
        self._cargar_datos_seguro()

    def _build_ui(self):
        header = tk.Frame(self, bg=APP_BG, height=56)
        header.pack(fill="x")
        tk.Label(
            header, text="Ventas",
            bg=APP_BG, fg="#222",
            font=(APP_FONT[0], 22, "bold")
        ).pack(side="left", padx=24, pady=8)

        tk.Frame(self, bg="#e2e2e2", height=1).pack(fill="x", pady=(0, 6))

        bar = tk.Frame(self, bg=APP_BG)
        bar.pack(fill="x", padx=24, pady=(6, 12))

        e = ttk.Entry(bar, textvariable=self.var_buscar, width=40)
        e.pack(side="left", padx=(0, 6))
        e.bind("<Return>", lambda _e: self._cargar_datos_seguro())

        ttk.Button(bar, text="Buscar", command=self._cargar_datos_seguro).pack(side="left", padx=4)
        ttk.Button(bar, text="+ Nuevo", command=self.on_nuevo).pack(side="left", padx=4)
        ttk.Button(bar, text="Refrescar", command=self._cargar_datos).pack(side="left", padx=4)

        ttk.Checkbutton(bar, text="Solo con cliente",
                        variable=self.var_solo_con_cliente,
                        command=self._cargar_datos).pack(side="left", padx=10)

        cols = ("venta_id", "fecha_venta", "cliente", "usuario", "notas", "total")
        self.grid = ttk.Treeview(self, columns=cols, show="headings", height=18)
        self.grid.pack(fill="both", expand=True, padx=24, pady=(0, 24))

        headers = {
            "venta_id": "ID",
            "fecha_venta": "Fecha",
            "cliente": "Cliente",
            "usuario": "Usuario",
            "notas": "Notas",
            "total": "Total (Q)",
        }
        widths = {"venta_id": 80, "fecha_venta": 160, "cliente": 220, "usuario": 160, "notas": 320, "total": 120}
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=widths.get(c, 120), anchor="w")
        self.grid.column("venta_id", anchor="center")
        self.grid.column("total", anchor="e")

    def _cargar_datos_seguro(self):
        try:
            self._cargar_datos()
        except Exception as e:
            import traceback; traceback.print_exc()
            messagebox.showerror("Ventas", f"Error al cargar datos: {e}")

    def _cargar_datos(self):
        self.grid.delete(*self.grid.get_children())
        try:
            rows = VentasLogica.listar(
                busqueda=self.var_buscar.get().strip(),
                solo_con_cliente=self.var_solo_con_cliente.get(),
                limite=300,
            )
        except Exception as e:
            messagebox.showerror("Ventas", f"No se pudo obtener ventas: {e}")
            rows = []

        for r in rows or []:
            self.grid.insert(
                "", "end",
                values=(
                    r.get("venta_id"),
                    str(r.get("fecha_venta") or ""),
                    r.get("cliente") or "(Mostrador)",
                    r.get("usuario") or "",
                    r.get("notas") or "",
                    f"{float(r.get('total') or 0.0):,.2f}",
                )
            )


# ===================================================================
# FORMULARIO (búsqueda por nombre + tabla de productos)
# ===================================================================
class _VentaFormFrame(tk.Frame):
    def __init__(self, parent, modo="nuevo", venta_id=None, current_user=None, on_cancel=None, on_saved=None):
        super().__init__(parent, bg=APP_BG)
        self.modo = modo
        self.venta_id = venta_id
        self.on_cancel = on_cancel
        self.on_saved = on_saved
        self.current_user = current_user or {}

        # Cabecera
        self.vars = {
            "cliente_id": tk.StringVar(),
            "notas": tk.StringVar(),
        }

        # Controles de línea (cantidad / precio)
        self.var_cantidad = tk.StringVar(value="1")
        self.var_precio = tk.StringVar(value="0.00")

        # Búsqueda de productos
        self.var_buscar_prod = tk.StringVar()

        self._build_ui()
        self._buscar_productos()  # carga inicial

        if self.modo == "editar" and self.venta_id:
            self._cargar_datos()

    # ---------- UI ----------
    def _build_ui(self):
        wrap = tk.Frame(self, bg=APP_BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=24)

        # Título
        tk.Label(
            wrap, text="Formulario de Venta",
            bg=COLOR_PRIMARY, fg="#333",
            font=(APP_FONT[0], 11, "bold")
        ).pack(fill="x", pady=(0, 12))

        # ---- Cabecera (arriba) ----
        frm = tk.Frame(wrap, bg=APP_BG)
        frm.pack(fill="x", expand=False)
        frm.columnconfigure((0,1,2,3,4,5), weight=1)

        ttk.Label(frm, text="Cliente ID (opcional):", background=APP_BG)\
            .grid(row=0, column=0, sticky="e", padx=5, pady=6)
        ttk.Entry(frm, textvariable=self.vars["cliente_id"], width=20)\
            .grid(row=0, column=1, padx=5, pady=6, sticky="w")

        ttk.Label(frm, text="Notas:", background=APP_BG)\
            .grid(row=0, column=2, sticky="e", padx=5, pady=6)
        ttk.Entry(frm, textvariable=self.vars["notas"], width=48)\
            .grid(row=0, column=3, columnspan=3, padx=5, pady=6, sticky="ew")

        # ---- Buscador y tabla de productos (ENCIMA) ----
        busc = tk.Frame(wrap, bg=APP_BG)
        busc.pack(fill="x", pady=(10, 4))
        ttk.Label(busc, text="Buscar producto:", background=APP_BG).pack(side="left", padx=(0, 6))
        e = ttk.Entry(busc, textvariable=self.var_buscar_prod, width=40)
        e.pack(side="left")
        e.bind("<KeyRelease>", lambda _e: self._buscar_productos())

        cols_prod = ("producto_id", "nombre", "sabor", "precio_unitario", "stock", "activo")
        self.grid_prod = ttk.Treeview(wrap, columns=cols_prod, show="headings", height=8)
        self.grid_prod.pack(fill="both", expand=False, padx=0, pady=(4, 10))

        headers_prod = {
            "producto_id": "ID", "nombre": "Nombre", "sabor": "Sabor",
            "precio_unitario": "Precio (Q)", "stock": "Stock", "activo": "Activo"
        }
        widths_prod = {"producto_id": 60, "nombre": 260, "sabor": 140, "precio_unitario": 120, "stock": 80, "activo": 80}
        for c in cols_prod:
            self.grid_prod.heading(c, text=headers_prod[c])
            self.grid_prod.column(c, width=widths_prod.get(c, 120), anchor="w")
        self.grid_prod.column("producto_id", anchor="center")
        self.grid_prod.column("precio_unitario", anchor="e")
        self.grid_prod.column("stock", anchor="center")
        self.grid_prod.column("activo", anchor="center")

        # ---- Tabla de líneas (ABAJO) ----
        cols = ("linea", "producto_id", "producto_nombre", "cantidad", "precio_unitario", "total_linea")
        self.grid = ttk.Treeview(wrap, columns=cols, show="headings", height=8)
        self.grid.pack(fill="both", expand=True, padx=0, pady=(6, 6))

        headers = {
            "linea": "#",
            "producto_id": "Producto ID",
            "producto_nombre": "Producto",
            "cantidad": "Cant.",
            "precio_unitario": "Precio (Q)",
            "total_linea": "Total (Q)",
        }
        widths = {"linea": 60, "producto_id": 120, "producto_nombre": 320, "cantidad": 100, "precio_unitario": 140, "total_linea": 140}
        for c in cols:
            self.grid.heading(c, text=headers[c])
            self.grid.column(c, width=widths.get(c, 120), anchor="w")
        self.grid.column("linea", anchor="center")
        self.grid.column("cantidad", anchor="center")
        self.grid.column("total_linea", anchor="e")
        self.grid.column("precio_unitario", anchor="e")

        # ---- Debajo de la tabla: FILA 1 (Agregar / Eliminar + Total) ----
        bottom_actions = tk.Frame(wrap, bg=APP_BG)
        bottom_actions.pack(fill="x", padx=0, pady=(0, 4))

        left_act = tk.Frame(bottom_actions, bg=APP_BG)
        left_act.pack(side="left")

        # Controles de cantidad/precio para agregar
        ttk.Label(left_act, text="Cantidad:", background=APP_BG).pack(side="left", padx=(0, 4))
        ttk.Entry(left_act, textvariable=self.var_cantidad, width=8).pack(side="left", padx=(0, 10))
        ttk.Label(left_act, text="Precio (Q):", background=APP_BG).pack(side="left", padx=(0, 4))
        ttk.Entry(left_act, textvariable=self.var_precio, width=10).pack(side="left", padx=(0, 12))

        ttk.Button(left_act, text="Agregar", command=self._agregar_linea_desde_producto).pack(side="left", padx=6, pady=6)
        ttk.Button(left_act, text="Eliminar", command=self._quitar_linea_sel).pack(side="left", padx=6, pady=6)

        right_tot = tk.Frame(bottom_actions, bg=APP_BG)
        right_tot.pack(side="right")
        ttk.Label(right_tot, text="Total:", background=APP_BG).pack(side="left", padx=(0, 6))
        self.lbl_total = ttk.Label(right_tot, text="Q 0.00", background=APP_BG)
        self.lbl_total.pack(side="left")

        # ---- Debajo de la tabla: FILA 2 (Guardar / Cancelar) ----
        bottom_save = tk.Frame(wrap, bg=APP_BG)
        bottom_save.pack(fill="x", padx=0, pady=(2, 0))
        btns = tk.Frame(bottom_save, bg=APP_BG)
        btns.pack(pady=8)
        ttk.Button(btns, text="Guardar", command=self._guardar).pack(side="left", padx=10)
        ttk.Button(btns, text="Cancelar", command=self._cancelar).pack(side="left", padx=10)

    # ---------- Data ----------
    def _buscar_productos(self):
        try:
            texto = self.var_buscar_prod.get().strip()
            rows = VentasLogica.buscar_productos(texto=texto, solo_activos=True, limite=80)
        except Exception as e:
            messagebox.showerror("Ventas", f"No se pudo buscar productos: {e}")
            rows = []

        self.grid_prod.delete(*self.grid_prod.get_children())
        for r in rows or []:
            self.grid_prod.insert(
                "", "end",
                values=(
                    r.get("producto_id"),
                    r.get("nombre") or "",
                    r.get("sabor") or "",
                    f"{float(r.get('precio_unitario') or 0.0):,.2f}",
                    r.get("stock") or 0,
                    "Sí" if bool(r.get("activo")) else "No",
                )
            )

    def _cargar_datos(self):
        data = VentasLogica.obtener_venta(int(self.venta_id))
        if not data:
            messagebox.showerror("Ventas", "No se encontró la venta.")
            if self.on_cancel:
                self.on_cancel()
            return

        self.vars["cliente_id"].set("" if data.get("cliente_id") is None else str(data.get("cliente_id")))
        self.vars["notas"].set(data.get("notas") or "")
        self.grid.delete(*self.grid.get_children())
        for r in data.get("detalle") or []:
            self.grid.insert(
                "", "end",
                values=(
                    r.get("linea"),
                    r.get("producto_id"),
                    r.get("producto_nombre") or "",
                    r.get("cantidad"),
                    f"{float(r.get('precio_unitario') or 0.0):,.2f}",
                    f"{float(r.get('total_linea') or 0.0):,.2f}",
                )
            )
        self._recalcular_total_label()

    # ---------- Líneas ----------
    def _agregar_linea_desde_producto(self):
        # necesita un producto seleccionado en la tabla de productos
        sel = self.grid_prod.focus()
        if not sel:
            messagebox.showinfo("Ventas", "Selecciona un producto de la lista superior.")
            return
        vals = self.grid_prod.item(sel, "values")
        try:
            pid = int(vals[0])
            nombre = vals[1]
            # precio por defecto: de la tabla superior (columna precio)
            precio_def = float(str(vals[3]).replace(",", ""))
        except Exception:
            messagebox.showerror("Ventas", "Producto seleccionado inválido.")
            return

        # cantidad y precio actuales de los inputs
        try:
            cant = int(self.var_cantidad.get().strip())
        except Exception:
            cant = 1
        if cant <= 0:
            messagebox.showerror("Ventas", "La cantidad debe ser mayor que 0.")
            return

        try:
            punit = float(self.var_precio.get().strip())
        except Exception:
            punit = 0.0
        if punit <= 0:
            punit = precio_def  # usa el precio del producto si input es 0

        if punit < 0:
            messagebox.showerror("Ventas", "El precio no puede ser negativo.")
            return

        total_linea = cant * punit
        next_linea = len(self.grid.get_children()) + 1
        self.grid.insert(
            "", "end",
            values=(next_linea, pid, nombre, cant, f"{punit:,.2f}", f"{total_linea:,.2f}")
        )

        # reset rápido de controles (opcional)
        self.var_cantidad.set("1")
        self.var_precio.set("0.00")
        self._recalcular_total_label()

    def _quitar_linea_sel(self):
        sel = self.grid.focus()
        if not sel:
            messagebox.showinfo("Ventas", "Selecciona una línea para eliminar.")
            return
        self.grid.delete(sel)
        self._reordenar_lineas()
        self._recalcular_total_label()

    def _reordenar_lineas(self):
        for idx, iid in enumerate(self.grid.get_children(), start=1):
            vals = list(self.grid.item(iid, "values"))
            vals[0] = idx
            self.grid.item(iid, values=vals)

    def _recalcular_total_label(self):
        tot = 0.0
        for iid in self.grid.get_children():
            vals = self.grid.item(iid, "values")
            try:
                tot += float(str(vals[-1]).replace(",", ""))
            except Exception:
                pass
        self.lbl_total.config(text=f"Q {tot:,.2f}")

    # ---------- Guardar / Cancelar ----------
    def _recopilar_lineas(self):
        lineas = []
        for iid in self.grid.get_children():
            linea, pid, nombre, cant, precio, total = self.grid.item(iid, "values")
            try:
                lineas.append({
                    "producto_id": int(pid),
                    "cantidad": int(cant),
                    "precio_unitario": float(str(precio).replace(",", "")),
                })
            except Exception:
                raise ValueError("Revisa que todas las líneas tengan datos válidos.")
        if not lineas:
            raise ValueError("Agrega al menos una línea.")
        return lineas

    def _guardar(self):
        try:
            cliente_id = self.vars["cliente_id"].get().strip()
            cliente_id = int(cliente_id) if cliente_id else None
            cab = {
                "usuario_id": int(self.current_user.get("usuario_id", 1) or 1),
                "cliente_id": cliente_id,
                "notas": self.vars["notas"].get().strip(),
            }
            lineas = self._recopilar_lineas()

            vid = VentasLogica.insertar(cab, lineas)
            VentasLogica.crear_recibo_total(vid)   # recibo automático

            messagebox.showinfo("Ventas", f"Venta creada y cobrada (ID: {vid}).")
            if self.on_saved:
                self.on_saved()

        except Exception as e:
            messagebox.showerror("Ventas", f"Error al guardar: {e}")

    def _cancelar(self):
        if self.on_cancel:
            self.on_cancel()


# -------------------- Ejecutar aislado --------------------
if __name__ == "__main__":
    root = tk.Tk()
    root.title(f"{APP_TITLE} - Ventas")
    root.configure(bg=APP_BG)
    center_window(root, width=1000, height=700)

    user_demo = {"usuario_id": 1, "username": "caja1", "rol": "CAJA"}
    app = VentasFrame(root, user=user_demo)
    app.pack(fill="both", expand=True)
    root.mainloop()
