
-- Proyecto: Pasteleria La Dulsura (Modelo Relacional Simplificado)
-- Motor: MySQL 8+ (recomendado). Si usas MariaDB antiguo, los CHECK pueden ignorarse.
-- Nota: El nombre del esquema evita espacios: 'pasteleria_la_dulsura'

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- Crear y seleccionar esquema
CREATE DATABASE IF NOT EXISTS pasteleria_la_dulsura
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;
USE pasteleria_la_dulsura;

-- Drops en orden seguro (opcional para rehacer)
DROP VIEW IF EXISTS vw_pedido_pagos;
DROP VIEW IF EXISTS vw_pedido_saldo;
DROP VIEW IF EXISTS vw_venta_totales;
DROP TABLE IF EXISTS venta_detalle;
DROP TABLE IF EXISTS venta;
DROP TABLE IF EXISTS recibo;
DROP TABLE IF EXISTS pedido;
DROP TABLE IF EXISTS producto;
DROP TABLE IF EXISTS cliente_telefono;
DROP TABLE IF EXISTS cliente;
DROP TABLE IF EXISTS usuario;

SET FOREIGN_KEY_CHECKS = 1;

-- ===============================
-- 1) USUARIO (rol como atributo)
-- ===============================
CREATE TABLE usuario (
  usuario_id       INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  username         VARCHAR(60)  NOT NULL,
  password_hash    VARCHAR(255) NOT NULL,
  rol              ENUM('ADMIN','GERENTE','CAJA') NOT NULL DEFAULT 'CAJA',
  estado           ENUM('ACTIVO','BLOQUEADO','INACTIVO') NOT NULL DEFAULT 'ACTIVO',
  nombre_completo  VARCHAR(150) NULL,
  correo           VARCHAR(120) NULL,
  ultimo_acceso_at DATETIME NULL,
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT uq_usuario_username UNIQUE (username),
  CONSTRAINT uq_usuario_correo   UNIQUE (correo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ===============================
-- 2) CLIENTE + telefonos múltiples
-- ===============================
CREATE TABLE cliente (
  cliente_id       INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  nombre           VARCHAR(150) NOT NULL,
  direccion        VARCHAR(250) NULL,
  correo           VARCHAR(120) NULL,
  estado           ENUM('ACTIVO','INACTIVO') NOT NULL DEFAULT 'ACTIVO',
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT uq_cliente_correo UNIQUE (correo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE cliente_telefono (
  cliente_id   INT UNSIGNED NOT NULL,
  telefono     VARCHAR(25)  NOT NULL,
  tipo         ENUM('MOVIL','CASA','TRABAJO','OTRO') DEFAULT 'MOVIL',
  es_principal BOOLEAN NOT NULL DEFAULT FALSE,
  PRIMARY KEY (cliente_id, telefono),
  CONSTRAINT fk_clitel_cliente
    FOREIGN KEY (cliente_id) REFERENCES cliente(cliente_id)
    ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ===============================
-- 3) PRODUCTO
-- ===============================
CREATE TABLE producto (
  producto_id      INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  nombre           VARCHAR(150) NOT NULL,
  sabor            VARCHAR(80)  NULL,
  precio_unitario  DECIMAL(10,2) NOT NULL,
  stock            INT NOT NULL DEFAULT 0,
  peso             DECIMAL(10,3) NULL, -- kg (opcional)
  lote             VARCHAR(40)   NULL, -- opcional
  fecha_produccion DATE NULL,          -- opcional
  fecha_caducidad  DATE NULL,          -- opcional
  activo           BOOLEAN NOT NULL DEFAULT TRUE,
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT ck_producto_precio CHECK (precio_unitario >= 0),
  CONSTRAINT ck_producto_stock  CHECK (stock >= 0),
  CONSTRAINT ck_producto_fechas CHECK (
    fecha_caducidad IS NULL OR fecha_produccion IS NULL OR fecha_caducidad >= fecha_produccion
  )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ===============================
-- 4) PEDIDO (sin detalle de productos)
-- ===============================
CREATE TABLE pedido (
  pedido_id        INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  cliente_id       INT UNSIGNED NOT NULL,
  fecha_pedido     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  color            VARCHAR(60)  NULL,
  leyenda          VARCHAR(200) NULL,
  especificaciones TEXT NULL,
  descripcion      TEXT NULL,
  fecha_entrega    DATE NULL,
  hora_entrega     TIME NULL,
  notas            TEXT NULL,
  anticipo         DECIMAL(12,2) NOT NULL DEFAULT 0.00,
  -- Estados segun tu requerimiento
  estado_pedido    ENUM('LISTO','ENTREGADO','CANCELADO') NOT NULL DEFAULT 'LISTO',
  estado_pago      ENUM('PENDIENTE','PARCIAL','PAGADO')  NOT NULL DEFAULT 'PENDIENTE',
  -- Opcional: total_pedido para poder calcular saldo si lo deseas persistir
  total_pedido     DECIMAL(12,2) NULL,
  recibido_por     INT UNSIGNED NOT NULL, -- FK usuario
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_pedido_cliente
    FOREIGN KEY (cliente_id) REFERENCES cliente(cliente_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_pedido_usuario
    FOREIGN KEY (recibido_por) REFERENCES usuario(usuario_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_pedido_anticipo CHECK (anticipo >= 0),
  CONSTRAINT ck_pedido_fechas   CHECK (fecha_entrega IS NULL OR fecha_entrega >= DATE(fecha_pedido)),
  CONSTRAINT ck_pedido_total    CHECK (total_pedido IS NULL OR total_pedido >= 0),
  CONSTRAINT ck_pedido_anticipo_total CHECK (
    total_pedido IS NULL OR anticipo <= total_pedido
  )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ===============================
-- 5) RECIBO (pagos/abonos en efectivo)
-- ===============================
CREATE TABLE recibo (
  recibo_id    INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  pedido_id    INT UNSIGNED NOT NULL,
  usuario_id   INT UNSIGNED NOT NULL,
  fecha_pago   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  monto        DECIMAL(12,2) NOT NULL,
  referencia   VARCHAR(80) NULL,
  created_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_recibo_pedido
    FOREIGN KEY (pedido_id) REFERENCES pedido(pedido_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_recibo_usuario
    FOREIGN KEY (usuario_id) REFERENCES usuario(usuario_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_recibo_monto CHECK (monto > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ===============================
-- 6) VENTA (multi-producto via detalle)
-- ===============================
CREATE TABLE venta (
  venta_id     INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  fecha_venta  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  usuario_id   INT UNSIGNED NOT NULL,
  cliente_id   INT UNSIGNED NULL, -- opcional
  notas        VARCHAR(250) NULL,
  total        DECIMAL(12,2) NULL, -- opcional si prefieres calcular por vista
  created_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_venta_usuario
    FOREIGN KEY (usuario_id) REFERENCES usuario(usuario_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_venta_cliente
    FOREIGN KEY (cliente_id) REFERENCES cliente(cliente_id)
    ON UPDATE CASCADE ON DELETE SET NULL,
  CONSTRAINT ck_venta_total CHECK (total IS NULL OR total >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE venta_detalle (
  venta_id        INT UNSIGNED NOT NULL,
  linea           SMALLINT UNSIGNED NOT NULL,
  producto_id     INT UNSIGNED NOT NULL,
  cantidad        INT NOT NULL,
  precio_unitario DECIMAL(10,2) NOT NULL,
  total_linea     DECIMAL(12,2) AS (ROUND(cantidad * precio_unitario, 2)) STORED,
  PRIMARY KEY (venta_id, linea),
  KEY idx_vendet_producto (producto_id),
  CONSTRAINT fk_vendet_venta
    FOREIGN KEY (venta_id) REFERENCES venta(venta_id)
    ON UPDATE CASCADE ON DELETE CASCADE,
  CONSTRAINT fk_vendet_producto
    FOREIGN KEY (producto_id) REFERENCES producto(producto_id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT ck_vendet_cantidad CHECK (cantidad > 0),
  CONSTRAINT ck_vendet_precio   CHECK (precio_unitario >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ===============================
-- Vistas de apoyo (opcionales)
-- ===============================
-- Pagos por pedido
CREATE OR REPLACE VIEW vw_pedido_pagos AS
SELECT r.pedido_id, SUM(r.monto) AS total_pagos
FROM recibo r
GROUP BY r.pedido_id;

-- Saldo de pedido (si usas total_pedido). Si total_pedido es NULL, saldo se reporta NULL.
CREATE OR REPLACE VIEW vw_pedido_saldo AS
SELECT
  p.pedido_id,
  p.total_pedido,
  COALESCE(pp.total_pagos, 0) AS total_pagos,
  p.anticipo,
  CASE
    WHEN p.total_pedido IS NULL THEN NULL
    ELSE p.total_pedido - COALESCE(pp.total_pagos, 0) - p.anticipo
  END AS saldo
FROM pedido p
LEFT JOIN vw_pedido_pagos pp ON pp.pedido_id = p.pedido_id;

-- Totales de venta por cabecera (suma de líneas)
CREATE OR REPLACE VIEW vw_venta_totales AS
SELECT
  v.venta_id,
  SUM(vd.total_linea) AS total_lineas
FROM venta v
JOIN venta_detalle vd ON vd.venta_id = v.venta_id
GROUP BY v.venta_id;

-- Índices útiles adicionales
CREATE INDEX idx_pedido_cliente ON pedido (cliente_id);
CREATE INDEX idx_recibo_pedido ON recibo (pedido_id);
CREATE INDEX idx_venta_fecha   ON venta  (fecha_venta);
CREATE INDEX idx_producto_nombre ON producto (nombre);
