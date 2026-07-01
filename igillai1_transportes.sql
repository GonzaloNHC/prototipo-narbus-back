-- phpMyAdmin SQL Dump
-- version 5.2.2
-- https://www.phpmyadmin.net/
--
-- Servidor: localhost:3306
-- Tiempo de generación: 30-06-2026 a las 15:46:01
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
-- Base de datos: `igillai1_transportes`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cotizaciones`
--

CREATE TABLE `cotizaciones` (
  `id` int(11) NOT NULL,
  `numero` varchar(20) NOT NULL,
  `cliente_nombre` varchar(150) DEFAULT NULL,
  `cliente_rut` varchar(20) DEFAULT NULL,
  `cliente_direccion` varchar(200) DEFAULT NULL,
  `cliente_correo` varchar(100) DEFAULT NULL,
  `detalle` text DEFAULT NULL,
  `cantidad` int(11) DEFAULT 1,
  `fecha_salida` date DEFAULT NULL,
  `fecha_regreso` date DEFAULT NULL,
  `valor_unitario` int(11) DEFAULT NULL,
  `valor_total` int(11) DEFAULT NULL,
  `created_at` datetime DEFAULT current_timestamp(),
  `created_by` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Volcado de datos para la tabla `cotizaciones`
--

INSERT INTO `cotizaciones` (`id`, `numero`, `cliente_nombre`, `cliente_rut`, `cliente_direccion`, `cliente_correo`, `detalle`, `cantidad`, `fecha_salida`, `fecha_regreso`, `valor_unitario`, `valor_total`, `created_at`, `created_by`) VALUES
(14, 'COT-0500', 'CORPORACION EDUCACIONAL SALVADOR', '65.114.858- 8', 'PEDRO DE VALDIVIA 0709', 'fernandovegaalarcon@gmail.com', 'Servicio solo entrega y retiro hacia Ancud', 1, '2026-03-25', '2026-03-29', 2400000, 2400000, '2026-03-11 17:36:31', 3),
(15, 'COT-0501', 'Inia Carillanca', '61.312.000-9', '', 'doris.soto@inia.cl', 'Servicio especial Temuco-Valparaiso-Temuco a realizar en bus tipo pullman para 46 pasajeros', 1, '2026-04-21', '2026-04-25', 4900000, 4900000, '2026-03-26 14:58:18', 3),
(16, 'COT-0502', 'SOC COLEGIO ALEMAN DE TEMUCO', '80.899.200-0', '', 'ebustos@dstemuco.cl', 'Servicio Traslado Temuco-Santiago-Temuco a realizar en bus salon cama para 43 pasajeros, servicio de entrega y retiro de pasajeros', 1, '2026-05-27', '2026-05-30', 2980000, 2980000, '2026-04-17 08:19:33', 3),
(17, 'COT-0503', 'Universidad Autónoma de Chile', '71.633.300-0', '', 'nelida.reyes@uautonoma.cl', 'Servicio especial Temuco-Santiago-Temuco a efectuar en bus salon cama para 43 pasajeros', 1, '2026-10-20', '2026-10-21', 2400000, 2400000, '2026-05-18 13:11:32', 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `historial_pagos`
--

CREATE TABLE `historial_pagos` (
  `id` int(11) NOT NULL,
  `viaje_id` int(11) NOT NULL,
  `monto` int(11) NOT NULL,
  `fecha` date NOT NULL,
  `forma_pago` varchar(50) DEFAULT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `comprobante` longtext DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Volcado de datos para la tabla `historial_pagos`
--

INSERT INTO `historial_pagos` (`id`, `viaje_id`, `monto`, `fecha`, `forma_pago`, `usuario_id`, `created_at`, `comprobante`) VALUES
(3, 2, 200000, '2025-12-23', 'transferencia', NULL, '2026-01-26 14:03:01', NULL),
(4, 2, 360000, '2025-12-24', 'transferencia', NULL, '2026-01-26 14:05:57', NULL),
(5, 2, 840000, '2026-01-22', 'transferencia', NULL, '2026-01-26 14:36:47', NULL),
(6, 6, 1400000, '2026-01-22', 'transferencia', NULL, '2026-01-26 14:37:16', NULL),
(7, 5, 1100000, '2026-01-26', 'transferencia', NULL, '2026-01-27 23:37:40', NULL),
(8, 3, 400000, '2026-02-26', 'Liberado - Autoriza: Freddy Albornoz Autoriza', NULL, '2026-02-26 18:35:20', NULL),
(9, 7, 400000, '2026-02-03', 'transferencia', NULL, '2026-03-19 19:24:13', NULL),
(10, 4, 400000, '2026-02-03', 'transferencia', NULL, '2026-03-19 19:24:28', NULL),
(11, 10, 2900000, '2026-04-22', 'transferencia', NULL, '2026-04-23 16:31:04', NULL),
(12, 12, 1200000, '2026-05-14', 'transferencia', NULL, '2026-05-18 18:51:57', NULL),
(13, 11, 1200000, '2026-05-14', 'transferencia', NULL, '2026-05-18 18:52:12', NULL),
(14, 17, 740000, '2026-06-03', 'transferencia', NULL, '2026-06-03 16:22:03', NULL),
(15, 9, 300000, '2026-03-24', 'transferencia', NULL, '2026-06-03 16:25:19', NULL),
(16, 9, 690000, '2026-03-26', 'transferencia', NULL, '2026-06-03 16:25:43', NULL),
(17, 9, 110000, '2026-03-26', 'transferencia', NULL, '2026-06-03 16:25:51', NULL),
(18, 13, 345000, '2026-05-18', 'transferencia', NULL, '2026-06-03 16:27:55', NULL),
(19, 13, 345000, '2026-05-27', 'transferencia', NULL, '2026-06-03 16:28:20', NULL),
(20, 16, 890000, '2026-06-03', 'transferencia', NULL, '2026-06-03 16:34:20', NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `instituciones`
--

CREATE TABLE `instituciones` (
  `id` int(11) NOT NULL,
  `nombre` varchar(200) NOT NULL,
  `rut` varchar(20) DEFAULT NULL,
  `telefono` varchar(20) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `instituciones`
--

INSERT INTO `instituciones` (`id`, `nombre`, `rut`, `telefono`, `created_at`, `updated_at`) VALUES
(1, 'Vanesa Pitriqueo', '19792313-K', '+56 9 3209 3334', '2026-01-25 00:41:36', '2026-01-25 00:41:36'),
(2, 'Grupo Guias de Scouts Barnabitas', '70.022.230-6', '975493877', '2026-01-25 00:42:09', '2026-01-25 00:42:09'),
(3, 'Transportes Rioja Ltda.', '77.125.610-9', '982885396', '2026-01-26 12:21:09', '2026-01-26 12:21:09'),
(4, 'EuroBus Ltda.(ETM)', '76.305.760-7', '998728734', '2026-01-26 12:24:06', '2026-01-26 12:24:06'),
(5, 'Corporacion Educacional Salvador', '65.114.858-8', '981517766', '2026-03-11 20:33:04', '2026-06-03 17:35:58'),
(6, 'Club AB temuco femenino', '65.183.032-K', '+56 9 5699 2717', '2026-03-19 19:07:07', '2026-03-19 19:08:18'),
(7, 'Inia Carillanca', '61.312.000-9', '', '2026-03-26 17:57:06', '2026-03-26 17:57:06'),
(8, 'Soc.Colegio Aleman Temuco', '80.899.200-0', '', '2026-04-17 12:17:00', '2026-06-03 17:36:47'),
(9, 'Cesar Ojeda Aroca', '12.709.471-3', '', '2026-05-19 14:55:03', '2026-06-03 17:35:36'),
(10, 'Fundacion Educacional Pueblo Nuevo', '65.155.952-9', '982365403', '2026-05-25 14:38:14', '2026-06-03 17:36:19'),
(11, 'Colegio Greenhouse Temuco', '79.830.810-6', '954154497', '2026-06-03 15:59:15', '2026-06-03 15:59:15');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `login_attempts`
--

CREATE TABLE `login_attempts` (
  `id` int(11) NOT NULL,
  `username` varchar(100) NOT NULL,
  `ip_address` varchar(45) NOT NULL,
  `attempt_time` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `login_attempts`
--

INSERT INTO `login_attempts` (`id`, `username`, `ip_address`, `attempt_time`) VALUES
(46, 'igillai1', '186.189.71.39', '2026-06-23 15:55:43');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `rol` enum('admin','operador') NOT NULL DEFAULT 'operador',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `permisos` varchar(255) DEFAULT 'dashboard,viajes,instituciones,facturacion,cotizaciones,reportes'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `users`
--

INSERT INTO `users` (`id`, `nombre`, `username`, `password`, `rol`, `created_at`, `updated_at`, `permisos`) VALUES
(3, 'Administrador', 'admin', '$2y$10$JA8ehGP3mMcaMMflliKfsOEV9OjnBxmSQbeeOTwehi5DEyfm1mwLW', 'admin', '2026-01-24 22:44:23', '2026-02-26 20:09:30', 'dashboard,instituciones,viajes,facturacion,cotizaciones,reportes'),
(4, 'Alejandro Guarda Oviedo', 'ale', '$2y$10$PJmxEnxKCAWUmNc78ZndDevahesk03jdnqBurw7EfQ9FcuMOpDL7u', 'admin', '2026-01-25 00:35:45', '2026-01-25 00:35:45', 'dashboard,viajes,instituciones,facturacion,cotizaciones,reportes'),
(5, 'Katherina Almendra', 'kalmendra', '$2y$10$0mtdO.sUWMCSTZSXGptwjOGtHqp1De0e8vixnhHV.beA8i/giJRym', 'operador', '2026-02-26 20:18:45', '2026-02-26 20:18:45', 'dashboard,instituciones,viajes,facturacion,cotizaciones,reportes');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `viajes`
--

CREATE TABLE `viajes` (
  `id` int(11) NOT NULL,
  `numero` int(11) NOT NULL,
  `valor` int(11) NOT NULL DEFAULT 0,
  `institucion` varchar(200) NOT NULL,
  `servicio` varchar(255) NOT NULL,
  `fecha_salida` date NOT NULL,
  `hora_salida` time DEFAULT NULL,
  `fecha_regreso` date DEFAULT NULL,
  `hora_regreso` time DEFAULT NULL,
  `detalles` text DEFAULT NULL,
  `estado_pago` enum('pendiente','pagado') DEFAULT 'pendiente',
  `factura` varchar(50) DEFAULT NULL,
  `sin_factura` tinyint(1) DEFAULT 0,
  `fecha_pago` date DEFAULT NULL,
  `forma_pago` varchar(50) DEFAULT NULL,
  `monto_pagado` int(11) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Volcado de datos para la tabla `viajes`
--

INSERT INTO `viajes` (`id`, `numero`, `valor`, `institucion`, `servicio`, `fecha_salida`, `hora_salida`, `fecha_regreso`, `hora_regreso`, `detalles`, `estado_pago`, `factura`, `sin_factura`, `fecha_pago`, `forma_pago`, `monto_pagado`, `created_at`, `updated_at`) VALUES
(2, 1, 1400000, 'Grupo Guias de Scouts Barnabitas', 'Santiago-Los Juanes', '2026-01-23', '21:00:00', NULL, NULL, '', 'pagado', '', 1, '2026-01-22', 'transferencia', 1400000, '2026-01-26 14:02:49', '2026-01-26 14:36:47'),
(3, 2, 400000, 'Vanesa Pitriqueo', 'Tco-COncepcion', '2026-01-24', '07:00:00', '2026-01-24', '16:00:00', '', '', '', 0, '2026-02-26', 'Liberado - Autoriza: Freddy Albornoz Autoriza', 400000, '2026-01-26 14:31:13', '2026-02-26 18:35:20'),
(4, 3, 400000, 'Transportes Rioja Ltda.', 'Temuco-traiguen', '2026-01-26', '07:00:00', NULL, NULL, '', 'pagado', '439', 0, '2026-02-03', 'transferencia', 400000, '2026-01-26 14:31:43', '2026-03-19 19:32:12'),
(5, 4, 1100000, 'EuroBus Ltda.(ETM)', 'Temuco-Puerto Montt', '2026-01-26', '10:00:00', NULL, NULL, '', 'pagado', '438', 0, '2026-01-26', 'transferencia', 1100000, '2026-01-26 14:32:47', '2026-01-27 23:37:40'),
(6, 5, 1400000, 'Grupo Guias de Scouts Barnabitas', 'Los Juanes-Santiago', '2026-01-30', '21:00:00', NULL, NULL, '', 'pagado', '', 1, '2026-01-22', 'transferencia', 1400000, '2026-01-26 14:33:56', '2026-01-26 14:37:16'),
(7, 6, 400000, 'Transportes Rioja Ltda.', 'Traiguen-Tco', '2026-01-31', '08:00:00', NULL, NULL, 'Salida desde colegio la providencia', 'pagado', '439', 0, '2026-03-19', 'transferencia', 400000, '2026-01-29 12:02:01', '2026-03-19 19:32:00'),
(9, 7, 1100000, 'Club AB temuco femenino', 'TEMUCO-ANCUD-TEMUCO', '2026-03-21', '00:30:00', '2026-03-21', '19:00:00', '[CT:Felipe Beroíza +56988371623] Hora de salida 00:45 am\nLugar de salida Shell de Caupolicán esquina B.Ohiggins\ndestino: Gimnasio fiscal de Ancud, Arturo Prat 365)\nHora de regreso 17;40 aprox.\nCantidad de pasajeros 60 personas', 'pagado', '', 0, '2026-03-26', 'transferencia', 1100000, '2026-03-18 18:15:26', '2026-06-03 16:25:51'),
(10, 8, 2900000, 'Corporacion Educacional Salvador', 'TEMUCO-ANCUD-TEMUCO', '2026-03-25', '23:00:00', '2026-03-28', '23:30:00', '[CT:Frenando Vega +56 9 8151 7766] CHILOE DIA 1\nLlegada a Ancud, Plaza, Museo regional, Fuerte Español\nExcursión al monumento natural Islotes de Puñihuil y Muelle del Caleuche\n CHILOÉ DIA 2\nVisita a Isla de Aucar, Saltos y cascadas de Tocoihue\nVisita a comuna de Dalcahue\nCHILOE DIA 3\n Visita a Castro,Visita a Chonchi y Huillinco', 'pagado', '440 y 441', 0, '2026-04-22', 'transferencia', 2900000, '2026-03-18 19:04:53', '2026-06-03 17:38:55'),
(11, 9, 1200000, 'Corporacion Educacional Salvador', 'Servicio Especial Temuco Lota', '2026-05-16', '04:00:00', '2026-05-16', '19:00:00', '[CT:fernando Vega fono +56 9 8151 7766] servicio especial salida desde colegio Carlos Condel ubicado en avenida pedro de valdivia con calle España', 'pagado', '442', 0, '2026-05-14', 'transferencia', 1200000, '2026-05-15 21:40:46', '2026-06-03 17:38:44'),
(12, 10, 1200000, 'Corporacion Educacional Salvador', 'Servicio Especial Temuco Lota', '2026-05-16', '04:00:00', '2026-01-16', '19:00:00', '[CT:fernando Vega fono +56 9 8151 7766] servicio especial salida desde colegio Carlos Condel ubicado en avenida pedro de valdivia con calle España', 'pagado', '443', 0, '2026-05-14', 'transferencia', 1200000, '2026-05-15 21:43:34', '2026-06-03 17:38:36'),
(13, 11, 690000, 'Cesar Ojeda Aroca', 'servicio especial TEMUCO-PUCON', '2026-05-27', '08:00:00', '2026-05-27', '19:00:00', '[CT:974358695] servicio temuco-pucon bosque encantado salida desde Escuela Municipal El Trencito – Temuco. Antonio Varas #1415, esquina Matta, sector San Antonio', 'pagado', '', 0, '2026-05-27', 'transferencia', 690000, '2026-05-19 14:57:48', '2026-06-03 17:38:31'),
(14, 12, 2300000, 'Soc.Colegio Aleman Temuco', 'servicio Temuco Pto Varas temuco', '2026-05-14', '08:00:00', '2026-05-16', '18:00:00', 'servicio especial con traslados en destino colegio aleman', 'pendiente', '445', 0, NULL, '', 0, '2026-05-25 14:30:03', '2026-06-03 17:38:50'),
(15, 13, 2980000, 'Soc.Colegio Aleman Temuco', 'servicio directo a stgo', '2026-05-27', '11:00:00', '2026-05-30', '11:00:00', '•	Ida: Miércoles 27 de mayo, a las 11:15 horas, desde el Colegio Alemán de Temuco.- El destino es el Hotel Ibis Santiago Las Condes (O´connell 165, Las Condes). regreso sabado 30 a tco', 'pendiente', '446', 0, NULL, '', 0, '2026-05-25 14:33:54', '2026-06-03 17:38:25'),
(16, 14, 890000, 'Fundacion Educacional Pueblo Nuevo', 'servicio especial Temuco-Valdivia-Temuco', '2026-05-28', '06:30:00', '2026-05-28', '17:00:00', '[CT:Gonzalo rojas 982365403] servicio a valdivia niebla a disposicion de colegio', 'pagado', '444', 0, '2026-06-03', 'transferencia', 890000, '2026-05-25 14:40:22', '2026-06-03 17:38:16'),
(17, 15, 740000, 'Corporacion Educacional Salvador', 'servicio especial temuco-Mehuin-Temuco', '2026-06-01', '07:00:00', '2026-06-01', '17:00:00', '', 'pagado', '447', 0, '2026-06-03', 'transferencia', 740000, '2026-06-02 18:35:39', '2026-06-03 17:38:08'),
(18, 16, 1400000, 'Colegio Greenhouse Temuco', 'Servicio Temuco-Santiago solo ida', '2026-06-04', '07:30:00', NULL, NULL, '[CT:Miguel Olave, Fono 954154497] •	07:30 hrs. Salida de la delegación desde Greenhouse School, Inés de Suárez 1500, Temuco. \n•	17:30 hrs. Arribo al colegio San José de Chicureo, Av. San José 14531, Piedra Roja, Chicureo.', 'pendiente', NULL, 0, NULL, NULL, 0, '2026-06-03 16:01:02', '2026-06-03 16:15:22'),
(19, 17, 1400000, 'Colegio Greenhouse Temuco', 'Servicio Temuco-Santiago solo ida', '2026-06-04', '07:30:00', NULL, NULL, '[CT:Miguel Olave, Fono 954154497] •	07:30 hrs. Salida de la delegación desde Greenhouse School, Inés de Suárez 1500, Temuco. \n•	17:30 hrs. Arribo al colegio San José de Chicureo, Av. San José 14531, Piedra Roja, Chicureo.', 'pendiente', NULL, 0, NULL, NULL, 0, '2026-06-03 16:01:53', '2026-06-03 16:15:18'),
(20, 18, 200000, 'Colegio Greenhouse Temuco', 'traslado en stgo segun detalle', '2026-06-05', '08:30:00', '2026-06-05', '13:00:00', '[CT:Miguel Olave, Fono 954154497] Viernes 05 junio\n•	09:00 hrs. Bus en colegio San José de Chicureo. Tour a Mall Sports, Las Condes\n•	13:00 hrs. Regreso al colegio San José.', 'pendiente', NULL, 0, NULL, NULL, 0, '2026-06-03 16:16:16', '2026-06-03 16:16:16'),
(21, 19, 200000, 'Colegio Greenhouse Temuco', 'Servicio Temuco-Santiago solo ida', '2026-06-05', '08:30:00', NULL, NULL, '[CT:Miguel Olave, Fono 954154497] Viernes 05 junio\n•	09:00 hrs. Bus en colegio San José de Chicureo. Tour a Mall Sports, Las Condes\n•	13:00 hrs. Regreso al colegio San José.', 'pendiente', NULL, 0, NULL, NULL, 0, '2026-06-03 16:17:09', '2026-06-03 16:17:09'),
(22, 20, 1400000, 'Colegio Greenhouse Temuco', 'Servicio Santiago Temuco', '2026-06-06', '13:30:00', NULL, NULL, '[CT:Miguel Olave, Fono 954154497] Sábado 06 junio\n•	14:00 hrs. Regreso a Temuco desde el colegio San José de Chicureo. \n•	23:30 hrs. Arribo de la delegación a Greenhouse School.', 'pendiente', NULL, 0, NULL, NULL, 0, '2026-06-03 16:18:01', '2026-06-03 16:18:01'),
(23, 21, 1400000, 'Colegio Greenhouse Temuco', 'Servicio Santiago Temuco', '2026-06-06', '13:30:00', NULL, NULL, '[CT:Miguel Olave, Fono 954154497] Sábado 06 junio\n•	14:00 hrs. Regreso a Temuco desde el colegio San José de Chicureo. \n•	23:30 hrs. Arribo de la delegación a Greenhouse School.', 'pendiente', NULL, 0, NULL, NULL, 0, '2026-06-03 16:18:34', '2026-06-03 16:18:34');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `cotizaciones`
--
ALTER TABLE `cotizaciones`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `numero` (`numero`);

--
-- Indices de la tabla `historial_pagos`
--
ALTER TABLE `historial_pagos`
  ADD PRIMARY KEY (`id`),
  ADD KEY `viaje_id` (`viaje_id`);

--
-- Indices de la tabla `instituciones`
--
ALTER TABLE `instituciones`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_nombre` (`nombre`);

--
-- Indices de la tabla `login_attempts`
--
ALTER TABLE `login_attempts`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_username` (`username`),
  ADD KEY `idx_attempt_time` (`attempt_time`);

--
-- Indices de la tabla `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD KEY `idx_username` (`username`);

--
-- Indices de la tabla `viajes`
--
ALTER TABLE `viajes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_institucion` (`institucion`),
  ADD KEY `idx_fecha_salida` (`fecha_salida`),
  ADD KEY `idx_estado_pago` (`estado_pago`),
  ADD KEY `idx_numero` (`numero`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `cotizaciones`
--
ALTER TABLE `cotizaciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- AUTO_INCREMENT de la tabla `historial_pagos`
--
ALTER TABLE `historial_pagos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- AUTO_INCREMENT de la tabla `instituciones`
--
ALTER TABLE `instituciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `login_attempts`
--
ALTER TABLE `login_attempts`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=47;

--
-- AUTO_INCREMENT de la tabla `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `viajes`
--
ALTER TABLE `viajes`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=24;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `historial_pagos`
--
ALTER TABLE `historial_pagos`
  ADD CONSTRAINT `historial_pagos_ibfk_1` FOREIGN KEY (`viaje_id`) REFERENCES `viajes` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
