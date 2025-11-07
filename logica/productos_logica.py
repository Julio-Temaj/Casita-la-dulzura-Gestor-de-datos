# ------------------------------------------------------------
#                   productos_logica.py  
# ------------------------------------------------------------
from db import db

class ProductosLogica:
    """
    Tabla: producto
    Campos reales: producto_id, nombre, sabor, precio_unitario, stock, peso,
                   lote, fecha_produccion, fecha_caducidad, activo
    La capa lógica expone llaves 'precio' y 'estado' via alias para que
    la UI no cambie.
    """

    # ----------- Listar / Buscar -----------
    @staticmethod
    def listar(busqueda: str = "", solo_activos: bool = False):
        where, params = [], []

        if busqueda:
            like = f"%{busqueda.strip()}%"
            where.append(
                "(p.nombre LIKE %s OR p.sabor LIKE %s OR p.lote LIKE %s OR CAST(p.producto_id AS CHAR) LIKE %s)"
            )
            params += [like, like, like, like]

        if solo_activos:
            where.append("p.activo = 1")

        sql = f"""
        SELECT
          p.producto_id,
          p.nombre,
          p.sabor,
          p.precio_unitario AS precio,   -- alias para la UI
          p.stock,
          p.activo AS estado              -- alias para la UI
        FROM producto p
        {"WHERE " + " AND ".join(where) if where else ""}
        ORDER BY p.producto_id DESC
        """
        return db.query(sql, tuple(params))

    # ----------- Crear -----------
    @staticmethod
    def crear(data: dict) -> int:
        nombre = (data.get("nombre") or "").strip()
        sabor = (data.get("sabor") or "").strip()
        precio = data.get("precio", 0) or 0
        stock = data.get("stock", 0) or 0
        peso = data.get("peso", None)
        lote = (data.get("lote") or "").strip() or None
        fprod = data.get("fecha_produccion") or None
        fcad  = data.get("fecha_caducidad") or None
        activo = 1 if data.get("estado", 1) in (1, True, "1", "true", "True") else 0

        if not nombre:
            raise ValueError("El nombre es obligatorio")
        if float(precio) < 0:
            raise ValueError("El precio no puede ser negativo")
        if int(stock) < 0:
            raise ValueError("El stock no puede ser negativo")

        new_id = db.execute(
            """
            INSERT INTO producto
              (nombre, sabor, precio_unitario, stock, peso,
               lote, fecha_produccion, fecha_caducidad, activo)
            VALUES
              (%s, %s, %s, %s, %s,
               %s, %s, %s, %s)
            """,
            (
                nombre, sabor, float(precio), int(stock), peso,
                lote, fprod, fcad, int(activo)
            ),
        )
        return new_id

    # ----------- Obtener -----------
    @staticmethod
    def obtener(producto_id: int):
        rows = db.query(
            """
            SELECT
              p.producto_id,
              p.nombre,
              p.sabor,
              p.precio_unitario AS precio,
              p.stock,
              p.peso,
              p.lote,
              p.fecha_produccion,
              p.fecha_caducidad,
              p.activo AS estado
            FROM producto p
            WHERE p.producto_id=%s
            """,
            (int(producto_id),),
        )
        return rows[0] if rows else None

    # ----------- Actualizar -----------
    @staticmethod
    def actualizar(producto_id: int, data: dict):
        nombre = (data.get("nombre") or "").strip()
        sabor = (data.get("sabor") or "").strip()
        precio = data.get("precio", 0) or 0
        stock = data.get("stock", 0) or 0
        peso = data.get("peso", None)
        lote = (data.get("lote") or "").strip() or None
        fprod = data.get("fecha_produccion") or None
        fcad  = data.get("fecha_caducidad") or None
        activo = 1 if data.get("estado", 1) in (1, True, "1", "true", "True") else 0

        if not nombre:
            raise ValueError("El nombre es obligatorio")
        if float(precio) < 0:
            raise ValueError("El precio no puede ser negativo")
        if int(stock) < 0:
            raise ValueError("El stock no puede ser negativo")

        db.execute(
            """
            UPDATE producto
               SET nombre=%s,
                   sabor=%s,
                   precio_unitario=%s,
                   stock=%s,
                   peso=%s,
                   lote=%s,
                   fecha_produccion=%s,
                   fecha_caducidad=%s,
                   activo=%s
             WHERE producto_id=%s
            """,
            (
                nombre, sabor, float(precio), int(stock),
                peso, lote, fprod, fcad, int(activo),
                int(producto_id),
            ),
        )

    # ----------- Cambiar estado desde la lista -----------
    @staticmethod
    def cambiar_estado(producto_id: int, activo: bool):
        db.execute(
            "UPDATE producto SET activo=%s WHERE producto_id=%s",
            (1 if activo else 0, int(producto_id))
        )
