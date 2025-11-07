CREATE DATABASE  IF NOT EXISTS `pasteleria_la_dulsura` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `pasteleria_la_dulsura`;
-- MySQL dump 10.13  Distrib 8.0.42, for Win64 (x86_64)
--
-- Host: 127.0.0.1    Database: pasteleria_la_dulsura
-- ------------------------------------------------------
-- Server version	9.3.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `cliente`
--

DROP TABLE IF EXISTS `cliente`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cliente` (
  `cliente_id` int unsigned NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `direccion` varchar(250) DEFAULT NULL,
  `correo` varchar(120) DEFAULT NULL,
  `estado` enum('ACTIVO','INACTIVO') NOT NULL DEFAULT 'ACTIVO',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`cliente_id`),
  UNIQUE KEY `uq_cliente_correo` (`correo`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cliente`
--

LOCK TABLES `cliente` WRITE;
/*!40000 ALTER TABLE `cliente` DISABLE KEYS */;
INSERT INTO `cliente` VALUES (1,'María Pérez','Av. Central 123, Zona 1','maria@example.com','ACTIVO','2025-10-01 00:35:40','2025-10-01 00:35:40'),(2,'Carlos Gómez','Colonia Las Rosas 45-68','carlos@example.com','ACTIVO','2025-10-01 00:35:40','2025-10-06 04:09:10'),(3,'José Martinez','zona 8','jose@example.com','INACTIVO','2025-10-06 13:15:59','2025-11-02 00:41:59'),(4,'Marta Isabel','zona12','marta@example.com','ACTIVO','2025-10-06 13:34:12','2025-11-02 01:50:59'),(5,'alfonzo peres','zona12','adasda@gmail.com','ACTIVO','2025-10-08 00:26:19','2025-11-02 01:50:55'),(6,'carlitos','la ezperanza','carlitos@example.com','ACTIVO','2025-11-06 17:51:51','2025-11-06 17:51:51');
/*!40000 ALTER TABLE `cliente` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `cliente_telefono`
--

DROP TABLE IF EXISTS `cliente_telefono`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `cliente_telefono` (
  `cliente_id` int unsigned NOT NULL,
  `telefono` varchar(25) NOT NULL,
  `tipo` enum('MOVIL','CASA','TRABAJO','OTRO') DEFAULT 'MOVIL',
  PRIMARY KEY (`cliente_id`,`telefono`),
  CONSTRAINT `fk_clitel_cliente` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`cliente_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `cliente_telefono`
--

LOCK TABLES `cliente_telefono` WRITE;
/*!40000 ALTER TABLE `cliente_telefono` DISABLE KEYS */;
INSERT INTO `cliente_telefono` VALUES (1,'5555-1111','MOVIL'),(2,'5555-2222','CASA'),(3,'5555-3333','MOVIL'),(4,'5555-4444','MOVIL'),(5,'5555-5555','MOVIL'),(6,'55556666','MOVIL');
/*!40000 ALTER TABLE `cliente_telefono` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `pedido`
--

DROP TABLE IF EXISTS `pedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `pedido` (
  `pedido_id` int unsigned NOT NULL AUTO_INCREMENT,
  `cliente_id` int unsigned NOT NULL,
  `fecha_pedido` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `color` varchar(60) DEFAULT NULL,
  `leyenda` varchar(200) DEFAULT NULL,
  `especificaciones` text,
  `descripcion` text,
  `fecha_entrega` date DEFAULT NULL,
  `hora_entrega` time DEFAULT NULL,
  `notas` text,
  `anticipo` decimal(12,2) NOT NULL DEFAULT '0.00',
  `estado_pedido` enum('LISTO','ENTREGADO','CANCELADO') NOT NULL DEFAULT 'LISTO',
  `estado_pago` enum('PENDIENTE','PARCIAL','PAGADO') NOT NULL DEFAULT 'PENDIENTE',
  `total_pedido` decimal(12,2) DEFAULT NULL,
  `recibido_por` int unsigned NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`pedido_id`),
  KEY `fk_pedido_usuario` (`recibido_por`),
  KEY `idx_pedido_cliente` (`cliente_id`),
  CONSTRAINT `fk_pedido_cliente` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`cliente_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_pedido_usuario` FOREIGN KEY (`recibido_por`) REFERENCES `usuario` (`usuario_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `ck_pedido_anticipo` CHECK ((`anticipo` >= 0)),
  CONSTRAINT `ck_pedido_anticipo_total` CHECK (((`total_pedido` is null) or (`anticipo` <= `total_pedido`))),
  CONSTRAINT `ck_pedido_fechas` CHECK (((`fecha_entrega` is null) or (`fecha_entrega` >= cast(`fecha_pedido` as date)))),
  CONSTRAINT `ck_pedido_total` CHECK (((`total_pedido` is null) or (`total_pedido` >= 0)))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pedido`
--

LOCK TABLES `pedido` WRITE;
/*!40000 ALTER TABLE `pedido` DISABLE KEYS */;
INSERT INTO `pedido` VALUES (1,1,'2025-11-01 15:23:38',NULL,NULL,NULL,'los 4 pasteles son de color rosa','2025-12-01',NULL,NULL,1600.00,'LISTO','PAGADO',1600.00,1,'2025-11-01 21:23:38','2025-11-04 21:53:59'),(2,1,'2025-11-06 20:36:58',NULL,NULL,NULL,'azul','2025-11-07',NULL,NULL,300.00,'LISTO','PAGADO',300.00,2,'2025-11-07 02:36:58','2025-11-07 02:45:41'),(3,1,'2025-11-06 21:28:54',NULL,NULL,NULL,'rojo','2025-11-07',NULL,NULL,150.00,'LISTO','PENDIENTE',300.00,1,'2025-11-07 03:28:54','2025-11-07 03:28:54');
/*!40000 ALTER TABLE `pedido` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `producto`
--

DROP TABLE IF EXISTS `producto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `producto` (
  `producto_id` int unsigned NOT NULL AUTO_INCREMENT,
  `nombre` varchar(150) NOT NULL,
  `sabor` varchar(80) DEFAULT NULL,
  `precio_unitario` decimal(10,2) NOT NULL,
  `stock` int NOT NULL DEFAULT '0',
  `peso` decimal(10,3) DEFAULT NULL,
  `lote` varchar(40) DEFAULT NULL,
  `fecha_produccion` date DEFAULT NULL,
  `fecha_caducidad` date DEFAULT NULL,
  `activo` tinyint(1) NOT NULL DEFAULT '1',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`producto_id`),
  KEY `idx_producto_nombre` (`nombre`),
  CONSTRAINT `ck_producto_fechas` CHECK (((`fecha_caducidad` is null) or (`fecha_produccion` is null) or (`fecha_caducidad` >= `fecha_produccion`))),
  CONSTRAINT `ck_producto_precio` CHECK ((`precio_unitario` >= 0)),
  CONSTRAINT `ck_producto_stock` CHECK ((`stock` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `producto`
--

LOCK TABLES `producto` WRITE;
/*!40000 ALTER TABLE `producto` DISABLE KEYS */;
INSERT INTO `producto` VALUES (1,'pastel1','fresa',200.00,2,10.000,'1','2025-11-01','2025-11-10',1,'2025-11-02 00:24:24','2025-11-02 00:53:11');
/*!40000 ALTER TABLE `producto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `recibo`
--

DROP TABLE IF EXISTS `recibo`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recibo` (
  `recibo_id` int unsigned NOT NULL AUTO_INCREMENT,
  `pedido_id` int unsigned NOT NULL,
  `usuario_id` int unsigned NOT NULL,
  `fecha_pago` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `monto` decimal(12,2) NOT NULL,
  `referencia` varchar(80) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`recibo_id`),
  KEY `fk_recibo_usuario` (`usuario_id`),
  KEY `idx_recibo_pedido` (`pedido_id`),
  CONSTRAINT `fk_recibo_pedido` FOREIGN KEY (`pedido_id`) REFERENCES `pedido` (`pedido_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_recibo_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`usuario_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `ck_recibo_monto` CHECK ((`monto` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recibo`
--

LOCK TABLES `recibo` WRITE;
/*!40000 ALTER TABLE `recibo` DISABLE KEYS */;
INSERT INTO `recibo` VALUES (1,1,1,'2025-11-04 14:40:31',1100.00,'','2025-11-04 20:40:31'),(2,3,1,'2025-11-06 21:28:55',150.00,'ANTICIPO','2025-11-07 03:28:55');
/*!40000 ALTER TABLE `recibo` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `recibo_venta`
--

DROP TABLE IF EXISTS `recibo_venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `recibo_venta` (
  `recibo_venta_id` int unsigned NOT NULL AUTO_INCREMENT,
  `venta_id` int unsigned NOT NULL,
  `fecha_pago` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `monto` decimal(12,2) NOT NULL,
  `referencia` varchar(20) NOT NULL DEFAULT 'EFECTIVO',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`recibo_venta_id`),
  UNIQUE KEY `uq_recibov_venta` (`venta_id`),
  KEY `idx_recibov_fecha` (`fecha_pago`),
  CONSTRAINT `fk_recibov_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`venta_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `ck_recibov_monto` CHECK ((`monto` > 0)),
  CONSTRAINT `ck_recibov_referencia` CHECK ((`referencia` = _utf8mb4'EFECTIVO'))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `recibo_venta`
--

LOCK TABLES `recibo_venta` WRITE;
/*!40000 ALTER TABLE `recibo_venta` DISABLE KEYS */;
INSERT INTO `recibo_venta` VALUES (1,3,'2025-11-04 18:30:24',200.00,'EFECTIVO','2025-11-05 00:30:24'),(2,2,'2025-11-04 18:36:00',1200.00,'EFECTIVO','2025-11-05 00:36:00'),(3,4,'2025-11-04 19:04:00',1000.00,'EFECTIVO','2025-11-05 01:04:00'),(4,5,'2025-11-06 18:04:06',1000.00,'EFECTIVO','2025-11-07 00:04:06');
/*!40000 ALTER TABLE `recibo_venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuario`
--

DROP TABLE IF EXISTS `usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `usuario` (
  `usuario_id` int unsigned NOT NULL AUTO_INCREMENT,
  `username` varchar(60) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `rol` enum('ADMIN','GERENTE','CAJA') NOT NULL DEFAULT 'CAJA',
  `estado` enum('ACTIVO','BLOQUEADO','INACTIVO') NOT NULL DEFAULT 'ACTIVO',
  `nombre_completo` varchar(150) DEFAULT NULL,
  `correo` varchar(120) DEFAULT NULL,
  `ultimo_acceso_at` datetime DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`usuario_id`),
  UNIQUE KEY `uq_usuario_username` (`username`),
  UNIQUE KEY `uq_usuario_correo` (`correo`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuario`
--

LOCK TABLES `usuario` WRITE;
/*!40000 ALTER TABLE `usuario` DISABLE KEYS */;
INSERT INTO `usuario` VALUES (1,'admin','admin123','ADMIN','ACTIVO','Administrador General','admin@dulzura.com',NULL,'2025-10-01 00:34:14','2025-10-01 03:46:05'),(2,'caja1','caja123','CAJA','ACTIVO','Cajero Principal','caja1@dulzura.com',NULL,'2025-10-01 00:34:14','2025-10-01 03:46:05'),(3,'caja2','$2b$12$BN2mWI/mwCZIBJ0g9Vb1l.dlmuvnijoYAuZ6VZmKW./ZrSvmAf1Va','CAJA','ACTIVO','Jose flores','jose@example.com',NULL,'2025-11-06 21:12:28','2025-11-06 21:12:28');
/*!40000 ALTER TABLE `usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venta`
--

DROP TABLE IF EXISTS `venta`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venta` (
  `venta_id` int unsigned NOT NULL AUTO_INCREMENT,
  `fecha_venta` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `usuario_id` int unsigned NOT NULL,
  `cliente_id` int unsigned DEFAULT NULL,
  `notas` varchar(250) DEFAULT NULL,
  `total` decimal(12,2) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`venta_id`),
  KEY `fk_venta_usuario` (`usuario_id`),
  KEY `fk_venta_cliente` (`cliente_id`),
  KEY `idx_venta_fecha` (`fecha_venta`),
  CONSTRAINT `fk_venta_cliente` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`cliente_id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_venta_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuario` (`usuario_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `ck_venta_total` CHECK (((`total` is null) or (`total` >= 0)))
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venta`
--

LOCK TABLES `venta` WRITE;
/*!40000 ALTER TABLE `venta` DISABLE KEYS */;
INSERT INTO `venta` VALUES (1,'2025-11-04 13:19:07',1,NULL,'Venta de prueba mostrador',0.00,'2025-11-04 19:19:07'),(2,'2025-11-04 18:27:53',2,1,'',1200.00,'2025-11-05 00:27:53'),(3,'2025-11-04 18:29:22',2,NULL,'',200.00,'2025-11-05 00:29:22'),(4,'2025-11-04 19:04:00',2,1,'datos de prueba',1000.00,'2025-11-05 01:04:00'),(5,'2025-11-06 18:04:06',1,NULL,'fue especial',1000.00,'2025-11-07 00:04:06');
/*!40000 ALTER TABLE `venta` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `venta_detalle`
--

DROP TABLE IF EXISTS `venta_detalle`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `venta_detalle` (
  `venta_id` int unsigned NOT NULL,
  `linea` smallint unsigned NOT NULL,
  `producto_id` int unsigned NOT NULL,
  `cantidad` int NOT NULL,
  `precio_unitario` decimal(10,2) NOT NULL,
  `total_linea` decimal(12,2) GENERATED ALWAYS AS (round((`cantidad` * `precio_unitario`),2)) STORED,
  PRIMARY KEY (`venta_id`,`linea`),
  KEY `idx_vendet_producto` (`producto_id`),
  CONSTRAINT `fk_vendet_producto` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`producto_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_vendet_venta` FOREIGN KEY (`venta_id`) REFERENCES `venta` (`venta_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `ck_vendet_cantidad` CHECK ((`cantidad` > 0)),
  CONSTRAINT `ck_vendet_precio` CHECK ((`precio_unitario` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `venta_detalle`
--

LOCK TABLES `venta_detalle` WRITE;
/*!40000 ALTER TABLE `venta_detalle` DISABLE KEYS */;
INSERT INTO `venta_detalle` (`venta_id`, `linea`, `producto_id`, `cantidad`, `precio_unitario`) VALUES (2,1,1,2,400.00),(2,2,1,2,200.00),(3,1,1,1,200.00),(4,1,1,5,200.00),(5,1,1,1,200.00),(5,2,1,1,200.00),(5,3,1,2,200.00),(5,4,1,1,200.00);
/*!40000 ALTER TABLE `venta_detalle` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Temporary view structure for view `vw_pedido_pagos`
--

DROP TABLE IF EXISTS `vw_pedido_pagos`;
/*!50001 DROP VIEW IF EXISTS `vw_pedido_pagos`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_pedido_pagos` AS SELECT 
 1 AS `pedido_id`,
 1 AS `total_pagos`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_pedido_saldo`
--

DROP TABLE IF EXISTS `vw_pedido_saldo`;
/*!50001 DROP VIEW IF EXISTS `vw_pedido_saldo`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_pedido_saldo` AS SELECT 
 1 AS `pedido_id`,
 1 AS `total_pedido`,
 1 AS `total_pagos`,
 1 AS `anticipo`,
 1 AS `saldo`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_venta_totales`
--

DROP TABLE IF EXISTS `vw_venta_totales`;
/*!50001 DROP VIEW IF EXISTS `vw_venta_totales`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_venta_totales` AS SELECT 
 1 AS `venta_id`,
 1 AS `total_lineas`*/;
