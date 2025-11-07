# ------------------------------------------------------------
#                     usuarios_logica.py
# ------------------------------------------------------------
from db import db

# ------ Seguridad: hashing de contraseñas (bcrypt requerido) ------
try:
    import bcrypt
except Exception as _e:
    bcrypt = None

ROLES_VALIDOS = {"GERENTE", "CAJA"}  # ADMIN no se permite crear/editar desde UI
ESTADOS_VALIDOS = {"ACTIVO", "INACTIVO", "BLOQUEADO"}


def _rol_to_db(rol: str) -> str:
    r = (str(rol) or "").upper().strip()
    return r if r in ROLES_VALIDOS else "CAJA"

def _estado_to_db(estado: str | bool) -> str:
    # Permite bool (de toggle) o string.
    if isinstance(estado, bool):
        return "ACTIVO" if estado else "INACTIVO"
    s = (str(estado) or "").upper().strip()
    return s if s in ESTADOS_VALIDOS else "ACTIVO"

def _estado_from_db(val) -> str:
    s = (str(val) or "").upper().strip()
    return s if s in ESTADOS_VALIDOS else "ACTIVO"

def _hash_password(password: str) -> str:
    if not password or len(password) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    if bcrypt is None:
        raise RuntimeError("bcrypt no está instalado. Instala con: pip install bcrypt")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

def _normalize_str(v: str, maxlen: int) -> str:
    return (v or "").strip()[:maxlen] if v else ""

def _is_protected_admin(usuario_id: int | None, username: str | None) -> bool:
    # Protección básica: evita cambiar estado/rol del admin principal
    uname = (username or "").lower().strip()
    return (usuario_id == 1) or (uname == "admin")


