-- phpMyAdmin SQL Dump
-- version 5.2.2
-- https://www.phpmyadmin.net/
--
-- Servidor: localhost:3306
-- Tiempo de generación: 30-06-2026 a las 15:45:30
-- Versión del servidor: 10.6.27-MariaDB-cll-lve
-- Versión de PHP: 8.4.21

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `igillai1_pagovacaciones`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `audit_log`
--

CREATE TABLE `audit_log` (
  `id` int(10) UNSIGNED NOT NULL,
  `entity_type` varchar(50) NOT NULL,
  `entity_id` int(10) UNSIGNED DEFAULT NULL,
  `action` varchar(50) NOT NULL,
  `details` text DEFAULT NULL,
  `user_id` int(10) UNSIGNED DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `audit_log`
--

INSERT INTO `audit_log` (`id`, `entity_type`, `entity_id`, `action`, `details`, `user_id`, `ip_address`, `created_at`) VALUES
(1, 'empleado', NULL, 'importar_csv', '{\"importados\":200,\"errores_o_duplicados\":1}', 5, '181.172.33.42', '2026-02-06 16:36:18'),
(2, 'pago', 4, 'crear', '{\"id\":\"4\",\"monto\":\"643383\"}', 5, '181.172.33.42', '2026-02-06 18:02:29'),
(3, 'pago', 5, 'crear', '{\"id\":\"5\",\"monto\":\"188766\"}', 5, '181.172.33.42', '2026-02-06 18:58:40'),
(4, 'pago', 5, 'editar', '{\"id\":\"5\",\"cambio\":\"actualizacion_datos\"}', 5, '181.172.33.42', '2026-02-06 19:00:05'),
(5, 'pago', 6, 'crear', '{\"id\":\"6\",\"monto\":\"201666\"}', 5, '181.172.33.42', '2026-02-06 19:16:50'),
(6, 'pago', 2, 'editar', '{\"id\":\"2\",\"cambio\":\"actualizacion_datos\"}', 5, '181.172.33.42', '2026-02-06 19:20:23'),
(7, 'pago', 3, 'editar', '{\"id\":\"3\",\"cambio\":\"actualizacion_datos\"}', 5, '181.172.33.42', '2026-02-06 19:20:29'),
(8, 'pago', 4, 'editar', '{\"id\":\"4\",\"cambio\":\"actualizacion_datos\"}', 5, '181.172.33.42', '2026-02-06 19:20:34'),
(9, 'pago', 5, 'editar', '{\"id\":\"5\",\"cambio\":\"actualizacion_datos\"}', 5, '181.172.33.42', '2026-02-06 19:20:40'),
(10, 'usuario', 6, 'crear', '{\"nuevo_usuario\":\"eva\",\"rol\":\"user\"}', 5, '181.172.33.42', '2026-02-06 19:37:01'),
(11, 'pago', 7, 'crear', '{\"id\":\"7\",\"monto\":\"00\"}', 5, '179.56.17.113', '2026-02-12 01:04:48'),
(12, 'pago', 8, 'crear', '{\"id\":\"8\",\"monto\":\"385000\"}', 5, '181.172.33.102', '2026-02-20 19:37:30'),
(13, 'pago', 9, 'crear', '{\"id\":\"9\",\"monto\":\"1080000\"}', 5, '181.172.33.185', '2026-02-24 16:02:05'),
(14, 'pago', 10, 'crear', '{\"id\":\"10\",\"monto\":\"660378\"}', 5, '181.172.39.44', '2026-03-03 12:19:43'),
(15, 'pago', 11, 'crear', '{\"id\":\"11\",\"monto\":\"138600\"}', 5, '181.172.38.194', '2026-03-09 16:22:02'),
(16, 'pago', 12, 'crear', '{\"id\":\"12\",\"monto\":\"645279\"}', 5, '181.172.38.194', '2026-03-10 15:15:03'),
(17, 'pago', 13, 'crear', '{\"id\":\"13\",\"monto\":\"671456\"}', 5, '181.172.38.194', '2026-03-10 15:57:24'),
(18, 'pago', 14, 'crear', '{\"id\":\"14\",\"monto\":\"638182\"}', 5, '181.172.34.110', '2026-04-06 15:49:58'),
(19, 'pago', 15, 'crear', '{\"id\":\"15\",\"monto\":\"341926\"}', 5, '181.172.38.180', '2026-04-08 16:06:41'),
(20, 'pago', 16, 'crear', '{\"id\":\"16\",\"monto\":\"659368\"}', 5, '181.172.38.180', '2026-04-09 16:36:03'),
(21, 'pago', 17, 'crear', '{\"id\":\"17\",\"monto\":\"550000\"}', 5, '181.172.33.250', '2026-04-16 19:07:33'),
(22, 'pago', 18, 'crear', '{\"id\":\"18\",\"monto\":\"641470\"}', 5, '181.172.46.139', '2026-04-22 12:42:29'),
(23, 'pago', 19, 'crear', '{\"id\":\"19\",\"monto\":\"343300\"}', 5, '181.172.35.142', '2026-05-05 19:25:49'),
(24, 'pago', 20, 'crear', '{\"id\":\"20\",\"monto\":\"593750\"}', 5, '181.172.36.215', '2026-05-18 20:26:10'),
(25, 'pago', 21, 'crear', '{\"id\":\"21\",\"monto\":\"650864\"}', 5, '181.172.41.10', '2026-06-05 14:30:25');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `employees`
--

CREATE TABLE `employees` (
  `id` int(10) UNSIGNED NOT NULL,
  `first_name` varchar(100) NOT NULL,
  `last_name` varchar(100) NOT NULL,
  `rut` varchar(20) NOT NULL,
  `position` varchar(100) DEFAULT NULL,
  `hire_date` date NOT NULL,
  `is_active` tinyint(1) DEFAULT 1,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `employees`
--

INSERT INTO `employees` (`id`, `first_name`, `last_name`, `rut`, `position`, `hire_date`, `is_active`, `created_at`, `updated_at`) VALUES
(1409, 'Richard Manuel', 'Lagos Caro', '6880644-5', 'CONDUCTOR', '2015-12-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1410, 'Alex Javier', 'Zambrano Castillo', '7422166-1', 'ADMINISTRATIVO', '1987-09-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1411, 'Oscar Fernando', 'Faundez Figueroa', '7464487-2', 'CAJERO', '2002-09-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1412, 'Miguel Angel', 'Vera Miranda', '7946386-8', 'CONDUCTOR', '2025-09-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1413, 'Ricardo Alejandro', 'Padilla Barria', '8243751-7', 'MECANICO', '1987-05-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1414, 'Rudy Enrique', 'San Martin Navarrete', '8690579-5', 'CONDUCTOR', '2023-09-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1415, 'Jaime Daniel', 'Perez Villaroel', '8942112-8', 'CONDUCTOR', '2019-01-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1416, 'Antonio Dagoberto', 'Sanhueza Lefipan', '9763507-2', 'CONDUCTOR', '1995-11-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1417, 'Claudio Alfredo', 'Peña Fuentes', '9770819-3', 'CONDUCTOR', '2023-09-29', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1418, 'Jaime Nibaldo', 'Vidal Enciso', '9952106-6', 'CONDUCTOR', '2025-11-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1419, 'Juan Carlos', 'Rubio Pacheco', '10150119-1', 'CONDUCTOR', '2021-08-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1420, 'Claudio Alberto', 'Barrientos Molina', '10273207-3', 'CONDUCTOR', '2024-11-23', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1421, 'Raul Eulogio', 'Cardenas Silva', '10411068-1', 'CONDUCTOR', '2025-10-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1422, 'ALEJANDRO ANTONIO', 'JOFRE PACHECO', '10442767-7', 'CONDUCTOR', '2025-04-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1423, 'Erwin Marcelo', 'Soto Muñoz', '10774481-9', 'CONDUCTOR', '2022-04-26', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1424, 'Mario Segundo', 'Mardones Michillanca', '11607481-8', 'CONDUCTOR', '2025-11-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1425, 'Luis Rodrigo', 'Mayorga Perez', '11704758-K', 'CAJERO', '2018-04-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1426, 'Fernando Agustin', 'Espinoza Morales', '11744380-9', 'CONDUCTOR', '2026-01-17', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1427, 'Mario Antonio', 'Muñoz Martinez', '12192461-7', 'CONDUCTOR', '2025-12-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1428, 'Jaime Antonio', 'Galdames Reyes', '12390712-4', 'CONDUCTOR', '2017-03-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1429, 'eduardo edison', 'sanhueza valencia', '12878969-3', 'CONDUCTOR', '2024-08-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1430, 'Pablo César', 'Mora Pardo', '12914578-1', 'CONDUCTOR', '2025-10-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1431, 'Hector Patricio', 'Soto Osses', '13155678-0', 'CONDUCTOR', '2023-05-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1432, 'Patricio Alejandro', 'Catalan Mella', '13320678-7', 'CONDUCTOR', '2024-08-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1433, 'Juan Carlos', 'Palma Quidel', '13516684-7', 'CONDUCTOR', '2025-01-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1434, 'Rodrigo Alejandro', 'Vega Martinez', '13965471-4', 'CONDUCTOR', '2025-01-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1435, 'Abelardo Enrique', 'Pulgar Faundez', '14023717-5', 'CONDUCTOR', '2025-01-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1436, 'Alonso Eric Mariano', 'Tripailaf Manquehual', '14466678-K', 'CONDUCTOR', '2025-09-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1437, 'Claudio Eliezer', 'Flores Curifuta', '15241725-K', 'CONDUCTOR', '2023-06-02', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1438, 'ANDREA ALEJANDRA', 'ARRIAGADA SOTO', '15248051-2', 'ADMINISTRATIVO', '2024-09-23', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1439, 'Fanor Alejandro', 'Guarda Oviedo', '15258050-9', 'ADMINISTRATIVO', '2006-02-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1440, 'Cristian Mauricio', 'Muñoz Carriel', '15324887-7', 'CONDUCTOR', '2026-01-30', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1441, 'ALEX ANDRES', 'SALAZAR MUÑOZ', '15699210-0', 'CONDUCTOR', '2025-07-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1442, 'Jose Eduardo', 'Ganga Ganga', '15881132-4', 'INSPECTOR DE PATIO', '2009-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1443, 'Rodrigo Amsi', 'Bravo Merino', '15881275-4', 'CONDUCTOR', '2026-01-20', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1444, 'Michael Humberto', 'Bravo Erices', '15899614-6', 'CONDUCTOR', '2023-01-25', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1445, 'Cesar Hernan', 'Rozas Cortez', '16164146-4', 'CONDUCTOR', '2025-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1446, 'Cristian Andres', 'Castro Rivera', '16420926-1', 'CONDUCTOR', '2026-01-28', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1447, 'Felipe Andres', 'Guzman Gonzalez', '16650796-0', 'CONDUCTOR', '2024-01-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1448, 'Mauricio Enrique', 'Hernandez Ramirez', '16852921-K', 'CONDUCTOR', '2026-01-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1449, 'Giglio Enrique', 'Quintriqueo Mariqueo', '17057279-3', 'CONDUCTOR', '2023-07-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1450, 'JAVIER ALEXIS', 'CHANDIA CHANDIA', '17146223-1', 'CONDUCTOR', '2025-04-08', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1451, 'Daniel Alejandro', 'Villegas San Martin', '17256448-8', 'AUXILIAR DE SERVICIO', '2026-01-13', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1452, 'Daniel Hernan', 'Silva Alvarado', '17360304-5', 'AUXILIAR', '2021-11-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1453, 'Jeyson Antonio', 'Caniumil Ureta', '17378398-1', 'CONDUCTOR', '2024-10-23', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1454, 'Alvaro Francisco', 'Fuentes Contreras', '17449074-0', 'CONDUCTOR', '2026-01-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1455, 'Daniel Enrique', 'Garcés Sepúlveda', '17914347-K', 'CONDUCTOR', '2025-10-02', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1456, 'Jose Francisco', 'Paillan Naguin', '18125887-K', 'CONDUCTOR', '2025-01-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1457, 'Williams Alejandro', 'Pereira Alvarado', '18870182-5', 'AUXILIAR', '2022-01-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1458, 'Eva Jessica', 'Carvajal Cid', '18874901-1', 'ADMINISTRATIVO', '2024-09-25', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1459, 'Gabriel Andres', 'Bravo Cisternas', '19119605-8', 'AUXILIAR', '2026-01-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1460, 'Katherina Del Pilar', 'Almendra Poblete', '19123918-0', 'ADMINISTRATIVO', '2022-01-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1461, 'Manuel Alejandro', 'Fredes Marcos', '19260312-9', 'AUXILIAR', '2025-12-03', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1462, 'Leandro Alexander', 'Lleuvul Faito', '19783141-3', 'CONDUCTOR', '2025-11-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1463, 'Luis Fernando', 'Linares Llafquen', '19820796-9', 'MECANICO', '2017-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1464, 'Ricardo Ignacio', 'Traslaviña Camino', '19833111-2', 'CONDUCTOR', '2025-11-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1465, 'Yonathan Elier', 'Monsalves Mora', '19942483-1', 'CAJERO', '2021-11-10', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1466, 'Carlos Javier', 'Alarcón Morales', '20138973-9', 'CONDUCTOR', '2025-10-10', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1467, 'Ruben Isidoro', 'Ñehuen Padilla', '20339533-7', 'CONDUCTOR', '2025-01-10', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1468, 'Daniel Osvaldo', 'Castillo Mella', '20475067-K', 'CONDUCTOR', '2025-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1469, 'WALDO ENRIQUE RUBEN', 'RIVERA PIZARRO', '20615429-2', 'AUXILIAR', '2025-05-27', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1470, 'ERIC EDUARDO', 'ACUÑA ELGUETA', '21013850-1', 'AUXILIAR', '2025-05-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1471, 'Maicol Alejandro', 'Oyarzo Virot', '21250981-7', 'CONDUCTOR', '2024-08-16', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1472, 'Miguel Andres', 'Escobar Millaqueo', '21258066-K', 'AUXILIAR', '2024-03-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1473, 'Gonzalo Enrique', 'Caniupan Domihual', '21349699-9', 'AUXILIAR', '2025-11-25', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1474, 'Rodrigo Roman', 'Ñancucheo Morales', '21416083-8', 'AUXILIAR', '2025-11-28', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1475, 'Moises Eduardo', 'Maripan Hueralaf', '21518581-8', 'AUXILIAR', '2025-10-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1476, 'Javier Ignacio', 'Jaime Alvarez', '21635826-0', 'CONDUCTOR', '2025-11-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1477, 'Joaquin Ignacio', 'Salas Curilao', '21812306-6', 'AUXILIAR', '2024-08-21', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1478, 'Vicente Antonio', 'Roa Maldonado', '21820565-8', 'AUXILIAR', '2025-11-26', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1479, 'Sebastian Eduardo', 'Villagran Chandia', '22109359-3', 'AUXILIAR', '2026-01-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1480, 'Camilo Ohniel', 'Aedo Acaricia', '22437202-7', 'AUXILIAR', '2026-01-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1481, 'Patricio Jaime', 'Inostroza Brevis', '8304713-5', 'Conductor', '2025-11-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1482, 'Rodolfo Eduardo', 'Arellano Veliz', '8410492-2', 'Conductor', '2026-01-29', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1483, 'Jose Hector', 'Toro San Martin', '8540867-4', 'Conductor', '2021-03-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1484, 'Juan Marcos', 'Pozas Contreras', '8580982-2', 'Conductor', '2024-10-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1485, 'Christian Mauricio', 'Flores Paredes', '8803410-4', 'Conductor', '2025-01-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1486, 'Jorge Ruben', 'Cubillos Soto', '9688520-2', 'Conductor', '2025-11-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1487, 'Katherine Elizabeth', 'Mundaca Obando', '9753030-0', 'Cajero', '2015-10-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1488, 'Hernan Edison', 'Fuentealba Saravia', '10012637-0', 'Conductor', '2024-04-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1489, 'GABRIEL EDUARDO', 'HERMOSILLA ARRIAGADA', '10245717-K', 'Conductor', '2025-07-13', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1490, 'Pedro Aladino', 'Fuentes Gajardo', '10257045-6', 'Conductor', '2025-09-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1491, 'Lizandro Alfredo', 'Hernandez Arias', '10600608-3', 'Conductor', '2024-04-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1492, 'Luis Alberto', 'Rubio Pacheco', '10672735-K', 'Conductor', '2022-10-06', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1493, 'CARLOS PATRICIO', 'CARREÑO VERGARA', '10951196-K', 'Conductor', '2025-04-08', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1494, 'LUIS ARMANDO', 'MORA VALENZUELA', '11247579-6', 'Conductor', '2025-07-26', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1495, 'Ruben Ibarra', 'Ibarra Figueroa', '11303289-8', 'Cajero', '2000-03-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1496, 'Luis Alberto', 'Flores Huichal', '11424983-1', 'Conductor', '2021-12-10', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1497, 'Leodan Manuel', 'Cardenas Aravena', '11586865-9', 'Conductor', '2019-01-23', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1498, 'Jaime Elier', 'Ulloa Diaz', '11699920-K', 'Conductor', '2025-11-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1499, 'Claudio Hernan', 'Cariqueo Catrilaf', '11967996-6', 'Conductor', '2021-11-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1500, 'Franco Rolando', 'Bustamante Soto', '12089016-6', 'Conductor', '2016-05-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1501, 'Javier Patricio', 'Araneda Araneda', '12199679-0', 'Conductor', '1999-02-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1502, 'Marco Antonio', 'Hernandez Sandoval', '12201405-3', 'Conductor', '2025-09-02', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1503, 'Jose Segundo', 'Curinao Llanquinao', '12273534-6', 'Conductor', '2020-08-21', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1504, 'Claudio Alberto', 'Mariman Mardones', '13034431-3', 'Conductor', '2026-01-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1505, 'Lindolfo Cristian', 'Bustos Vega', '13153861-8', 'Conductor', '2024-10-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1506, 'Isaias Job', 'Carilao Ñiripil', '13631439-4', 'Conductor', '2025-12-13', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1507, 'Edgardo Javier', 'Espinoza Pulgar', '13731225-5', 'Conductor', '2022-06-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1508, 'Victor Nibaldo', 'Ormeño Catalan', '13819061-7', 'Conductor', '2024-06-19', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1509, 'Marcelo Alejandro', 'Gaete Sepulveda', '13962922-1', 'Conductor', '2024-06-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1510, 'Mauricio Antonio', 'Castillo Valdes', '14182364-7', 'Conductor', '2023-10-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1511, 'GILBERTO HAROLD', 'CELEDON ALVAREZ', '14296006-0', 'Conductor', '2025-06-03', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1512, 'Mauricio Alejandro', 'Contreras Neculqueo', '14422765-4', 'Conductor', '2022-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1513, 'Pedro Manuel', 'Fuentes Reyes', '14620647-6', 'Conductor', '2025-12-13', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1514, 'Pedro Luciano', 'Gonzalez Mariqueo', '15222411-7', 'Conductor', '2024-10-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1515, 'Rene Alejandro', 'Puchi Pinto', '15241366-1', 'Conductor', '2022-11-23', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1516, 'Jose Luis', 'Hernandez Hernandez', '15247670-1', 'Conductor', '2016-01-20', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1517, 'Guillermo Alexis', 'Zuñiga Zuñiga', '15256460-0', 'Conductor', '2024-11-08', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1518, 'Marcela Yannete', 'Bustos Pardo', '15519626-2', 'Auxiliar de Servicio', '2022-08-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1519, 'Oscar Albino', 'Vargas Rodriguez', '15530210-0', 'Conductor', '2025-09-17', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1520, 'Ricardo Marcelino', 'Linares Canio', '15651189-7', 'Conductor', '2025-09-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1521, 'Daniel Alejandro', 'Peña Villanueva', '16049229-5', 'Conductor', '2020-05-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1522, 'Rudy Javier', 'Henriquez Vera', '16161119-0', 'Conductor', '2026-01-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1523, 'Victor Eliseo', 'Bebrañez Painecura', '16164522-2', 'Conductor', '2025-02-03', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1524, 'Ricardo Esteban', 'Godoi Saavedra', '16177996-2', 'Conductor', '2023-12-04', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1525, 'Cristian Humberto', 'Huircapan Painemal', '16178268-8', 'Conductor', '2025-12-08', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1526, 'Roberto Carlos', 'Alvarez Alvarez', '16564320-8', 'Conductor', '2024-07-25', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1527, 'Luis Alvaro', 'Calfulen Caullan', '16963258-8', 'Auxiliar', '2023-08-21', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1528, 'Anibal Elicet', 'Gatica Carrillo', '17360792-K', 'Conductor', '2024-04-11', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1529, 'Dagoberto Alejandro', 'Vasquez Sepulveda', '17585505-K', 'Conductor', '2025-10-03', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1530, 'Rodrigo Filimon', 'Lagos Llancaleo', '17637924-3', 'Conductor', '2023-08-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1531, 'Guillermo Antonio', 'Levimán Villa', '17711008-6', 'Auxiliar', '2025-11-30', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1532, 'Andres Eduardo', 'Mancilla Acuña', '17964224-7', 'Conductor', '2025-11-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1533, 'Carlos Isaac', 'Aguilera Uribe', '18283859-4', 'Conductor', '2024-04-19', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1534, 'Caterine Alejandra', 'Norambuena Guajardo', '18285822-6', 'Cajero', '2025-12-18', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1535, 'Yerson Samuel', 'Arias Aravena', '18589569-6', 'Conductor', '2025-11-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1536, 'Felipe Andres', 'Carcamo Muñoz', '18888335-4', 'Conductor', '2025-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1537, 'Alvaro Misael', 'Rubio Hueraleo', '19111405-1', 'Conductor', '2023-01-02', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1538, 'Hector Nibaldo', 'Cortez Cayupan', '19175538-3', 'Auxiliar', '2024-07-03', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1539, 'Reinaldo Mauricio', 'Millahuanque Rudolph', '19181802-4', 'Adminstrativo', '2023-12-19', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1540, 'Yonatan Reinaldo', 'Puen Alonso', '19199465-5', 'Auxiliar', '2024-04-18', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1541, 'Haroldo Hernan', 'Jara Gutierrez', '19369298-2', 'Auxiliar', '2025-03-08', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1542, 'Francisco German', 'Plaza Uribe', '19552709-1', 'Conductor', '2024-05-28', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1543, 'Camila Orianna', 'Escobar Sáez', '19762244-K', 'Adminstrativo', '2025-09-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1544, 'Patricio Geronimo', 'Rozas Cortez', '19894807-1', 'Conductor', '2025-12-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1545, 'Alan Bastian', 'Pezo Castañeda', '19905510-0', 'Auxiliar de Servicio', '2025-11-11', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1546, 'MATIAS NICOLAS', 'CHEUQUE LLAFQUEN', '19957257-1', 'Conductor', '2025-06-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1547, 'Oscar Ignacio', 'Vargas Silvestre', '20016187-4', 'Auxiliar', '2026-01-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1548, 'GUSTAVO ESTEBAN', 'ARELLANO TOLEDO', '20461994-8', 'Conductor', '2025-07-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1549, 'Joaquin Ignacio', 'Villar Sanzana', '20494510-1', 'Cajero', '2025-12-18', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1550, 'Alex Moises', 'Zambrano Rivas', '20803573-8', 'Auxiliar', '2025-01-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1551, 'Jordan Alexis', 'Migeot Fica', '20992974-0', 'Adminstrativo', '2025-08-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1552, 'Diego Alexander', 'Aravena Linconao', '21026546-5', 'Conductor', '2026-01-17', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1553, 'Nelson Fabian', 'Reuca Llancanao', '21067759-3', 'Auxiliar', '2024-01-10', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1554, 'Sebastian Alexander', 'Veloso Gatica', '21281826-7', 'Auxiliar', '2026-01-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1555, 'Kenzo Nicolas', 'Clavijo Iturra', '21420787-7', 'Auxiliar', '2024-10-29', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1556, 'Juan David', 'Valenzuela Colimán', '21600668-2', 'Auxiliar', '2025-08-18', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1557, 'Benjamin Luis Angel', 'Kollar Cardenas', '21810296-4', 'Auxiliar', '2026-01-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1558, 'Vicente Tomas Alexis', 'Jara Navarrete', '22016614-7', 'Auxiliar', '2024-07-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1559, 'Angel Daniel', 'Marileo Millanao', '22030123-0', 'Auxiliar', '2025-11-24', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1560, 'Diego Alejandro', 'Gómez Catripán', '22204978-4', 'Auxiliar', '2025-09-17', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1561, 'Neyla Carolina', 'Vasquez Soto', '28147135-K', 'Cajero', '2025-08-11', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1562, 'Dayarli Karol', 'Rincon Melean', '28873924-2', 'Cajero', '2025-08-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1563, 'Carlos Rene', 'Hernandez Pradenas', '6838717-5', 'CONDUCTOR', '2022-11-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1564, 'Juan Carlos', 'Ocares Rodriguez', '7718821-5', 'CAJERO', '2018-01-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1565, 'Florentino Del Carmen', 'Cifuentes Uribe', '8804966-7', 'CONDUCTOR', '2010-06-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1566, 'Eladio Jose Santo', 'Muñoz Roa', '10071501-5', 'CONDUCTOR', '2000-09-13', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1567, 'Florencio De La Cruz', 'Astudillo Sepulveda', '10279141-K', 'INSPECTOR DE PATIO', '2015-02-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1568, 'Ariel Franco', 'Toro Vega', '10290297-1', 'CONDUCTOR', '2025-09-17', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1569, 'JORGE FLORENTINO', 'TORRES MENDOZA', '10913281-0', 'CONDUCTOR', '2025-06-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1570, 'Fernando Enrique', 'Retamal Martinez', '10939450-5', 'CONDUCTOR', '2026-01-20', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1571, 'Carlos  Alberto', 'Sanchez Lillo', '11500954-0', 'MECANICO', '2004-04-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1572, 'Mirna Lissette', 'Jara Sarabia', '12495877-6', 'ADMINISTRATIVO', '2023-05-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1573, 'ISAAC RODRIGO', 'MENDEZ CUEVAS', '12735732-3', 'CONDUCTOR', '2025-06-06', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1574, 'Juan Moises', 'Muñoz Oviedo', '12769828-7', 'CONDUCTOR', '2017-01-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1575, 'Valeska Andrea', 'Villanueva Villanueva', '13152099-9', 'CAJERO', '2005-05-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1576, 'RODRIGO ALEJANDRO', 'RAMIREZ RAMIREZ', '13284834-3', 'CONDUCTOR', '2025-05-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1577, 'Manuel Hernando', 'Guerra Quezada', '13690215-6', 'CONDUCTOR', '2025-09-23', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1578, 'Carlos Andres', 'Muñoz Balboa', '13960324-9', 'CONDUCTOR', '2022-04-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1579, 'Pablo Roberto', 'Nuñez Mendez', '14072164-6', 'CONDUCTOR', '2024-04-20', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1580, 'Bernardo Asencio', 'Torres Mendoza', '14579617-2', 'CONDUCTOR', '2020-10-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1581, 'Guido Moises', 'Colileo Cisternas', '15199873-9', 'CONDUCTOR', '2025-01-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1582, 'JUAN ENRIQUE', 'NAHUELHUEN NAHUELHUEN', '15308140-9', 'CAJERO', '2025-06-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1583, 'Guido Antonio', 'Maripan Zuñiga', '15705237-3', 'CONDUCTOR', '2026-01-26', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1584, 'ANDRES PATRICIO', 'CANIULAF PEREZ', '16060375-5', 'CONDUCTOR', '2025-06-06', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1585, 'Danilo Felipe', 'Mariman Altamirano', '16060684-3', 'CONDUCTOR', '2025-08-30', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1586, 'Claudio Rodrigo', 'Muñoz Balboa', '16434895-4', 'CONDUCTOR', '2018-04-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1587, 'JENIFER CAREN', 'ORTEGA MIRANDA', '16435321-4', 'ADMINISTRATIVO', '2025-05-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1588, 'Alejandro Bastian', 'Mellado Navarrete', '16461497-2', 'CONDUCTOR', '2025-12-06', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1589, 'Luis Alberto', 'Fuentes Freire', '17179248-7', 'INSPECTOR DE PATIO', '2013-10-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1590, 'PEDRO LUIS', 'SAEZ GATICA', '17709497-8', 'CONDUCTOR', '2025-05-13', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1591, 'Guillermo Nibaldo', 'Marin Manriquez', '17787996-7', 'CAJERO', '2017-09-15', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1592, 'Yessenia Paulina', 'Torres Cuevas', '17918523-7', 'ADMINISTRATIVO', '2017-08-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1593, 'Angelo Adrian', 'Duran Pastor', '18323763-2', 'AUXILIAR DE SERVICIO', '2024-08-07', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1594, 'Felipe Eduardo', 'Cantero Matus', '18484746-9', 'ADMINISTRATIVO', '2025-10-14', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1595, 'JOSE RODRIGO', 'ALIAGA JIMENEZ', '19068407-5', 'INSPECTOR DE PATIO', '2024-06-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1596, 'Juan Sebastián', 'Ferrada Figueroa', '20103552-K', 'MECANICO', '2025-10-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1597, 'Celine Danae', 'Sepulveda Romero', '20225279-6', 'ADMINISTRATIVO', '2025-09-22', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1598, 'Moira Cecilia', 'Torres Machuca', '20386626-7', 'ADMINISTRATIVO', '2025-08-18', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1599, 'Gabriel Angel', 'Acuña Retamal', '20583548-2', 'ADMINISTRATIVO', '2025-10-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1600, 'Rodrigo Nibaldo', 'Gómez Concha', '21269495-9', 'CAJERO', '2025-09-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1601, 'Margarita Del Rosario', 'Riffo Tenorio', '6924905-1', 'AUXILIAR DE SERVICIO', '2016-12-12', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1602, 'Elvira Cristina', 'Beltran Zuñiga', '8230526-2', 'CAJERA', '2018-05-09', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1603, 'NELSON ELISEO', 'PAREDES TOBAR', '12077849-8', 'CAJERO', '2025-04-16', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1604, 'Pamela Alejandra', 'Montecinos Lagos', '14273777-9', 'CAJERA', '2006-04-05', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1605, 'Isaac Emmanuel', 'Melin Coña', '17057060-K', 'CAJERO', '2019-03-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1606, 'Sebastian Andres', 'Roa Aguilar', '21321453-5', 'INSPECTOR DE PATIO', '2024-10-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1607, 'Amalia Edith', 'Linconao Linconao', '21688205-9', 'AUXILIAR DE SERVICIO', '2017-11-16', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18'),
(1608, 'ANA BELEN', 'HERRERA GUZMAN', '28977138-7', 'AUXILIAR DE SERVICIO', '2025-06-01', 1, '2026-02-06 16:36:18', '2026-02-06 16:36:18');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `users`
--

CREATE TABLE `users` (
  `id` int(10) UNSIGNED NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('admin','user') DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `password_hash`, `role`, `created_at`, `updated_at`) VALUES
(5, 'admin', '', '$2y$10$FBDlDc/zs17u57S99.QHyOGiB17ZGsSjNVk16yB9h5uMlfN6cVAcq', 'admin', '2026-01-30 16:30:59', '2026-01-30 16:30:59'),
(6, 'eva', '$2y$10$5.9K1WDKr/vBEyb5TVw2aOLWKRmImIKTCj52kYs6ngFt060W3zaTe', '', 'user', '2026-02-06 19:37:01', '2026-02-06 19:37:01');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `vacation_payments`
--

CREATE TABLE `vacation_payments` (
  `id` int(10) UNSIGNED NOT NULL,
  `employee_id` int(10) UNSIGNED NOT NULL,
  `registration_date` date NOT NULL,
  `vacation_year` year(4) NOT NULL,
  `payment_date` date NOT NULL,
  `days_paid` decimal(5,2) NOT NULL,
  `payment_amount` decimal(12,2) NOT NULL,
  `details` text DEFAULT NULL,
  `created_by` int(10) UNSIGNED DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `vacation_payments`
--

INSERT INTO `vacation_payments` (`id`, `employee_id`, `registration_date`, `vacation_year`, `payment_date`, `days_paid`, `payment_amount`, `details`, `created_by`, `created_at`, `updated_at`) VALUES
(2, 1425, '2026-02-06', '2023', '2026-02-06', 21.00, 357000.00, 'pago vacaciones 2023', 5, '2026-02-06 16:38:28', '2026-02-06 19:20:23'),
(3, 1425, '2026-02-06', '2024', '2026-02-06', 21.00, 370300.00, 'pago vacaciones 2024', 5, '2026-02-06 16:38:57', '2026-02-06 19:20:29'),
(4, 1497, '2026-02-06', '2026', '2026-02-06', 21.00, 643383.00, 'pago vacaciones perido 2026', NULL, '2026-02-06 18:02:29', '2026-02-06 19:20:34'),
(5, 1518, '2026-02-06', '2025', '2026-02-06', 7.00, 188766.00, 'se pagan 7 dias periodo 2025', NULL, '2026-02-06 18:58:40', '2026-02-06 19:20:40'),
(6, 1571, '2026-02-06', '2026', '2026-02-06', 11.00, 201666.00, 'pago de 11 dias de vacaciones periodo 2026, 15 +4 progresivos, se toma 14 dias corridos', NULL, '2026-02-06 19:16:50', '2026-02-06 19:16:50'),
(7, 1463, '2026-02-11', '2026', '2026-02-12', 21.00, 0.00, '[TIPO: tomadas] vaciones tomadas', NULL, '2026-02-12 01:04:48', '2026-02-12 01:04:48'),
(8, 1413, '2026-02-20', '2026', '2026-02-20', 21.00, 385000.00, '[TIPO: pagadas] se pagan 21 dias de vacaciones y se toma 9 dias progresivos', NULL, '2026-02-20 19:37:30', '2026-02-20 19:37:30'),
(9, 1410, '2026-02-24', '2025', '2026-02-24', 30.00, 1080000.00, '[TIPO: pagadas] se pagan 21 dias +9 prog. se calcula por sueldo menos gratif.', NULL, '2026-02-24 16:02:05', '2026-02-24 16:02:05'),
(10, 1456, '2026-03-03', '2026', '2026-03-03', 21.00, 660378.00, '[TIPO: pagadas] se pagan 21 dias corridos correspondiente a 15 dias habiles', NULL, '2026-03-03 12:19:43', '2026-03-03 12:19:43'),
(11, 1442, '2026-03-09', '2025', '2026-03-09', 6.00, 138600.00, '[TIPO: parciales] pago 6 dias vacaciones periodo 2025', NULL, '2026-03-09 16:22:02', '2026-03-09 16:22:02'),
(12, 1432, '2026-03-10', '2025', '2026-03-10', 21.00, 645279.00, '[TIPO: pagadas] se paga vacaciones periodo 2025', NULL, '2026-03-10 15:15:03', '2026-03-10 15:15:03'),
(13, 1501, '2026-03-10', '2026', '2026-03-10', 21.00, 671456.00, '[TIPO: tomadas] pago vacaciones año 2026', NULL, '2026-03-10 15:57:24', '2026-03-10 15:57:24'),
(14, 1435, '2026-04-06', '2025', '2026-04-06', 21.00, 638182.00, '[TIPO: tomadas] pago vacaciones periodo 2026 ', NULL, '2026-04-06 15:49:58', '2026-04-06 15:49:58'),
(15, 1528, '2026-04-08', '2026', '2026-04-08', 11.00, 341926.00, '[TIPO: parciales] se toma 10 dias y se pagan 11 dias', NULL, '2026-04-08 16:06:41', '2026-04-08 16:06:41'),
(16, 1428, '2026-04-09', '2026', '2026-04-09', 21.00, 659368.00, '[TIPO: tomadas] pago vacaciones periodo 2026', NULL, '2026-04-09 16:36:03', '2026-04-09 16:36:03'),
(17, 1572, '2026-04-16', '2025', '2026-04-16', 15.00, 550000.00, '[TIPO: parciales] pago 15 dias de vacaciones 2025', NULL, '2026-04-16 19:07:33', '2026-04-16 19:07:33'),
(18, 1515, '2026-04-22', '2025', '2026-04-22', 21.00, 641470.00, '[TIPO: tomadas] pago periodo 2025', NULL, '2026-04-22 12:42:29', '2026-04-22 12:42:29'),
(19, 1450, '2026-05-05', '2026', '2026-05-05', 11.00, 343300.00, '[TIPO: parciales] pago 11 dias de vacaciones se toma 10 dias', NULL, '2026-05-05 19:25:49', '2026-05-05 19:25:49'),
(20, 1539, '2026-05-18', '2026', '2026-05-18', 15.00, 593750.00, '[TIPO: tomadas] pago de 2 semanas de vacaciones periodo 2026', NULL, '2026-05-18 20:26:10', '2026-05-18 20:26:10'),
(21, 1419, '2026-06-05', '2026', '2026-06-05', 21.00, 650864.00, '[TIPO: tomadas] pago vacaciones periodo 2026', NULL, '2026-06-05 14:30:25', '2026-06-05 14:30:25'),
(22, 1453, '2026-06-30', '2025', '2026-06-30', 21.00, 607664.00, '{\"TIPO\":\"paid\",\"observacion\":\"pago periodo 2025\"}', NULL, '2026-06-30 19:11:51', '2026-06-30 19:11:51');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `audit_log`
--
ALTER TABLE `audit_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_action` (`action`),
  ADD KEY `idx_created` (`created_at`);

--
-- Indices de la tabla `employees`
--
ALTER TABLE `employees`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `rut` (`rut`),
  ADD KEY `idx_rut` (`rut`),
  ADD KEY `idx_active` (`is_active`);

--
-- Indices de la tabla `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD KEY `idx_username` (`username`);

--
-- Indices de la tabla `vacation_payments`
--
ALTER TABLE `vacation_payments`
  ADD PRIMARY KEY (`id`),
  ADD KEY `employee_id` (`employee_id`),
  ADD KEY `created_by` (`created_by`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `audit_log`
--
ALTER TABLE `audit_log`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=26;

--
-- AUTO_INCREMENT de la tabla `employees`
--
ALTER TABLE `employees`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=1610;

--
-- AUTO_INCREMENT de la tabla `users`
--
ALTER TABLE `users`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `vacation_payments`
--
ALTER TABLE `vacation_payments`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=23;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `vacation_payments`
--
ALTER TABLE `vacation_payments`
  ADD CONSTRAINT `vacation_payments_ibfk_1` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`),
  ADD CONSTRAINT `vacation_payments_ibfk_2` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE SET NULL;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