SET character_set_client = @saved_cs_client;

--
-- Dumping routines for database 'pasteleria_la_dulsura'
--
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_clientes` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_clientes`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        c.cliente_id,
        c.nombre,
        c.correo,
        c.direccion,
        c.estado,
        c.created_at
    FROM cliente c
    WHERE MONTH(c.created_at) = p_mes
      AND YEAR(c.created_at)  = p_anio
    ORDER BY c.created_at DESC, c.cliente_id DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_pedidos` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_pedidos`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        pd.pedido_id,
        cl.nombre         AS cliente,
        pd.fecha_pedido,
        pd.fecha_entrega,
        pd.hora_entrega,
        pd.descripcion,
        pd.anticipo,
        pd.total_pedido,
        (pd.total_pedido - COALESCE(pd.anticipo,0)) AS saldo_estimado,
        pd.estado_pedido,
        pd.estado_pago,
        u.nombre_completo AS recibido_por,
        pd.created_at
    FROM pedido pd
    LEFT JOIN cliente cl ON cl.cliente_id = pd.cliente_id
    LEFT JOIN usuario u  ON u.usuario_id  = pd.recibido_por
    WHERE MONTH(pd.fecha_pedido) = p_mes
      AND YEAR(pd.fecha_pedido)  = p_anio
    ORDER BY pd.fecha_pedido DESC, pd.pedido_id DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_productos` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_productos`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        p.producto_id,
        p.nombre,
        p.sabor,
        p.precio_unitario,
        p.stock,
        p.peso,
        p.lote,
        p.activo,
        p.created_at
    FROM producto p
    WHERE p.activo = 1
      AND MONTH(p.created_at) = p_mes
      AND YEAR(p.created_at)  = p_anio
    ORDER BY p.created_at DESC, p.producto_id DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_recibos_pedidos` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_recibos_pedidos`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        r.recibo_id,
        r.fecha_pago,
        r.monto,
        r.referencia,
        pd.pedido_id,
        cl.nombre         AS cliente,
        u.nombre_completo AS usuario,
        r.created_at
    FROM recibo r
    LEFT JOIN pedido  pd ON pd.pedido_id  = r.pedido_id
    LEFT JOIN cliente cl ON cl.cliente_id = pd.cliente_id
    LEFT JOIN usuario u  ON u.usuario_id  = r.usuario_id
    WHERE MONTH(r.fecha_pago) = p_mes
      AND YEAR(r.fecha_pago)  = p_anio
    ORDER BY r.fecha_pago DESC, r.recibo_id DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_recibos_venta` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_recibos_venta`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        rv.recibo_venta_id,
        rv.fecha_pago,
        rv.monto,
        rv.referencia,
        v.venta_id,
        cl.nombre         AS cliente,
        u.nombre_completo AS usuario,
        rv.created_at
    FROM recibo_venta rv
    LEFT JOIN venta   v  ON v.venta_id   = rv.venta_id
    LEFT JOIN cliente cl ON cl.cliente_id = v.cliente_id
    LEFT JOIN usuario u  ON u.usuario_id  = v.usuario_id
    WHERE MONTH(rv.fecha_pago) = p_mes
      AND YEAR(rv.fecha_pago)  = p_anio
    ORDER BY rv.fecha_pago DESC, rv.recibo_venta_id DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_ventas` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_ventas`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        v.venta_id,
        v.fecha_venta,
        cl.nombre         AS cliente,
        u.nombre_completo AS usuario,
        v.total,
        v.notas,
        v.created_at
    FROM venta v
    LEFT JOIN cliente cl ON cl.cliente_id = v.cliente_id
    LEFT JOIN usuario u  ON u.usuario_id  = v.usuario_id
    WHERE MONTH(v.fecha_venta) = p_mes
      AND YEAR(v.fecha_venta)  = p_anio
    ORDER BY v.fecha_venta DESC, v.venta_id DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_reporte_ventas_resumen_diario` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = utf8mb4 */ ;
/*!50003 SET character_set_results = utf8mb4 */ ;
/*!50003 SET collation_connection  = utf8mb4_0900_ai_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_reporte_ventas_resumen_diario`(IN p_mes INT, IN p_anio INT)
BEGIN
    SELECT 
        DATE(v.fecha_venta) AS fecha,
        COUNT(*)            AS num_ventas,
        SUM(v.total)        AS total_vendido
    FROM venta v
    WHERE MONTH(v.fecha_venta) = p_mes
      AND YEAR(v.fecha_venta)  = p_anio
    GROUP BY DATE(v.fecha_venta)
    ORDER BY fecha DESC;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Final view structure for view `vw_pedido_pagos`
