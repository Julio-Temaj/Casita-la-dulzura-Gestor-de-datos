# ------------------------------------------------------------
#            logica/recibos_ventas_logica.py
# ------------------------------------------------------------
from typing import List, Dict, Any, Optional, Tuple
from db import db

class RecibosVentasLogica:
    """
    Maneja recibos para ventas de mostrador.
    Tablas:
      - venta(venta_id, fecha_venta, usuario_id, cliente_id, notas, total, created_at)
      - venta_detalle(venta_id, linea, producto_id, cantidad, precio_unitario, total_linea)
      - recibo_venta(recibo_venta_id, venta_id, fecha_pago, monto, referencia, created_at)
    Reglas:
      - Un solo recibo por venta (pago único).
      - monto = venta.total; si total==0, usar suma(venta_detalle.total_linea).
      - fecha_pago = NOW() (no editable).
    """

    # -------------------- Consultas base --------------------
    @staticmethod
    def listar(fecha_desde: Optional[str] = None,
               fecha_hasta: Optional[str] = None,
               limit: int = 500) -> List[Dict[str, Any]]:
        where, params = ["1=1"], []
        if fecha_desde:
            where.append("DATE(r.fecha_pago) >= %s")
            params.append(fecha_desde)
        if fecha_hasta:
            where.append("DATE(r.fecha_pago) <= %s")
            params.append(fecha_hasta)

        sql = f"""
            SELECT r.recibo_venta_id, r.venta_id, r.fecha_pago, r.monto, r.created_at
            FROM recibo_venta r
            WHERE {' AND '.join(where)}
            ORDER BY r.fecha_pago DESC, r.recibo_venta_id DESC
            LIMIT %s
        """
        params.append(limit)
        return db.query(sql, tuple(params))

    @staticmethod
    def obtener_por_id(recibo_venta_id: int) -> Optional[Dict[str, Any]]:
        rows = db.query(
            "SELECT recibo_venta_id, venta_id, fecha_pago, monto, referencia, created_at "
            "FROM recibo_venta WHERE recibo_venta_id=%s LIMIT 1",
            (recibo_venta_id,)
        )
        return rows[0] if rows else None

    # -------------------- Helpers negocio --------------------
    @staticmethod
    def venta_total_calculado(venta_id: int) -> float:
        """Retorna total confiable de la venta: usa venta.total;
           si es 0 o NULL, calcúla suma de detalle."""
        rows = db.query("SELECT total FROM venta WHERE venta_id=%s", (venta_id,))
        total = float(rows[0]["total"]) if rows else 0.0
        if total and total > 0:
            return total

        det = db.query("SELECT COALESCE(SUM(total_linea),0) AS s FROM venta_detalle WHERE venta_id=%s", (venta_id,))
        return float(det[0]["s"]) if det else 0.0

    @staticmethod
    def existe_recibo_para_venta(venta_id: int) -> bool:
        rows = db.query("SELECT 1 FROM recibo_venta WHERE venta_id=%s LIMIT 1", (venta_id,))
        return bool(rows)

    # -------------------- Crear --------------------
    @staticmethod
    def insertar_para_venta(venta_id: int) -> int:
        """Crea recibo único para la venta, usando NOW() y monto calculado."""
        if not isinstance(venta_id, int) or venta_id <= 0:
            raise ValueError("venta_id inválido.")

        if RecibosVentasLogica.existe_recibo_para_venta(venta_id):
            raise ValueError("La venta ya tiene un recibo registrado (pago único).")

        monto = RecibosVentasLogica.venta_total_calculado(venta_id)
        if monto <= 0:
            raise ValueError("El total de la venta es 0; no se puede generar recibo.")

        new_id = db.execute(
            "INSERT INTO recibo_venta (venta_id, fecha_pago, monto, referencia, created_at) "
            "VALUES (%s, NOW(), %s, %s, NOW())",
            (venta_id, monto, "")
        )
        return new_id

    # -------------------- Datos para UI --------------------
    @staticmethod
    def info_venta_para_form(venta_id: int) -> Dict[str, Any]:
        """
        Retorna {venta_id, total, tiene_recibo(bool)} para uso en formulario.
        """
        total = RecibosVentasLogica.venta_total_calculado(venta_id)
        ya = RecibosVentasLogica.existe_recibo_para_venta(venta_id)
        return {"venta_id": venta_id, "total": total, "tiene_recibo": ya}
