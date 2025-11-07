# -----------------------------------------------
#                     db
# -----------------------------------------------

import mysql.connector              
from mysql.connector import pooling  
from config import DB_CONFIG        

#----- Clase que administra la conexión -----
class Database:
    def __init__(self, pool_name="pasteleria_pool", pool_size=5):
        self.pool = pooling.MySQLConnectionPool(
            pool_name=pool_name,
            pool_size=pool_size,
            **DB_CONFIG
        )
    def get_conn(self):
        return self.pool.get_connection()

    # ----- consultas -----
    def query(self, sql, params=None):
        conn = self.get_conn()  
        try:
            cur = conn.cursor(dictionary=True)  
            cur.execute(sql, params or ())       # Ejecuta la consulta SQL con los parámetros
            rows = cur.fetchall()                # Recupera todas las filas del resultado
            cur.close()                          
            return rows                         
        finally:
            conn.close()                        

    # ----- sentencias -----
    def execute(self, sql, params=None, many=False):
        conn = self.get_conn()  
        try:
            cur = conn.cursor()  
            if many and isinstance(params, list):
                cur.executemany(sql, params)
            else:
                cur.execute(sql, params or ())
            conn.commit()               # Guarda los cambios en la base de datos
            last_id = cur.lastrowid     # ID del último registro insertado
            cur.close()                
            return last_id              # ID del último registro afectado
        finally:
            conn.close()                

db = Database()

