# ------------------------------------------------------------
#            logica/recibos_pedidos_logica.py
# ------------------------------------------------------------
from typing import List, Dict, Any, Optional
from db import db

class RecibosPedidosLogica:
    """
    Recibos para PEDIDOS con regla: solo 2 pagos (ANTICIPO y ENTREGA).
    Tablas:
      - pedido(pedido_id, total_pedido, anticipo, ...)
      - recibo(recibo_id, pedido_id, usuario_id, fecha_pago, monto, referencia, created_at)
    """

    # -------------------- Listado --------------------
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
            SELECT r.recibo_id, r.pedido_id, r.usuario_id, r.fecha_pago, r.monto, r.referencia, r.created_at
            FROM recibo r
            WHERE {' AND '.join(where)}
            ORDER BY r.fecha_pago DESC, r.recibo_id DESC
            LIMIT %s
        """
        params.append(limit)
        return db.query(sql, tuple(params))

    @staticmethod
    def obtener_por_id(recibo_id: int) -> Optional[Dict[str, Any]]:
        rows = db.query(
            "SELECT recibo_id, pedido_id, usuario_id, fecha_pago, monto, referencia, created_at "
            "FROM recibo WHERE recibo_id=%s LIMIT 1",
            (recibo_id,)
        )
        return rows[0] if rows else None

    # -------------------- Totales / Estado del pedido --------------------
    @staticmethod
    def totales_pedido(pedido_id: int) -> Dict[str, float]:
        """
        Retorna {'total':..., 'anticipo':..., 'saldo':...} usando solo la tabla pedido.
        (En tu flujo, 'cobrar_entrega' actualiza pedido.anticipo y deja saldo=0.)
        """
        rows = db.query(
            "SELECT COALESCE(total_pedido,0) AS total, COALESCE(anticipo,0) AS anticipo "
            "FROM pedido WHERE pedido_id=%s",
            (pedido_id,)
        )
        if not rows:
            raise ValueError("Pedido no existe.")
        total = float(rows[0]["total"])
        anticipo = float(rows[0]["anticipo"])
        saldo = max(total - anticipo, 0.0)
        return {"total": total, "anticipo": anticipo, "saldo": saldo}

    # -------------------- Helpers de recibos existentes --------------------
    @staticmethod
    def recibos_de_pedido(pedido_id: int) -> List[Dict[str, Any]]:
        return db.query(
            "SELECT recibo_id, monto, referencia FROM recibo WHERE pedido_id=%s ORDER BY recibo_id ASC",
            (pedido_id,)
        )

    @staticmethod
    def hay_recibo_anticipo(pedido_id: int) -> bool:
        rows = db.query(
            "SELECT 1 FROM recibo WHERE pedido_id=%s AND UPPER(COALESCE(referencia,''))='ANTICIPO' LIMIT 1",
            (pedido_id,)
        )
        if rows:
            return True
        # compatibilidad: si no hay referencia, el primer recibo cuenta como anticipo
        rows = db.query("SELECT MIN(recibo_id) AS mid FROM recibo WHERE pedido_id=%s", (pedido_id,))
        return bool(rows and rows[0]["mid"])

    @staticmethod
    def monto_anticipo_registrado(pedido_id: int) -> float:
        """Suma de montos etiquetados 'ANTICIPO'. Si no hay etiqueta, toma el primer recibo."""
        rows = db.query(
            "SELECT COALESCE(SUM(monto),0) AS s FROM recibo "
            "WHERE pedido_id=%s AND UPPER(COALESCE(referencia,''))='ANTICIPO'",
            (pedido_id,)
        )
        s = float(rows[0]["s"]) if rows else 0.0
        if s > 0:
            return s
        # fallback: primer recibo
        rows = db.query(
            "SELECT monto FROM recibo WHERE pedido_id=%s ORDER BY recibo_id ASC LIMIT 1",
            (pedido_id,)
        )
        return float(rows[0]["monto"]) if rows else 0.0

    # -------------------- Crear recibo según regla (ANTICIPO / ENTREGA) --------------------
    @staticmethod
    def proximo_tipo_y_monto(pedido_id: int) -> Dict[str, Any]:
        """
        Determina qué recibo corresponde crear y con qué monto:
          - Si no existe recibo -> ANTICIPO por 'pedido.anticipo' (>0).
          - Si ya existe anticipo -> ENTREGA por (total - anticipo_registrado).
        """
        tot = RecibosPedidosLogica.totales_pedido(pedido_id)  # usa la tabla pedido
        tiene_anticipo = RecibosPedidosLogica.hay_recibo_anticipo(pedido_id)

        if not tiene_anticipo:
            monto = float(tot["anticipo"])
            if monto <= 0:
                raise ValueError("El pedido no tiene anticipo para registrar.")
            return {
                "tipo": "ANTICIPO", "monto": monto,
                "total": tot["total"], "anticipo": tot["anticipo"],
                "saldo": max(tot["total"] - monto, 0.0)
            }

        # ENTREGA
        anti_reg = RecibosPedidosLogica.monto_anticipo_registrado(pedido_id)
        monto = max(tot["total"] - anti_reg, 0.0)
        if monto <= 0:
            raise ValueError("No hay saldo para registrar como ENTREGA.")
        return {
            "tipo": "ENTREGA", "monto": monto,
            "total": tot["total"], "anticipo": anti_reg, "saldo": 0.0
        }

    @staticmethod
    def insertar_para_pedido(pedido_id: int, usuario_id: int) -> Dict[str, Any]:
        """
        Inserta el recibo correcto según el estado:
          - ANTICIPO: monto = pedido.anticipo
          - ENTREGA : monto = total_pedido - anticipo_registrado
        Guarda referencia ('ANTICIPO' / 'ENTREGA') y retorna info para ticket.
        """
        if not isinstance(pedido_id, int) or pedido_id <= 0:
            raise ValueError("pedido_id inválido.")
        if not isinstance(usuario_id, int) or usuario_id <= 0:
            raise ValueError("usuario_id inválido.")

        info = RecibosPedidosLogica.proximo_tipo_y_monto(pedido_id)
        new_id = db.execute(
            "INSERT INTO recibo (pedido_id, usuario_id, fecha_pago, monto, referencia, created_at) "
            "VALUES (%s, %s, NOW(), %s, %s, NOW())",
            (pedido_id, usuario_id, float(info["monto"]), info["tipo"])
        )
        # Devuelve datos útiles para imprimir
        return {
            "recibo_id": new_id,
            "pedido_id": pedido_id,
            "tipo": info["tipo"],
            "total": float(info["total"]),
            "anticipo": float(info["anticipo"]),
            "monto": float(info["monto"]),
            "saldo": float(info["saldo"]),
        }

    # -------------------- Clasificación de un recibo existente --------------------
    @staticmethod
    def tipo_recibo(recibo_id: int) -> str:
        """Devuelve 'ANTICIPO' o 'ENTREGA' en base a referencia; fallback por orden."""
        r = db.query("SELECT pedido_id, referencia FROM recibo WHERE recibo_id=%s", (recibo_id,))
        if not r:
            raise ValueError("Recibo no encontrado.")
        ref = (r[0]["referencia"] or "").upper()
        if ref in ("ANTICIPO", "ENTREGA"):
            return ref
        # fallback por orden
        pedido_id = int(r[0]["pedido_id"])
        primero = db.query("SELECT MIN(recibo_id) AS mid FROM recibo WHERE pedido_id=%s", (pedido_id,))
        return "ANTICIPO" if primero and int(primero[0]["mid"]) == int(recibo_id) else "ENTREGA"
