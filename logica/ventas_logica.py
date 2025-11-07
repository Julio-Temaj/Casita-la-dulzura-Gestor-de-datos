# ------------------------------------------------------------
#                     ventas_logica.py
# ------------------------------------------------------------
from typing import List, Dict, Optional
from db import db

def _clean_str(s):
    return (s or "").strip()

def _to_int_or_none(v):
    try:
        if v is None or v == "":
            return None
        return int(v)
    except Exception:
        return None

def _to_float(v, default=0.0) -> float:
    try:
        if v is None or v == "":
            return float(default)
        return float(v)
    except Exception:
        return float(default)


class VentasLogica:
    # ========== LISTADO ==========
    @staticmethod
    def listar(busqueda: str = "", solo_con_cliente: bool = False, limite: int = 200) -> List[Dict]:
        where, params = [], []

        sql = """
        SELECT
            v.venta_id,
            v.fecha_venta,
            v.usuario_id,
            u.username      AS usuario,
            v.cliente_id,
            c.nombre        AS cliente,
            v.notas,
            COALESCE(v.total, vt.total_lineas, 0.00) AS total
        FROM venta v
        LEFT JOIN vw_venta_totales vt ON vt.venta_id = v.venta_id
        LEFT JOIN cliente c ON c.cliente_id = v.cliente_id
        LEFT JOIN usuario u ON u.usuario_id = v.usuario_id
        """

        if solo_con_cliente:
            where.append("v.cliente_id IS NOT NULL")

        b = _clean_str(busqueda)
        if b:
            as_int = _to_int_or_none(b)
            if as_int is not None:
                where.append("(v.venta_id = %s OR c.nombre LIKE %s OR v.notas LIKE %s)")
                like = f"%{b}%"
                params += [as_int, like, like]
            else:
                where.append("(c.nombre LIKE %s OR v.notas LIKE %s)")
                like = f"%{b}%"
                params += [like, like]

        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY v.venta_id DESC"
        if limite and limite > 0:
            sql += f" LIMIT {int(limite)}"

        return db.query(sql, params) or []

    # ========== OBTENER ==========
    @staticmethod
    def obtener_venta(venta_id: int) -> Optional[Dict]:
        cab = db.query(
            """
            SELECT
                v.venta_id, v.fecha_venta, v.usuario_id, v.cliente_id, v.notas,
                COALESCE(v.total, vt.total_lineas, 0.00) AS total
            FROM venta v
            LEFT JOIN vw_venta_totales vt ON vt.venta_id = v.venta_id
            WHERE v.venta_id = %s
            """,
            (venta_id,),
        )
        if not cab:
            return None
        cab = cab[0]

        det = db.query(
            """
            SELECT
                d.venta_id, d.linea, d.producto_id,
                p.nombre AS producto_nombre,
                d.cantidad, d.precio_unitario, d.total_linea
            FROM venta_detalle d
            JOIN producto p ON p.producto_id = d.producto_id
            WHERE d.venta_id = %s
            ORDER BY d.linea ASC
            """,
            (venta_id,),
        ) or []

        cab["detalle"] = det
        return cab

    # ========== INSERTAR ==========
    @staticmethod
    def insertar(cabecera: Dict, lineas: List[Dict]) -> int:
        usuario_id = _to_int_or_none(cabecera.get("usuario_id"))
        cliente_id = _to_int_or_none(cabecera.get("cliente_id"))
        notas = _clean_str(cabecera.get("notas"))

        if not usuario_id:
            raise ValueError("usuario_id es obligatorio.")
        if not lineas:
            raise ValueError("La venta debe tener al menos una línea.")

        new_id = db.execute(
            "INSERT INTO venta (usuario_id, cliente_id, notas, total) VALUES (%s, %s, %s, NULL)",
            (usuario_id, cliente_id, notas),
        )

        linea_num = 1
        for ln in lineas:
            pid = _to_int_or_none(ln.get("producto_id"))
            cant = _to_int_or_none(ln.get("cantidad"))
            punit = _to_float(ln.get("precio_unitario"), default=0.0)
            if not pid:
                raise ValueError("Cada línea requiere producto_id.")
            if not cant or cant <= 0:
                raise ValueError("La cantidad debe ser mayor que 0.")
            if punit < 0:
                raise ValueError("El precio unitario no puede ser negativo.")

            db.execute(
                "INSERT INTO venta_detalle (venta_id, linea, producto_id, cantidad, precio_unitario) "
                "VALUES (%s, %s, %s, %s, %s)",
                (new_id, linea_num, pid, cant, punit),
            )
            linea_num += 1

        VentasLogica.recalcular_total(new_id)
        return new_id

    # ========== ACTUALIZAR ==========
    @staticmethod
    def actualizar(venta_id: int, cabecera: Dict, lineas: List[Dict]) -> None:
        usuario_id = _to_int_or_none(cabecera.get("usuario_id"))
        cliente_id = _to_int_or_none(cabecera.get("cliente_id"))
        notas = _clean_str(cabecera.get("notas"))

        if not usuario_id:
            raise ValueError("usuario_id es obligatorio.")
        if not lineas:
            raise ValueError("La venta debe tener al menos una línea.")

        db.execute(
            "UPDATE venta SET usuario_id=%s, cliente_id=%s, notas=%s WHERE venta_id=%s",
            (usuario_id, cliente_id, notas, venta_id),
        )

        db.execute("DELETE FROM venta_detalle WHERE venta_id=%s", (venta_id,))
        linea_num = 1
        for ln in lineas:
            pid = _to_int_or_none(ln.get("producto_id"))
            cant = _to_int_or_none(ln.get("cantidad"))
            punit = _to_float(ln.get("precio_unitario"), default=0.0)
            if not pid:
                raise ValueError("Cada línea requiere producto_id.")
            if not cant or cant <= 0:
                raise ValueError("La cantidad debe ser mayor que 0.")
            if punit < 0:
                raise ValueError("El precio unitario no puede ser negativo.")

            db.execute(
                "INSERT INTO venta_detalle (venta_id, linea, producto_id, cantidad, precio_unitario) "
                "VALUES (%s, %s, %s, %s, %s)",
                (venta_id, linea_num, pid, cant, punit),
            )
            linea_num += 1

        VentasLogica.recalcular_total(venta_id)

    # ========== TOTAL ==========
    @staticmethod
    def obtener_total(venta_id: int) -> float:
        row = db.query(
            """
            SELECT COALESCE(v.total, vt.total_lineas, 0.00) AS total
            FROM venta v
            LEFT JOIN vw_venta_totales vt ON vt.venta_id = v.venta_id
            WHERE v.venta_id=%s
            """,
            (venta_id,),
        )
        if not row:
            return 0.0
        return float(row[0]["total"] or 0.0)

    @staticmethod
    def recalcular_total(venta_id: int) -> None:
        row = db.query(
            "SELECT SUM(total_linea) AS tot FROM venta_detalle WHERE venta_id=%s",
            (venta_id,),
        )
        tot = float((row[0]["tot"] if row and row[0]["tot"] is not None else 0.0))
        db.execute("UPDATE venta SET total=%s WHERE venta_id=%s", (tot, venta_id))

    # ========== RECIBO_VENTA (pago único EFECTIVO) ==========
    @staticmethod
    def tiene_recibo(venta_id: int) -> bool:
        row = db.query("SELECT 1 FROM recibo_venta WHERE venta_id=%s", (venta_id,))
        return bool(row)

    @staticmethod
    def crear_recibo_total(venta_id: int, referencia: str = "EFECTIVO") -> int:
        if VentasLogica.tiene_recibo(venta_id):
            raise ValueError("La venta ya tiene recibo registrado.")
        total = VentasLogica.obtener_total(venta_id)
        if total <= 0:
            raise ValueError("El total de la venta es 0. No se puede generar recibo.")
        new_id = db.execute(
            "INSERT INTO recibo_venta (venta_id, monto, referencia) VALUES (%s, %s, %s)",
            (venta_id, total, referencia),
        )
        return new_id

    # ========== Productos ==========
    @staticmethod
    def buscar_productos(texto: str, solo_activos: bool = True, limite: int = 50) -> List[Dict]:
        """
        Busca productos por nombre (y opcionalmente sabor).
        """
        texto = _clean_str(texto)
        where = []
        params = []

        if texto:
            like = f"%{texto}%"
            where.append("(p.nombre LIKE %s OR p.sabor LIKE %s)")
            params += [like, like]

        if solo_activos:
            where.append("p.activo = TRUE")

        sql = """
        SELECT p.producto_id, p.nombre, p.sabor, p.precio_unitario, p.stock, p.activo
        FROM producto p
        """
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY p.nombre ASC"
        if limite and limite > 0:
            sql += f" LIMIT {int(limite)}"

        return db.query(sql, params) or []

    @staticmethod
    def obtener_producto_basico(producto_id: int) -> Optional[Dict]:
        row = db.query(
            "SELECT producto_id, nombre, precio_unitario, activo FROM producto WHERE producto_id=%s",
            (producto_id,),
        )
        return row[0] if row else None
