# -----------------------------------------------
#                Configuraciones
# -----------------------------------------------

import os 

'''DB_CONFIG = {
    # Dirección del servidor donde está la base de datos 
    "host": os.getenv("DB_HOST", "localhost"),

    # Puerto de conexión 
    "port": int(os.getenv("DB_PORT", "3306")),

    # Usuario de la base de datos 
    "user": os.getenv("DB_USER", "root"),

    # Contraseña del usuario 
    "password": os.getenv("DB_PASSWORD", "root"),

    # Nombre de la base de datos 
    "database": os.getenv("DB_NAME", "pasteleria_la_dulsura"),
}'''



DB_CONFIG = {
    # Dirección IP del servidor MySQL remoto
    "host": "10.206.143.43",

    # Puerto de conexión
    "port": 3306,

    # Usuario remoto con permisos
    "user": "usuario",

    # Contraseña del usuario remoto
    "password": "Contrasenia123",

    # Nombre de la base de datos
    "database": "pasteleria_la_dulsura",
}


# ----- TITULO GENERAL -----
APP_TITLE = "La Casita De La Dulsura"

# ----- CONFIGURACIÓN VISUAL -----
APP_WIDTH = 550
APP_HEIGHT = 350

# ----- Colores -----
COLOR_PRIMARY = "#F2EDB1"  # Principal
APP_BG = "#f5f4f4"             
APP_FONT = ("Segoe UI", 11)      

# ----- FUNCIÓN PARA CENTRAR VENTANAS -----
def center_window(window, width=APP_WIDTH, height=APP_HEIGHT):
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()
    x = (screen_w // 2) - (width // 2)
    y = (screen_h // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")
