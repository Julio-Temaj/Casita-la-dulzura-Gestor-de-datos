# -----------------------------------------------
#                    LogIn
# -----------------------------------------------

import tkinter as tk
from tkinter import ttk, messagebox
from passlib.hash import bcrypt
from db import db
from config import (APP_TITLE, APP_WIDTH, APP_HEIGHT,
                    COLOR_PRIMARY, APP_BG, APP_FONT,center_window,)

# ----- Funciones Auxiliares -----
def is_bcrypt(h: str) -> bool:
  
    return bool(h) and (h.startswith("$2a$") or h.startswith("$2b$") or h.startswith("$2y$"))

# Compara una contraseña ingresada con el almacenado.
def verify_password(input_pw: str, stored_hash: str) -> bool:
    try:
        return bcrypt.verify(input_pw, stored_hash) if is_bcrypt(stored_hash) else (input_pw == stored_hash)
    except Exception:
        return False

# ----- Ventana de Login -----
class LoginWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.title(f"{APP_TITLE} - Login")
        self.resizable(False, False)

        self.configure(bg=APP_BG)
        center_window(self) 
        self.on_success = on_success   # guarda la función de éxito

        # -------- Frame principal centrado --------
        frm = ttk.Frame(self, padding=30)
        frm.place(relx=0.5, rely=0.5, anchor="center")

        # Etiquetas de usuario y contraseña
        ttk.Label(frm, text="Usuario", font=APP_FONT).grid(row=0, column=0, sticky="e", pady=8, padx=8)
        ttk.Label(frm, text="Contraseña", font=APP_FONT).grid(row=1, column=0, sticky="e", pady=8, padx=8)

        # Entradas de texto
        self.ent_user = ttk.Entry(frm, width=30, font=APP_FONT)
        self.ent_pass = ttk.Entry(frm, show="•", width=30, font=APP_FONT) 
        self.ent_user.grid(row=0, column=1, pady=8, padx=8)
        self.ent_pass.grid(row=1, column=1, pady=8, padx=8)

        # Fuente 
        bold_font = (APP_FONT[0], APP_FONT[1], "bold") if isinstance(APP_FONT, tuple) and len(APP_FONT) >= 2 else APP_FONT

        # Botón de ingreso 
        btn = tk.Button(
            frm,
            text="Ingresar",
            command=self.do_login,
            font=bold_font,
            bg=COLOR_PRIMARY,
            activebackground=COLOR_PRIMARY
        )
        btn.grid(row=2, column=0, columnspan=2, pady=16, sticky="ew")

        # Atajo de teclado: presionar Enter ejecuta el login
        self.bind("<Return>", lambda e: self.do_login())

        # Cursor inicial en el campo de usuario
        self.ent_user.focus_set()

    # ----------- Lógica del login -----------
    def do_login(self):
        username = self.ent_user.get().strip()
        password = self.ent_pass.get().strip()

        # campos vacíos
        if not username or not password:
            messagebox.showwarning("Login", "Ingrese usuario y contraseña")
            return

        # Consulta SQL para buscar al usuario en la base de datos
        rows = db.query(
            "SELECT usuario_id, username, password_hash, rol, estado "
            "FROM usuario WHERE username=%s LIMIT 1", (username,)
        )

        # Si no encuentra resultados
        if not rows:
            messagebox.showerror("Login", "Usuario no encontrado")
            return

        user = rows[0]  # primer registro obtenido

        # Verifica si el usuario está activo
        if user["estado"] != "ACTIVO":
            messagebox.showerror("Login", "Usuario no está activo")
            return

        # Verifica contraseña 
        if not verify_password(password, user["password_hash"]):
            messagebox.showerror("Login", "Contraseña incorrecta")
            return

        # Si todo está correcto → llama al callback de éxito y cierra login
        self.on_success(user)
        self.destroy()

# ---------- Arranque del módulo ----------
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw() 

    # -------- abre la ventana principal --------
    def on_ok(user):
        from principal import MainWindow  
        root.destroy() 
        app = MainWindow(user) 
        app.mainloop() 

    LoginWindow(root, on_success=on_ok)
    root.mainloop()