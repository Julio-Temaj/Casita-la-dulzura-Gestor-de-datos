# ------------------------------------------------------------
#                   pedidos_logica.py
# ------------------------------------------------------------
from db import db

class PedidosLogica:
    """
    Reglas/lógica de negocio para pedidos.
    Usa tablas: pedido y cliente.
    """

    # ----------- Listar / Buscar -----------
    @staticmethod
    def listar(busqueda: str = "", solo_abiertos: bool = False):
        """
        Lista pedidos. Si 'busqueda' trae texto, filtra por cliente, descripción o ID.
        Si 'solo_abiertos' es True, muestra únicamente LISTO.
        """
        where, params = [], []

        if busqueda:
            like = f"%{busqueda.strip()}%"
            where.append(
                "(c.nombre LIKE %s OR p.descripcion LIKE %s OR CAST(p.pedido_id AS CHAR) LIKE %s)"
            )
            params += [like, like, like]

        if solo_abiertos:
            where.append("p.estado_pedido IN ('LISTO')")

        sql = f"""
        SELECT
          p.pedido_id,
          DATE(p.fecha_pedido)         AS fecha_pedido,
          c.nombre                     AS cliente,
          p.descripcion,
          p.fecha_entrega,
          p.total_pedido,
          p.anticipo,
          CASE
            WHEN p.total_pedido IS NULL THEN NULL
            ELSE COALESCE(p.total_pedido,0) - COALESCE(p.anticipo,0)
          END                          AS saldo,
          p.estado_pedido,
          p.estado_pago
        FROM pedido p
        JOIN cliente c ON c.cliente_id = p.cliente_id
        {"WHERE " + " AND ".join(where) if where else ""}
        ORDER BY p.pedido_id DESC
        """
        return db.query(sql, tuple(params))

    # ----------- Crear -----------
    @staticmethod
    def crear(data: dict, recibido_por: int) -> int:
        """
        Campos:
          - cliente_id (int, obligatorio)
          - descripcion (str)
          - fecha_entrega (YYYY-MM-DD)
          - total_pedido (decimal|None)
          - anticipo (decimal, 0 por defecto)
        """
        cliente_id    = int(data.get("cliente_id"))
        descripcion   = (data.get("descripcion") or "").strip()
        fecha_entrega = data.get("fecha_entrega") or None
        total         = data.get("total_pedido", None)
        anticipo      = data.get("anticipo", 0) or 0

        if not cliente_id:
            raise ValueError("Debe seleccionar un cliente")
        if total is not None and float(total) < 0:
            raise ValueError("El total no puede ser negativo")
        if float(anticipo) < 0:
            raise ValueError("El anticipo no puede ser negativo")

        new_id = db.execute(
            """
            INSERT INTO pedido
              (cliente_id, descripcion, fecha_entrega, total_pedido, anticipo, recibido_por)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (cliente_id, descripcion, fecha_entrega, total, anticipo, int(recibido_por)),
        )
        return new_id

    # ----------- Obtener -----------
    @staticmethod
    def obtener(pedido_id: int):
        rows = db.query(
            """
            SELECT p.*, c.nombre AS cliente
            FROM pedido p
            JOIN cliente c ON c.cliente_id = p.cliente_id
            WHERE p.pedido_id=%s
            """,
            (int(pedido_id),),
        )
        return rows[0] if rows else None

    # ----------- Actualizar -----------
    @staticmethod
    def actualizar(pedido_id: int, data: dict):
        descripcion   = (data.get("descripcion") or "").strip()
        fecha_entrega = data.get("fecha_entrega") or None
        total         = data.get("total_pedido", None)
        anticipo      = data.get("anticipo", 0) or 0

        if total is not None and float(total) < 0:
            raise ValueError("El total no puede ser negativo")
        if float(anticipo) < 0:
            raise ValueError("El anticipo no puede ser negativo")

        db.execute(
            """
            UPDATE pedido
               SET descripcion=%s,
                   fecha_entrega=%s,
                   total_pedido=%s,
                   anticipo=%s
             WHERE pedido_id=%s
            """,
            (descripcion, fecha_entrega, total, anticipo, int(pedido_id)),
        )

    # ----------- Registrar pago de entrega -----------
    @staticmethod
    def registrar_pago_entrega(pedido_id: int, monto: float):
        row = db.query(
            "SELECT total_pedido, anticipo FROM pedido WHERE pedido_id=%s",
            (int(pedido_id),)
        )
        if not row:
            raise ValueError("Pedido no encontrado")

        total = float(row[0]["total_pedido"] or 0)
        anti  = float(row[0]["anticipo"] or 0)
        monto = float(monto or 0)

        if monto <= 0:
            raise ValueError("El monto debe ser mayor a 0")
        if total <= 0:
            raise ValueError("El pedido no tiene total definido")
        if anti >= total:
            raise ValueError("El pedido ya está pagado")
        if anti + monto > total + 1e-6:
            raise ValueError("El pago excede el total del pedido")

        nuevo_anticipo = anti + monto
        nuevo_estado_pago = "PAGADO" if abs(nuevo_anticipo - total) < 0.005 else "PARCIAL"

        db.execute(
            "UPDATE pedido SET anticipo=%s, estado_pago=%s WHERE pedido_id=%s",
            (nuevo_anticipo, nuevo_estado_pago, int(pedido_id))
        )

    # ----------- Estados -----------
    @staticmethod
    def cambiar_estado_pedido(pedido_id: int, nuevo_estado: str):
        nuevo_estado = (nuevo_estado or "").upper()
        if nuevo_estado not in ("LISTO", "ENTREGADO", "CANCELADO"):
            raise ValueError("Estado de pedido inválido")
        db.execute("UPDATE pedido SET estado_pedido=%s WHERE pedido_id=%s", (nuevo_estado, int(pedido_id)))

    @staticmethod
    def cambiar_estado_pago(pedido_id: int, nuevo_estado: str):
        nuevo_estado = (nuevo_estado or "").upper()
        if nuevo_estado not in ("PENDIENTE", "PARCIAL", "PAGADO"):
            raise ValueError("Estado de pago inválido")
        db.execute("UPDATE pedido SET estado_pago=%s WHERE pedido_id=%s", (nuevo_estado, int(pedido_id)))