class UsuariosLogica:
    # -------- Listado --------
    @staticmethod
    def listar_todos(busqueda: str = "", solo_activos: bool = True):
        where, params = [], []

        if busqueda:
            like = f"%{busqueda}%"
            where.append("(u.username LIKE %s OR u.nombre_completo LIKE %s OR u.correo LIKE %s)")
            params += [like, like, like]

        if solo_activos:
            where.append("u.estado = %s")
            params.append("ACTIVO")

        sql = """
        SELECT
          u.usuario_id,
          u.username,
          u.nombre_completo,
          u.rol,
          u.correo,
          u.estado,
          u.ultimo_acceso_at
        FROM usuario u
        """
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += " ORDER BY u.usuario_id DESC"

        return db.query(sql, params)

    # -------- Detalle --------
    @staticmethod
    def obtener_por_id(usuario_id: int):
        rows = db.query(
            "SELECT usuario_id, username, nombre_completo, rol, correo, estado, ultimo_acceso_at "
            "FROM usuario WHERE usuario_id=%s",
            (usuario_id,),
        )
        return rows[0] if rows else None

    # -------- Insertar --------
    @staticmethod
    def insertar(data: dict) -> int:
        username = _normalize_str(data.get("username"), 60)
        nombre = _normalize_str(data.get("nombre_completo"), 150)
        correo = _normalize_str(data.get("correo"), 120)
        rol = _rol_to_db(data.get("rol"))
        estado = _estado_to_db(data.get("estado") if data.get("estado") in ESTADOS_VALIDOS else "ACTIVO")

        if (data.get("rol") or "").upper().strip() == "ADMIN":
            raise ValueError("No está permitido crear usuarios con rol ADMIN.")

        pwd = data.get("password") or ""
        pwd2 = data.get("password_confirm") or ""
        if pwd != pwd2:
            raise ValueError("Las contraseñas no coinciden.")
        password_hash = _hash_password(pwd)

        sql = ("INSERT INTO usuario (username, password_hash, rol, estado, nombre_completo, correo) "
               "VALUES (%s, %s, %s, %s, %s, %s)")
        try:
            new_id = db.execute(sql, (username, password_hash, rol, estado, nombre, correo))
            return new_id
        except Exception as e:
            msg = str(e)
            if "uq_usuario_username" in msg or "Duplicate" in msg and "username" in msg:
                raise ValueError("El nombre de usuario ya existe.")
            if "uq_usuario_correo" in msg or "Duplicate" in msg and "correo" in msg:
                raise ValueError("El correo ya está registrado.")
            raise

    # -------- Actualizar --------
    @staticmethod
    def actualizar(usuario_id: int, data: dict) -> None:
        # Traer username/rol actuales para proteger admin
        actual = UsuariosLogica.obtener_por_id(usuario_id)
        if not actual:
            raise ValueError("Usuario no encontrado.")

        username_actual = actual.get("username")
        if _is_protected_admin(usuario_id, username_actual):
            # Permitir editar nombre/correo, pero no rol/estado ni desactivar
            nombre = _normalize_str(data.get("nombre_completo"), 150)
            correo = _normalize_str(data.get("correo"), 120)
            db.execute(
                "UPDATE usuario SET nombre_completo=%s, correo=%s WHERE usuario_id=%s",
                (nombre, correo, usuario_id),
            )
            # Si se intenta cambiar password del admin, permitirlo (con restablecer)
            if data.get("reset_password"):
                pwd = data.get("password") or ""
                pwd2 = data.get("password_confirm") or ""
                if pwd != pwd2:
                    raise ValueError("Las contraseñas no coinciden.")
                password_hash = _hash_password(pwd)
                db.execute("UPDATE usuario SET password_hash=%s WHERE usuario_id=%s", (password_hash, usuario_id))
            return

        # Usuarios normales
        nombre = _normalize_str(data.get("nombre_completo"), 150)
        correo = _normalize_str(data.get("correo"), 120)
        rol = _rol_to_db(data.get("rol"))
        estado = _estado_to_db(data.get("estado"))

        # No aceptar ADMIN ni siquiera en edición
        if (data.get("rol") or "").upper().strip() == "ADMIN":
            rol = _rol_to_db("CAJA")

        db.execute(
            "UPDATE usuario SET nombre_completo=%s, correo=%s, rol=%s, estado=%s WHERE usuario_id=%s",
            (nombre, correo, rol, estado, usuario_id),
        )

        if data.get("reset_password"):
            pwd = data.get("password") or ""
            pwd2 = data.get("password_confirm") or ""
            if pwd != pwd2:
                raise ValueError("Las contraseñas no coinciden.")
            password_hash = _hash_password(pwd)
            db.execute("UPDATE usuario SET password_hash=%s WHERE usuario_id=%s", (password_hash, usuario_id))

    # -------- Estado (toggle ACTIVO <-> INACTIVO) --------
    @staticmethod
    def cambiar_estado(usuario_id: int, activar: bool) -> None:
        actual = UsuariosLogica.obtener_por_id(usuario_id)
        if not actual:
            raise ValueError("Usuario no encontrado.")
        if _is_protected_admin(usuario_id, actual.get("username")):
            raise ValueError("No puedes cambiar el estado del usuario administrador.")

        nuevo_estado = "ACTIVO" if activar else "INACTIVO"
        db.execute("UPDATE usuario SET estado=%s WHERE usuario_id=%s", (nuevo_estado, usuario_id))

    # -------- Bloquear / Desbloquear (solo desde formulario) --------
    @staticmethod
    def bloquear(usuario_id: int) -> None:
        actual = UsuariosLogica.obtener_por_id(usuario_id)
        if not actual:
            raise ValueError("Usuario no encontrado.")
        if _is_protected_admin(usuario_id, actual.get("username")):
            raise ValueError("No puedes bloquear al usuario administrador.")
        db.execute("UPDATE usuario SET estado='BLOQUEADO' WHERE usuario_id=%s", (usuario_id,))

    @staticmethod
    def desbloquear(usuario_id: int) -> None:
        actual = UsuariosLogica.obtener_por_id(usuario_id)
        if not actual:
            raise ValueError("Usuario no encontrado.")
        if _is_protected_admin(usuario_id, actual.get("username")):
            raise ValueError("No puedes desbloquear al usuario administrador (usa contraseña).")
        db.execute("UPDATE usuario SET estado='ACTIVO' WHERE usuario_id=%s", (usuario_id,))
