# -----------------------------------------------
#               Ventana de inicio
# -----------------------------------------------

import tkinter as tk
from datetime import datetime
from config import (APP_TITLE, APP_WIDTH, APP_HEIGHT,
                    COLOR_PRIMARY, APP_BG, APP_FONT,center_window,)

def fecha_es_hoy():
    dias = ["lunes","martes","miércoles","jueves","viernes","sábado","domingo"]
    meses = ["enero","febrero","marzo","abril","mayo","junio",
             "julio","agosto","septiembre","octubre","noviembre","diciembre"]
    now = datetime.now()                  
    dia_semana = dias[now.weekday()]      
    mes = meses[now.month - 1]           
    return f"Hoy es {dia_semana} {now.day} de {mes} de {now.year}"

class MainWindow(tk.Tk):
    def __init__(self, user):
        super().__init__()
        self.title(APP_TITLE)         
        self.configure(bg=APP_BG)      
        self.user = user               

        # Fuente 
        self.option_add("*Font", APP_FONT)

        # Centra la ventana
        center_window(self, width=max(APP_WIDTH, 1200), height=max(APP_HEIGHT, 700))

        # Frame para sidebar
        self.sidebar = tk.Frame(self, width=375, bg=COLOR_PRIMARY, bd=0, highlightthickness=0)
        self.sidebar.pack(side="left", fill="y")

        # Contenido principal 
        self.content = tk.Frame(self, bg=APP_BG, bd=0, highlightthickness=0)
        self.content.pack(side="right", fill="both", expand=True)

        # Menú y pantalla de bienvenida
        self._build_sidebar()
        self._build_welcome()

    # ---------- Utilidades ----------
    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _section_title(self, parent, text, size=24):
        return tk.Label(parent, text=text, bg=APP_BG, fg=COLOR_PRIMARY,
                        font=("Segoe UI", size, "bold"), anchor="w")

    # ---------- Sidebar ----------
    def _build_sidebar(self):

        tk.Label(self.sidebar, text="Menú",
                 bg=COLOR_PRIMARY, fg="#333", anchor="w",
                 font=("Segoe UI", 14, "bold"),
                 padx=16, pady=16).pack(fill="x")

        botones = [
            ("Inicio",       self._build_welcome),
            ("Clientes",     self._mostrar_clientes),
            ("Pedidos",      self._mostrar_pedidos),  
            ("Productos",    self._mostrar_productos),
            ("Recibos",      self._mostrar_recibos),
            ("Usuarios",     self._mostrar_usuarios),
            ("Ventas",       self._mostrar_ventas),
            ("Reportes",     lambda: self._placeholder("Reportes")),  # Tempporal
            ("Reportes",     self._mostrar_reportes),
        ]

       # Restringidos para rol CAJA
        rol = (self.user.get("rol") or "").upper()
        visibles_caja = {"Inicio","Clientes","Pedidos","Productos","Recibos","Ventas"}

        for texto, cmd in botones:
            if rol == "CAJA" and texto not in visibles_caja:
                continue
            self._menu_button(texto, cmd)

        # sidebar(usuario y rol)
        tk.Label(self.sidebar,
                 text=f"Sesión: {self.user.get('username','')}\nRol: {rol}",
                 bg=COLOR_PRIMARY, fg="#333", justify="left",
                 font=("Segoe UI", 10), padx=16, pady=16).pack(side="bottom", fill="x")

    def _menu_button(self, texto, command):

        b = tk.Button(self.sidebar, text=f"  {texto}",
                      font=("Segoe UI", 12, "bold"),
                      bg=COLOR_PRIMARY, fg="#333",
                      activebackground=COLOR_PRIMARY, activeforeground="#000",
                      relief="raised", bd=1, padx=12, pady=8,
                      anchor="w", command=command, highlightthickness=0)
        b.pack(fill="x", padx=12, pady=6)

    # ---------- Pantalla de inicio ----------
    def _build_welcome(self):
        self._clear_content()  # Limpia el panel antes de dibujar

        # Contenedor interno 
        cont = tk.Frame(self.content, bg=APP_BG)
        cont.pack(fill="both", expand=True, padx=30, pady=40)

        # Fecha 
        tk.Label(cont, text=fecha_es_hoy(),
                 bg=APP_BG, fg="#245",
                 font=("Segoe UI", 13, "bold")).pack(pady=(5, 30), anchor="center")

        # "Bienvenido" 
        self._section_title(cont, "Bienvenido", size=45).pack(anchor="w", pady=(0, 35))

        # Descriptcion
        mensaje = (
            "Sistema de gestión para Pastelería La Dulsura.\n"
            "Administra clientes, pedidos, productos, recibos, ventas y reportes\n"
            "de forma rápida y ordenada."
        )
        tk.Label(cont, text=mensaje, justify="left",
                 bg=APP_BG, fg="#333", font=("Segoe UI", 13)).pack(anchor="w", pady=(8, 0))

# Modulos temporales
    def _placeholder(self, titulo):

        self._clear_content()
        cont = tk.Frame(self.content, bg=APP_BG)
        cont.pack(fill="both", expand=True, padx=30, pady=30)
        self._section_title(cont, titulo, size=24).pack(anchor="w", pady=(0, 10))
        tk.Label(cont, text="()",
                 bg=APP_BG, fg="#555", font=("Segoe UI", 12)).pack(anchor="w")

# ----- Modulos -----      
    def _mostrar_clientes(self):
        self._clear_content()
        from clientes import ClientesFrame 
        vista = ClientesFrame(self.content)
        vista.pack(fill="both", expand=True)

    def _mostrar_pedidos(self):
        self._clear_content()
        from pedidos import PedidosFrame
        vista = PedidosFrame(self.content, user=self.user)
        vista.pack(fill="both", expand=True)

    def _mostrar_productos(self):
        self._clear_content()
        from productos import ProductosFrame
        vista = ProductosFrame(self.content, user=self.user)
        vista.pack(fill="both", expand=True)
    
    def _mostrar_recibos(self):
        self._clear_content()
        from recibos import RecibosFrame
        vista = RecibosFrame(self.content, current_user_id=self.user.get("usuario_id", 1))
        vista.pack(fill="both", expand=True)
    
    def _mostrar_ventas(self):
        self._clear_content()
        from ventas import VentasFrame
        vista = VentasFrame(self.content, user=self.user)
        vista.pack(fill="both", expand=True)

    def _mostrar_usuarios(self):
        self._clear_content()
        from usuarios import UsuariosFrame
        vista = UsuariosFrame(self.content)
        vista.pack(fill="both", expand=True)

    def _mostrar_reportes(self):
        self._clear_content()
        try:
            from reportes import ReportesFrame
            vista = ReportesFrame(self.content)
            vista.pack(fill="both", expand=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            from tkinter import messagebox
            messagebox.showerror("Reportes", f"No se pudo abrir el módulo de reportes:\n{e}")