--

/*!50001 DROP VIEW IF EXISTS `vw_pedido_pagos`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_pedido_pagos` AS select `r`.`pedido_id` AS `pedido_id`,sum(`r`.`monto`) AS `total_pagos` from `recibo` `r` group by `r`.`pedido_id` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_pedido_saldo`
--

/*!50001 DROP VIEW IF EXISTS `vw_pedido_saldo`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_pedido_saldo` AS select `p`.`pedido_id` AS `pedido_id`,`p`.`total_pedido` AS `total_pedido`,coalesce(`pp`.`total_pagos`,0) AS `total_pagos`,`p`.`anticipo` AS `anticipo`,(case when (`p`.`total_pedido` is null) then NULL else ((`p`.`total_pedido` - coalesce(`pp`.`total_pagos`,0)) - `p`.`anticipo`) end) AS `saldo` from (`pedido` `p` left join `vw_pedido_pagos` `pp` on((`pp`.`pedido_id` = `p`.`pedido_id`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_venta_totales`
--

/*!50001 DROP VIEW IF EXISTS `vw_venta_totales`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_venta_totales` AS select `v`.`venta_id` AS `venta_id`,sum(`vd`.`total_linea`) AS `total_lineas` from (`venta` `v` join `venta_detalle` `vd` on((`vd`.`venta_id` = `v`.`venta_id`))) group by `v`.`venta_id` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-06 21:49:11
