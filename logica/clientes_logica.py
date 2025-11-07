# ------------------------------------------------------------
#                     clientes_logica.py 
# ------------------------------------------------------------
from db import db

# Agrego "OTRO" porque la UI lo ofrece en el Combobox
TIPOS_VALIDOS = {"MOVIL", "CASA", "TRABAJO", "OTRO"}

def _estado_to_db(activo: bool) -> str:
    return "ACTIVO" if activo else "INACTIVO"

def _estado_from_db(val) -> bool:
    s = (str(val) or "").upper()
    return s == "ACTIVO"

def _tipo_to_db(tipo_str: str) -> str:
    t = (tipo_str or "").upper()
    return t if t in TIPOS_VALIDOS else "MOVIL"

def _tipo_from_db(val) -> str:
    s = (str(val) or "").upper()
    return s if s in TIPOS_VALIDOS else "MOVIL"

def _telefono_to_db(raw: str):
    if not raw:
        return None
    return (raw.strip())[:25]


class ClientesLogica:
    # -------- Listado --------
    @staticmethod
    def listar_todos(busqueda: str = "", solo_activos: bool = True):
        where, params = [], []

        if busqueda:
            like = f"%{busqueda}%"
            where.append(
                "(c.nombre LIKE %s OR c.correo LIKE %s OR c.direccion LIKE %s "
                "OR EXISTS(SELECT 1 FROM cliente_telefono t "
                "          WHERE t.cliente_id=c.cliente_id AND t.telefono LIKE %s))"
            )
            params += [like, like, like, like]

        if solo_activos:
            where.append("c.estado = %s")
            params.append("ACTIVO")

        sql = """
        SELECT
          c.cliente_id,
          c.nombre,
          c.direccion,
          c.correo,
          c.estado,
          (
            SELECT t.telefono
            FROM cliente_telefono t
            WHERE t.cliente_id = c.cliente_id
            ORDER BY t.telefono ASC
            LIMIT 1
          ) AS telefono
        FROM cliente c
        """
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY c.cliente_id DESC"

        rows = db.query(sql, params)
        for r in rows:
            r["estado"] = _estado_from_db(r.get("estado"))
        return rows

    # -------- Detalle --------
    @staticmethod
    def obtener_por_id(cliente_id: int):
        cli = db.query(
            "SELECT cliente_id, nombre, direccion, correo, estado FROM cliente WHERE cliente_id=%s",
            (cliente_id,),
        )
        if not cli:
            return None
        cli = cli[0]
        cli["estado"] = _estado_from_db(cli["estado"])

        tel = db.query(
            "SELECT telefono, tipo FROM cliente_telefono "
            "WHERE cliente_id=%s ORDER BY telefono ASC LIMIT 1",
            (cliente_id,),
        )
        if tel:
            cli["telefono"] = tel[0]["telefono"]
            cli["tipo"] = _tipo_from_db(tel[0]["tipo"])
        else:
            cli["telefono"] = ""
            cli["tipo"] = "MOVIL"

        return cli

    # -------- Insertar --------
    @staticmethod
    def insertar(data: dict) -> int:
        new_id = db.execute(
            "INSERT INTO cliente (nombre, direccion, correo, estado) VALUES (%s, %s, %s, %s)",
            (
                (data.get("nombre") or "").strip(),
                (data.get("direccion") or "").strip(),
                (data.get("correo") or "").strip(),
                _estado_to_db(bool(data.get("estado", True))),
            ),
        )

        tel = _telefono_to_db(data.get("telefono") or "")
        if tel is not None:
            db.execute(
                "INSERT INTO cliente_telefono (cliente_id, telefono, tipo) VALUES (%s, %s, %s)",
                (new_id, tel, _tipo_to_db(data.get("tipo") or "MOVIL")),
            )
        return new_id

    # -------- Actualizar --------
    @staticmethod
    def actualizar(cliente_id: int, data: dict) -> None:
        db.execute(
            "UPDATE cliente SET nombre=%s, direccion=%s, correo=%s, estado=%s WHERE cliente_id=%s",
            (
                (data.get("nombre") or "").strip(),
                (data.get("direccion") or "").strip(),
                (data.get("correo") or "").strip(),
                _estado_to_db(bool(data.get("estado", True))),
                cliente_id,
            ),
        )

        db.execute("DELETE FROM cliente_telefono WHERE cliente_id=%s", (cliente_id,))
        tel = _telefono_to_db(data.get("telefono") or "")
        if tel is not None:
            db.execute(
                "INSERT INTO cliente_telefono (cliente_id, telefono, tipo) VALUES (%s, %s, %s)",
                (cliente_id, tel, _tipo_to_db(data.get("tipo") or "MOVIL")),
            )

    # -------- Estado --------
    @staticmethod
    def cambiar_estado(cliente_id: int, activo: bool) -> None:
        db.execute("UPDATE cliente SET estado=%s WHERE cliente_id=%s", (_estado_to_db(activo), cliente_id))

    @staticmethod
    def desactivar(cliente_id: int) -> None:
        ClientesLogica.cambiar_estado(cliente_id, False)
