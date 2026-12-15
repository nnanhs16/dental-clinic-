-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Máy chủ: 127.0.0.1
-- Thời gian đã tạo: Th12 15, 2026 lúc 07:36 PM
-- Phiên bản máy phục vụ: 10.4.32-MariaDB
-- Phiên bản PHP: 8.1.25

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Cơ sở dữ liệu: `dental_clinic`
--

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `administrative_records`
--

CREATE TABLE `administrative_records` (
  `id` bigint(20) NOT NULL,
  `record_code` varchar(30) NOT NULL,
  `title` varchar(200) NOT NULL,
  `record_type` varchar(50) NOT NULL,
  `employee_id` bigint(20) DEFAULT NULL,
  `effective_date` date DEFAULT NULL,
  `expiry_date` date DEFAULT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'ACTIVE',
  `content` longtext NOT NULL,
  `created_by` bigint(20) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `admin_audit`
--

CREATE TABLE `admin_audit` (
  `id` bigint(20) NOT NULL,
  `occurred_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `user_id` bigint(20) DEFAULT NULL,
  `action` varchar(80) NOT NULL,
  `outcome` varchar(10) NOT NULL,
  `target` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `admin_audit`
--

INSERT INTO `admin_audit` (`id`, `occurred_at`, `user_id`, `action`, `outcome`, `target`) VALUES
(1, '2026-12-14 09:00:50.230956', 8, 'login', 'OK', NULL),
(2, '2026-12-14 09:01:32.749464', 8, 'logout', 'OK', NULL),
(3, '2026-12-14 09:01:47.421986', 9, 'login', 'OK', NULL),
(4, '2026-12-14 09:13:38.646306', 9, 'login', 'OK', NULL),
(5, '2026-12-14 09:13:57.848726', 9, 'logout', 'OK', NULL),
(6, '2026-12-14 09:14:03.697331', 7, 'login', 'OK', NULL),
(7, '2026-12-14 10:43:12.497339', 9, 'login', 'OK', NULL),
(8, '2026-12-14 10:43:19.533586', 9, 'logout', 'OK', NULL),
(9, '2026-12-14 10:43:23.765458', 7, 'login', 'OK', NULL),
(10, '2026-12-14 10:50:04.883413', 7, 'login', 'OK', NULL),
(11, '2026-12-14 10:55:23.189054', 7, 'login', 'OK', NULL),
(12, '2026-12-14 10:56:02.512495', 7, 'login', 'OK', NULL),
(13, '2026-12-14 11:00:34.977944', 7, 'login', 'OK', NULL),
(14, '2026-12-14 11:04:54.412396', 7, 'login', 'OK', NULL),
(15, '2026-12-14 11:07:09.187953', 7, 'login', 'OK', NULL),
(16, '2026-12-14 11:11:20.093992', 7, 'login', 'OK', NULL),
(17, '2026-12-14 11:15:39.697684', 7, 'login', 'OK', NULL),
(18, '2026-12-14 11:16:55.247640', 7, 'login', 'OK', NULL),
(19, '2026-12-14 11:25:54.398762', 7, 'login', 'OK', NULL),
(20, '2026-12-14 11:27:05.810415', 7, 'login', 'OK', NULL),
(21, '2026-12-14 11:27:27.989231', 7, 'create_review', 'OK', NULL),
(22, '2026-12-14 11:28:50.188146', 7, 'login', 'OK', NULL),
(23, '2026-12-14 15:28:54.235539', 7, 'login', 'OK', NULL),
(24, '2026-12-14 15:29:33.406597', 7, 'logout', 'OK', NULL),
(25, '2026-12-14 15:29:41.001569', 8, 'login', 'OK', NULL),
(26, '2026-12-14 15:30:00.535403', 8, 'doctor_update_appointment_status', 'OK', NULL),
(27, '2026-12-14 15:31:24.880864', 8, 'logout', 'OK', NULL),
(28, '2026-12-14 15:31:49.115353', 10, 'login', 'OK', NULL),
(29, '2026-12-14 15:32:44.867387', 10, 'logout', 'OK', NULL),
(30, '2026-12-14 15:50:00.381716', 10, 'login', 'OK', NULL),
(31, '2026-12-14 16:08:44.110837', NULL, 'login', 'DENIED', NULL),
(32, '2026-12-14 16:09:03.801583', NULL, 'login', 'DENIED', NULL),
(33, '2026-12-14 16:09:15.006844', 10, 'login', 'OK', NULL),
(34, '2026-12-14 16:26:42.479489', 10, 'login', 'OK', NULL),
(35, '2026-12-14 16:37:46.834056', 8, 'login', 'OK', NULL),
(36, '2026-12-14 16:43:59.572079', 8, 'logout', 'OK', NULL),
(37, '2026-12-14 16:44:02.192900', 8, 'login', 'OK', NULL),
(38, '2026-12-14 16:44:21.674803', 8, 'login', 'OK', NULL),
(39, '2026-12-14 16:50:58.115397', 8, 'login', 'OK', NULL),
(40, '2026-12-14 16:53:30.870306', 8, 'logout', 'OK', NULL),
(41, '2026-12-14 16:53:44.651744', 10, 'login', 'OK', NULL),
(42, '2026-12-14 17:03:50.345700', 3, 'login', 'OK', NULL),
(43, '2026-12-14 17:04:20.983329', 3, 'logout', 'OK', NULL),
(44, '2026-12-14 17:04:40.101847', 10, 'login', 'OK', NULL),
(45, '2026-12-14 17:05:17.409344', 10, 'assistant_create_support_log', 'OK', NULL),
(46, '2026-12-14 17:05:33.443209', 10, 'logout', 'OK', NULL),
(47, '2026-12-14 17:05:43.006701', 3, 'login', 'OK', NULL),
(48, '2026-12-14 17:05:57.404110', 3, 'doctor_update_appointment_status', 'OK', NULL),
(49, '2026-12-14 17:06:19.352972', 3, 'logout', 'OK', NULL),
(50, '2026-12-14 17:24:41.032167', 10, 'login', 'OK', NULL),
(51, '2026-12-14 17:27:40.959821', NULL, 'login', 'DENIED', NULL),
(52, '2026-12-14 17:27:45.902031', 10, 'login', 'OK', NULL),
(53, '2026-12-14 17:27:52.004406', 10, 'logout', 'OK', NULL),
(54, '2026-12-14 17:27:59.919284', 8, 'login', 'OK', NULL),
(55, '2026-12-14 17:53:03.708304', 10, 'login', 'OK', NULL),
(56, '2026-12-14 17:53:34.960587', 10, 'assistant_create_equipment_report', 'OK', NULL),
(57, '2026-12-14 17:54:51.710143', 10, 'assistant_create_equipment_handover', 'OK', NULL),
(58, '2026-12-14 17:56:11.450193', 10, 'assistant_create_supply_report', 'OK', NULL),
(59, '2026-12-14 18:04:51.680541', 7, 'login', 'OK', NULL),
(60, '2026-12-14 18:05:18.739948', 7, 'logout', 'OK', NULL),
(61, '2026-12-14 18:05:26.650911', 8, 'login', 'OK', NULL),
(62, '2026-12-14 18:37:56.246490', 8, 'login', 'OK', NULL),
(63, '2026-12-14 18:39:03.494311', 8, 'logout', 'OK', NULL),
(64, '2026-12-14 18:39:24.226252', 10, 'login', 'OK', NULL),
(65, '2026-12-14 18:44:40.728381', 10, 'login', 'OK', NULL),
(66, '2026-12-14 18:50:01.704088', 10, 'assistant_create_equipment_handover', 'OK', NULL),
(67, '2026-12-14 18:51:03.865447', 10, 'login', 'OK', NULL),
(68, '2026-12-14 19:00:16.869048', 10, 'login', 'OK', NULL),
(69, '2026-12-14 19:07:38.540061', 10, 'login', 'OK', NULL),
(70, '2026-12-14 19:11:55.173026', 10, 'logout', 'OK', NULL),
(71, '2026-12-14 19:12:03.169790', 8, 'login', 'OK', NULL),
(72, '2026-12-14 19:12:16.974501', 8, 'doctor_update_medical_record', 'OK', NULL),
(73, '2026-12-14 19:12:35.536996', 8, 'logout', 'OK', NULL),
(74, '2026-12-14 19:13:00.522738', 10, 'login', 'OK', NULL),
(75, '2026-12-14 22:19:31.737384', 11, 'login', 'OK', NULL),
(76, '2026-12-14 22:24:27.993480', 11, 'logout', 'OK', NULL),
(77, '2026-12-14 22:24:50.060618', 12, 'login', 'OK', NULL),
(78, '2026-12-14 23:10:50.336202', 10, 'login', 'OK', NULL),
(79, '2026-12-14 23:33:06.346489', 12, 'login', 'OK', NULL),
(80, '2026-12-14 23:33:57.950177', 11, 'login', 'OK', NULL),
(81, '2026-12-14 23:46:04.104447', 12, 'login', 'OK', NULL),
(82, '2026-12-14 23:48:42.117221', 11, 'login', 'OK', NULL),
(83, '2026-12-14 23:50:06.013355', NULL, 'login', 'DENIED', NULL),
(84, '2026-12-14 23:50:12.696445', 8, 'login', 'OK', NULL),
(85, '2026-12-14 23:52:30.702622', 8, 'doctor_create_medical_record', 'OK', NULL),
(86, '2026-12-14 23:54:07.369997', 10, 'login', 'OK', NULL),
(87, '2026-12-14 23:55:37.169982', NULL, 'login', 'DENIED', NULL),
(88, '2026-12-14 23:55:47.132161', 10, 'login', 'OK', NULL),
(89, '2026-12-15 00:11:57.537784', 10, 'login', 'OK', NULL),
(90, '2026-12-15 00:22:17.202405', 7, 'login', 'OK', NULL),
(91, '2026-12-15 00:22:51.150525', 7, 'logout', 'OK', NULL),
(92, '2026-12-15 15:48:38.552176', NULL, 'login', 'DENIED', NULL),
(93, '2026-12-15 15:53:50.773347', NULL, 'login', 'DENIED', NULL),
(94, '2026-12-15 16:46:07.892675', 13, 'login', 'OK', NULL),
(95, '2026-12-15 16:50:02.222025', 13, 'logout', 'OK', NULL),
(96, '2026-12-15 17:15:42.762513', 13, 'login', 'OK', NULL),
(97, '2026-12-15 17:28:56.859550', 13, 'login', 'OK', NULL),
(98, '2026-12-15 17:32:53.997398', 8, 'login', 'OK', NULL),
(99, '2026-12-15 17:33:39.617234', 10, 'login', 'OK', NULL),
(100, '2026-12-15 17:34:07.548678', 7, 'login', 'OK', NULL),
(101, '2026-12-15 17:43:58.429426', 13, 'login', 'OK', NULL),
(102, '2026-12-15 18:03:17.973955', NULL, 'demo_seed', 'OK', 'MOD10-MOD11 sample data'),
(103, '2026-12-15 18:05:01.265980', NULL, 'login', 'DENIED', NULL),
(104, '2026-12-15 18:11:12.365419', 14, 'login', 'OK', NULL),
(105, '2026-12-15 18:11:21.513471', 14, 'logout', 'OK', NULL),
(106, '2026-12-15 18:11:32.813415', 15, 'login', 'OK', NULL),
(107, '2026-12-15 18:11:32.942888', 15, 'admin_dashboard', 'OK', NULL),
(108, '2026-12-15 18:11:39.654613', 15, 'admin_accounts', 'OK', NULL),
(109, '2026-12-15 18:11:46.842993', 15, 'admin_catalog', 'OK', NULL),
(110, '2026-12-15 18:11:49.053487', 15, 'admin_backups', 'OK', NULL),
(111, '2026-12-15 18:11:49.973871', 15, 'admin_sessions', 'OK', NULL),
(112, '2026-12-15 18:11:50.861106', 15, 'admin_backups', 'OK', NULL),
(113, '2026-12-15 18:11:53.296299', 15, 'admin_backups', 'OK', NULL),
(114, '2026-12-15 18:11:54.661620', 15, 'admin_sessions', 'OK', NULL),
(115, '2026-12-15 18:12:03.602599', 15, 'admin_backups', 'OK', NULL),
(116, '2026-12-15 18:12:06.727942', 15, 'admin_catalog', 'OK', NULL),
(117, '2026-12-15 18:12:07.721462', 15, 'admin_settings', 'OK', NULL),
(118, '2026-12-15 18:12:08.451967', 15, 'admin_accounts', 'OK', NULL),
(119, '2026-12-15 18:12:09.264326', 15, 'admin_dashboard', 'OK', NULL),
(120, '2026-12-15 18:12:09.873012', 15, 'admin_dashboard', 'OK', NULL),
(121, '2026-12-15 18:12:10.664032', 15, 'admin_dashboard', 'OK', NULL),
(122, '2026-12-15 18:12:13.514311', 15, 'admin_dashboard', 'OK', NULL),
(123, '2026-12-15 18:12:14.010383', 15, 'admin_dashboard', 'OK', NULL),
(124, '2026-12-15 18:12:14.837151', 15, 'admin_accounts', 'OK', NULL),
(125, '2026-12-15 18:12:15.455973', 15, 'admin_settings', 'OK', NULL),
(126, '2026-12-15 18:12:17.311540', 15, 'admin_catalog', 'OK', NULL),
(127, '2026-12-15 18:12:24.729603', 15, 'admin_backups', 'OK', NULL),
(128, '2026-12-15 18:12:33.293209', 15, 'admin_backups', 'OK', NULL),
(129, '2026-12-15 18:12:34.422476', 15, 'admin_accounts', 'OK', NULL),
(130, '2026-12-15 18:12:52.518106', 15, 'admin_settings', 'OK', NULL),
(131, '2026-12-15 18:12:53.167392', 15, 'admin_catalog', 'OK', NULL),
(132, '2026-12-15 18:12:54.577454', 15, 'admin_backups', 'OK', NULL);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `admin_catalog`
--

CREATE TABLE `admin_catalog` (
  `id` int(11) NOT NULL,
  `category` varchar(40) NOT NULL,
  `label` varchar(100) NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `admin_catalog`
--

INSERT INTO `admin_catalog` (`id`, `category`, `label`, `is_active`) VALUES
(1, 'Vị trí tuyển dụng', 'Phụ tá nha khoa', 1),
(2, 'Vị trí tuyển dụng', 'Lễ tân', 1),
(3, 'Phòng phỏng vấn', 'Phòng demo A', 1),
(4, 'Phòng phỏng vấn', 'Phòng demo B', 1),
(5, 'Vị trí tuyển dụng', 'Bác sĩ nha khoa', 1);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `admin_login_guard`
--

CREATE TABLE `admin_login_guard` (
  `user_id` bigint(20) NOT NULL,
  `failures` int(11) NOT NULL,
  `window_started_at` datetime(6) NOT NULL,
  `locked_until` datetime(6) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `admin_permissions`
--

CREATE TABLE `admin_permissions` (
  `user_id` bigint(20) NOT NULL,
  `permission_code` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `admin_settings`
--

CREATE TABLE `admin_settings` (
  `setting_key` varchar(40) NOT NULL,
  `setting_value` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `admin_settings`
--

INSERT INTO `admin_settings` (`setting_key`, `setting_value`) VALUES
('backup_hour', -1),
('catalog_page_size', 100),
('login_attempt_limit', 5),
('login_lock_minutes', 15),
('password_min_length', 8),
('session_minutes', 480);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `appointments`
--

CREATE TABLE `appointments` (
  `id` bigint(20) NOT NULL,
  `service_name` varchar(150) NOT NULL,
  `appointment_datetime` datetime(6) NOT NULL,
  `reason` longtext NOT NULL,
  `status` varchar(20) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `doctor_id` bigint(20) NOT NULL,
  `patient_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `appointments`
--

INSERT INTO `appointments` (`id`, `service_name`, `appointment_datetime`, `reason`, `status`, `created_at`, `updated_at`, `doctor_id`, `patient_id`) VALUES
(1, 'Khám răng tổng quát', '2026-12-22 03:00:00.000000', 'Kiểm tra sức khỏe răng miệng', 'CANCELLED', '2026-11-24 15:40:34.100609', '2026-11-24 15:43:00.338900', 3, 1),
(2, 'Khám răng tổng quát', '2026-12-03 01:00:00.000000', 'đau răng khôn', 'CANCELLED', '2026-11-28 17:57:56.998637', '2026-11-29 12:27:51.329022', 3, 1),
(3, 'Khám răng tổng quát', '2026-12-05 23:59:43.000000', 'nhổ răng khôn', 'PENDING', '2026-11-29 11:49:30.033736', '2026-12-04 23:59:47.228577', 3, 1),
(4, 'Khám răng tổng quát', '2026-12-06 00:56:31.000000', 'đau răngg', 'PENDING', '2026-11-30 16:18:23.270776', '2026-12-05 00:56:34.218300', 3, 1),
(5, 'Khám răng tổng quát', '2026-12-05 08:00:00.000000', 'đau chân răng', 'PENDING', '2026-12-04 23:36:22.211124', '2026-12-04 23:36:22.211124', 3, 1),
(6, 'Khám răng tổng quát', '2026-12-05 08:00:00.000000', 'đau ẻawn', 'PENDING', '2026-12-04 23:42:41.585632', '2026-12-04 23:42:41.585632', 3, 1),
(7, 'Khám răng tổng quát', '2026-12-06 08:00:00.000000', 'đau chân răng', 'PENDING', '2026-12-05 00:59:41.241597', '2026-12-05 00:59:41.241597', 3, 1),
(8, 'Khám răng tổng quát', '2026-12-23 23:00:00.000000', 'đau răng', 'PENDING', '2026-12-05 01:00:55.800492', '2026-12-05 01:01:48.184444', 3, 1),
(9, 'Khám răng tổng quát', '2026-12-05 08:00:00.000000', 'đau răng khôn', 'PENDING', '2026-12-05 01:36:37.921046', '2026-12-05 03:52:44.169707', 3, 5),
(10, 'Khám răng tổng quát', '2026-12-06 08:00:00.000000', 'đau răngg', 'PENDING', '2026-12-05 04:06:58.081726', '2026-12-05 04:06:58.081726', 3, 5),
(11, 'Khám răng tổng quát', '2026-12-12 08:00:00.000000', 'đau răng khôn', 'PENDING', '2026-12-10 21:26:39.220489', '2026-12-10 21:26:39.220489', 3, 5),
(12, 'Khám răng tổng quát', '2026-12-11 08:00:00.000000', 'đau răng', 'COMPLETED', '2026-12-10 21:31:13.500355', '2026-12-10 21:31:35.934531', 8, 5),
(13, 'Khám răng tổng quát', '2026-12-11 08:00:00.000000', 'đau răng', 'PENDING', '2026-12-10 22:21:51.726230', '2026-12-10 22:21:51.726230', 3, 5),
(14, 'Khám răng tổng quát', '2026-12-14 09:00:00.000000', 'đau răng', 'PENDING', '2026-12-13 02:31:09.553267', '2026-12-13 05:04:07.967568', 3, 5),
(15, 'Khám răng tổng quát', '2026-12-14 08:00:00.000000', 'đau răng', 'CANCELLED', '2026-12-13 05:04:13.623053', '2026-12-13 05:04:23.109694', 3, 5),
(16, 'Khám răng tổng quát', '2026-12-14 08:00:00.000000', 'dau răng', 'COMPLETED', '2026-12-13 05:04:34.361186', '2026-12-14 17:05:57.352661', 3, 5),
(20, 'Khám răng tổng quát', '2026-12-15 08:17:52.837000', 'đau răng', 'CONFIRMED', '2026-12-13 22:00:53.324346', '2026-12-16 01:25:32.938992', 3, 6),
(21, 'Khám răng tổng quát', '2026-12-15 08:00:00.000000', 'đau răng', 'COMPLETED', '2026-12-14 08:18:34.637568', '2026-12-14 15:30:00.486361', 8, 6),
(22, 'Tẩy trắng răng', '2026-12-14 08:00:00.000000', 'lấy cao răng', 'COMPLETED', '2026-12-13 14:56:40.289805', '2026-12-13 15:03:00.894639', 8, 5),
(23, 'Khám răng tổng quát', '2026-12-16 08:00:00.000000', 'Đau răng', 'COMPLETED', '2026-12-13 15:35:21.036360', '2026-12-13 15:35:52.097892', 8, 5),
(24, 'Khám răng tổng quát', '2026-12-17 00:00:00.000000', 'đau răng', 'PENDING', '2026-12-16 01:22:02.776887', '2026-12-16 01:22:02.776887', 3, 6);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_appointment_assignments`
--

CREATE TABLE `assistant_appointment_assignments` (
  `id` bigint(20) NOT NULL,
  `assistant_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) NOT NULL,
  `assigned_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_appointment_assignments`
--

INSERT INTO `assistant_appointment_assignments` (`id`, `assistant_id`, `appointment_id`, `assigned_at`) VALUES
(1, 4, 1, '2026-12-08 02:58:19.401991'),
(2, 10, 16, '2026-12-13 17:44:05.905774');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_equipment_handover`
--

CREATE TABLE `assistant_equipment_handover` (
  `id` bigint(20) NOT NULL,
  `assistant_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) DEFAULT NULL,
  `handover_date` datetime NOT NULL DEFAULT current_timestamp(),
  `receiver_name` varchar(150) NOT NULL,
  `handover_note` text DEFAULT NULL,
  `status` enum('DRAFT','COMPLETED','CANCELLED') NOT NULL DEFAULT 'DRAFT',
  `confirmed_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_equipment_handover`
--

INSERT INTO `assistant_equipment_handover` (`id`, `assistant_id`, `appointment_id`, `handover_date`, `receiver_name`, `handover_note`, `status`, `confirmed_at`, `created_at`) VALUES
(1, 10, NULL, '2026-12-14 17:54:51', 'như', 'bàn giao', 'COMPLETED', '2026-12-14 17:55:05', '2026-12-14 17:54:51'),
(2, 10, NULL, '2026-12-14 18:50:01', 'linh', 'giao ca', 'COMPLETED', '2026-12-14 18:50:09', '2026-12-14 18:50:01');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_equipment_handover_items`
--

CREATE TABLE `assistant_equipment_handover_items` (
  `id` bigint(20) NOT NULL,
  `handover_id` bigint(20) NOT NULL,
  `equipment_name` varchar(150) NOT NULL,
  `quantity` int(11) NOT NULL DEFAULT 1,
  `condition_status` enum('GOOD','NEEDS_CLEANING','DAMAGED','MISSING') NOT NULL DEFAULT 'GOOD',
  `note` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_equipment_handover_items`
--

INSERT INTO `assistant_equipment_handover_items` (`id`, `handover_id`, `equipment_name`, `quantity`, `condition_status`, `note`) VALUES
(1, 1, 'gương, kìm', 2, 'GOOD', ''),
(2, 2, 'Kìm', 1, 'NEEDS_CLEANING', '');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_equipment_reports`
--

CREATE TABLE `assistant_equipment_reports` (
  `id` bigint(20) NOT NULL,
  `assistant_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) DEFAULT NULL,
  `equipment_name` varchar(150) NOT NULL,
  `report_type` enum('MISSING','DAMAGED') NOT NULL,
  `quantity` int(11) NOT NULL DEFAULT 1,
  `description` text NOT NULL,
  `status` enum('PENDING','PROCESSING','RESOLVED','REJECTED') NOT NULL DEFAULT 'PENDING',
  `resolution_note` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_equipment_reports`
--

INSERT INTO `assistant_equipment_reports` (`id`, `assistant_id`, `appointment_id`, `equipment_name`, `report_type`, `quantity`, `description`, `status`, `resolution_note`, `created_at`, `updated_at`) VALUES
(1, 10, NULL, 'Kìm nha khoa', 'MISSING', 1, 'Thiếu', 'PENDING', NULL, '2026-12-14 17:53:34', '2026-12-14 17:53:34');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_preparation_tasks`
--

CREATE TABLE `assistant_preparation_tasks` (
  `id` bigint(20) NOT NULL,
  `assistant_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) DEFAULT NULL,
  `task_name` varchar(200) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'PENDING',
  `note` text DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `updated_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_preparation_tasks`
--

INSERT INTO `assistant_preparation_tasks` (`id`, `assistant_id`, `appointment_id`, `task_name`, `status`, `note`, `created_at`, `updated_at`) VALUES
(1, 4, 1, 'Kiểm tra vệ sinh phòng khám', 'PENDING', NULL, '2026-12-08 02:58:32.444264', '2026-12-08 02:58:32.444264'),
(2, 4, 1, 'Chuẩn bị khay dụng cụ', 'PENDING', NULL, '2026-12-08 02:58:32.444264', '2026-12-08 02:58:32.444264'),
(3, 4, 1, 'Kiểm tra vật tư cần thiết', 'PENDING', NULL, '2026-12-08 02:58:32.444264', '2026-12-08 02:58:32.444264'),
(4, 4, 1, 'Xác nhận phòng khám đã sẵn sàng', 'PENDING', NULL, '2026-12-08 02:58:32.444264', '2026-12-08 02:58:32.444264'),
(5, 10, 16, 'Kiểm tra vệ sinh phòng khám', 'PENDING', NULL, '2026-12-13 18:30:10.222092', '2026-12-13 18:30:10.222092'),
(6, 10, 16, 'Chuẩn bị khay dụng cụ', 'PENDING', NULL, '2026-12-13 18:30:10.222092', '2026-12-13 18:30:10.222092'),
(7, 10, 16, 'Kiểm tra vật tư cần thiết', 'PENDING', NULL, '2026-12-13 18:30:10.222092', '2026-12-13 18:30:10.222092'),
(8, 10, 16, 'Xác nhận phòng khám đã sẵn sàng', 'PENDING', NULL, '2026-12-13 18:30:10.222092', '2026-12-13 18:30:10.222092');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_supply_reports`
--

CREATE TABLE `assistant_supply_reports` (
  `id` bigint(20) NOT NULL,
  `assistant_id` bigint(20) NOT NULL,
  `supply_name` varchar(150) NOT NULL,
  `current_quantity` int(11) NOT NULL DEFAULT 0,
  `minimum_quantity` int(11) NOT NULL DEFAULT 0,
  `requested_quantity` int(11) NOT NULL DEFAULT 0,
  `unit` varchar(30) NOT NULL,
  `report_type` enum('LOW_STOCK','OUT_OF_STOCK','RESTOCK') NOT NULL DEFAULT 'LOW_STOCK',
  `description` text DEFAULT NULL,
  `status` enum('PENDING','PROCESSING','COMPLETED','REJECTED') NOT NULL DEFAULT 'PENDING',
  `resolution_note` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_supply_reports`
--

INSERT INTO `assistant_supply_reports` (`id`, `assistant_id`, `supply_name`, `current_quantity`, `minimum_quantity`, `requested_quantity`, `unit`, `report_type`, `description`, `status`, `resolution_note`, `created_at`, `updated_at`) VALUES
(1, 10, 'kìm', 3, 5, 8, 'chiếc', 'RESTOCK', NULL, 'PENDING', NULL, '2026-12-14 17:56:11', '2026-12-14 17:56:11');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `assistant_support_logs`
--

CREATE TABLE `assistant_support_logs` (
  `id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) NOT NULL,
  `assistant_id` bigint(20) NOT NULL,
  `support_type` varchar(150) NOT NULL,
  `content` text NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `assistant_support_logs`
--

INSERT INTO `assistant_support_logs` (`id`, `appointment_id`, `assistant_id`, `support_type`, `content`, `created_at`) VALUES
(1, 1, 10, 'Chuẩn bị dụng cụ', 'Đã chuẩn bị khay dụng cụ, kiểm tra thiết bị và vệ sinh phòng khám trước khi bác sĩ tiến hành khám.', '2026-12-13 16:11:12.809571'),
(2, 1, 10, 'Chuẩn bị khay dụng cụ.', 'Đã chuẩn bị khay dung cụ', '2026-12-13 16:40:43.187517'),
(3, 16, 10, 'Chuẩn bị dụng cụ', 'Đã chuẩn bị khay dụng cụ, kiểm tra thiết bị và vệ sinh phòng khám trước khi bác sĩ tiến hành khám.', '2026-12-14 17:05:17.370292');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `auth_group`
--

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL,
  `name` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `auth_group_permissions`
--

CREATE TABLE `auth_group_permissions` (
  `id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `auth_permission`
--

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add log entry', 1, 'add_logentry'),
(2, 'Can change log entry', 1, 'change_logentry'),
(3, 'Can delete log entry', 1, 'delete_logentry'),
(4, 'Can view log entry', 1, 'view_logentry'),
(5, 'Can add permission', 2, 'add_permission'),
(6, 'Can change permission', 2, 'change_permission'),
(7, 'Can delete permission', 2, 'delete_permission'),
(8, 'Can view permission', 2, 'view_permission'),
(9, 'Can add group', 3, 'add_group'),
(10, 'Can change group', 3, 'change_group'),
(11, 'Can delete group', 3, 'delete_group'),
(12, 'Can view group', 3, 'view_group'),
(13, 'Can add content type', 4, 'add_contenttype'),
(14, 'Can change content type', 4, 'change_contenttype'),
(15, 'Can delete content type', 4, 'delete_contenttype'),
(16, 'Can view content type', 4, 'view_contenttype'),
(17, 'Can add session', 5, 'add_session'),
(18, 'Can change session', 5, 'change_session'),
(19, 'Can delete session', 5, 'delete_session'),
(20, 'Can view session', 5, 'view_session'),
(21, 'Can add Tài khoản', 6, 'add_user'),
(22, 'Can change Tài khoản', 6, 'change_user'),
(23, 'Can delete Tài khoản', 6, 'delete_user'),
(24, 'Can view Tài khoản', 6, 'view_user'),
(25, 'Can add Bệnh nhân', 7, 'add_patient'),
(26, 'Can change Bệnh nhân', 7, 'change_patient'),
(27, 'Can delete Bệnh nhân', 7, 'delete_patient'),
(28, 'Can view Bệnh nhân', 7, 'view_patient'),
(29, 'Can add Lịch hẹn', 8, 'add_appointment'),
(30, 'Can change Lịch hẹn', 8, 'change_appointment'),
(31, 'Can delete Lịch hẹn', 8, 'delete_appointment'),
(32, 'Can view Lịch hẹn', 8, 'view_appointment'),
(33, 'Can add Dịch vụ', 9, 'add_service'),
(34, 'Can change Dịch vụ', 9, 'change_service'),
(35, 'Can delete Dịch vụ', 9, 'delete_service'),
(36, 'Can view Dịch vụ', 9, 'view_service'),
(37, 'Can add Hồ sơ khám bệnh', 10, 'add_medicalrecord'),
(38, 'Can change Hồ sơ khám bệnh', 10, 'change_medicalrecord'),
(39, 'Can delete Hồ sơ khám bệnh', 10, 'delete_medicalrecord'),
(40, 'Can view Hồ sơ khám bệnh', 10, 'view_medicalrecord'),
(41, 'Can add Đánh giá dịch vụ', 11, 'add_review'),
(42, 'Can change Đánh giá dịch vụ', 11, 'change_review'),
(43, 'Can delete Đánh giá dịch vụ', 11, 'delete_review'),
(44, 'Can view Đánh giá dịch vụ', 11, 'view_review');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `django_admin_log`
--

CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) UNSIGNED NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `django_admin_log`
--

INSERT INTO `django_admin_log` (`id`, `action_time`, `object_id`, `object_repr`, `action_flag`, `change_message`, `content_type_id`, `user_id`) VALUES
(1, '2026-11-24 14:28:10.033761', '1', 'admin - Quản trị hệ thống', 2, '[{\"changed\": {\"fields\": [\"Vai tr\\u00f2\"]}}]', 6, 1),
(2, '2026-11-24 15:37:42.204707', '3', 'doctor01 - Bác sĩ', 1, '[{\"added\": {}}]', 6, 1),
(3, '2026-11-24 15:49:03.954593', '1', 'Khám răng tổng quát', 1, '[{\"added\": {}}]', 9, 1),
(4, '2026-11-24 15:49:34.725670', '2', 'Lấy cao răng', 1, '[{\"added\": {}}]', 9, 1),
(5, '2026-11-24 15:50:29.399619', '3', 'Tẩy trắng răng', 1, '[{\"added\": {}}]', 9, 1),
(6, '2026-11-24 16:02:07.539993', '1', 'Nguyen Van An Updated - 2026-11-24 10:00:00+00:00', 1, '[{\"added\": {}}]', 10, 1),
(7, '2026-11-24 16:42:59.154354', '2', 'patient01 - Bệnh nhân', 2, '[{\"changed\": {\"fields\": [\"password\"]}}]', 6, 1),
(8, '2026-11-24 16:43:28.221163', '2', 'patient01 - Bệnh nhân', 2, '[]', 6, 1);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `django_content_type`
--

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(6, 'accounts', 'user'),
(1, 'admin', 'logentry'),
(8, 'appointments', 'appointment'),
(3, 'auth', 'group'),
(2, 'auth', 'permission'),
(4, 'contenttypes', 'contenttype'),
(10, 'medical_records', 'medicalrecord'),
(7, 'patients', 'patient'),
(11, 'reviews', 'review'),
(9, 'services', 'service'),
(5, 'sessions', 'session');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `django_migrations`
--

CREATE TABLE `django_migrations` (
  `id` int(11) NOT NULL,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2026-11-24 14:07:50.393352'),
(2, 'contenttypes', '0002_remove_content_type_name', '2026-11-24 14:07:50.443391'),
(3, 'auth', '0001_initial', '2026-11-24 14:07:50.639755'),
(4, 'auth', '0002_alter_permission_name_max_length', '2026-11-24 14:07:50.686791'),
(5, 'auth', '0003_alter_user_email_max_length', '2026-11-24 14:07:50.690541'),
(6, 'auth', '0004_alter_user_username_opts', '2026-11-24 14:07:50.694574'),
(7, 'auth', '0005_alter_user_last_login_null', '2026-11-24 14:07:50.698325'),
(8, 'auth', '0006_require_contenttypes_0002', '2026-11-24 14:07:50.699825'),
(9, 'auth', '0007_alter_validators_add_error_messages', '2026-11-24 14:07:50.704339'),
(10, 'auth', '0008_alter_user_username_max_length', '2026-11-24 14:07:50.708838'),
(11, 'auth', '0009_alter_user_last_name_max_length', '2026-11-24 14:07:50.713338'),
(12, 'auth', '0010_alter_group_name_max_length', '2026-11-24 14:07:50.723095'),
(13, 'auth', '0011_update_proxy_permissions', '2026-11-24 14:07:50.730594'),
(14, 'auth', '0012_alter_user_first_name_max_length', '2026-11-24 14:07:50.736847'),
(15, 'accounts', '0001_initial', '2026-11-24 14:07:51.102611'),
(16, 'admin', '0001_initial', '2026-11-24 14:07:51.226498'),
(17, 'admin', '0002_logentry_remove_auto_add', '2026-11-24 14:07:51.232528'),
(18, 'admin', '0003_logentry_add_action_flag_choices', '2026-11-24 14:07:51.237254'),
(19, 'sessions', '0001_initial', '2026-11-24 14:07:51.269367'),
(20, 'patients', '0001_initial', '2026-11-24 15:01:20.251709'),
(21, 'patients', '0002_alter_patient_id', '2026-11-24 15:06:37.394309'),
(22, 'appointments', '0001_initial', '2026-11-24 15:24:44.637572'),
(23, 'services', '0001_initial', '2026-11-24 15:45:35.630051'),
(24, 'medical_records', '0001_initial', '2026-11-24 15:53:12.819590'),
(25, 'reviews', '0001_initial', '2026-11-24 16:05:47.570354');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `django_session`
--

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `django_session`
--

INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`) VALUES
('ebuajewq0epv1dbwq6w8eu4s9hvztuxd', '.eJxVjDsOwjAQBe_iGlnxNzIlPWewdr1rHEC2FCdVxN1JpBTQvpl5m4iwLiWunec4kbgKJS6_G0J6cT0APaE-mkytLvOE8lDkSbu8N-L37XT_Dgr0steWKeTg0diUlMFg0YODbBUPlIwhv0NQQYOH7IDRjXqkwZugWAXSXny-_U04NA:1xVtbf:PXQ_R9NyPmc1r1OiE1rIdraVSo_cgBa9AVOAHdMqZKU', '2026-12-08 16:42:59.177433');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `doctor_profiles`
--

CREATE TABLE `doctor_profiles` (
  `id` bigint(20) NOT NULL,
  `doctor_id` bigint(20) NOT NULL,
  `specialty` varchar(150) DEFAULT NULL,
  `qualification` varchar(150) DEFAULT NULL,
  `experience_years` int(10) UNSIGNED DEFAULT NULL,
  `bio` longtext DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `updated_at` datetime(6) NOT NULL DEFAULT current_timestamp(6) ON UPDATE current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `doctor_profiles`
--

INSERT INTO `doctor_profiles` (`id`, `doctor_id`, `specialty`, `qualification`, `experience_years`, `bio`, `created_at`, `updated_at`) VALUES
(1, 3, 'Nha khoa tổng quát', 'Bác sĩ Răng Hàm Mặt', 5, 'Bác sĩ chuyên khám và tư vấn sức khỏe răng miệng.', '2026-12-10 21:39:02.111427', '2026-12-10 21:41:24.900017'),
(2, 8, 'Nha khoa thẩm mỹ', 'Bác sĩ Răng Hàm Mặt', 3, 'Bác sĩ chuyên tư vấn và thực hiện các dịch vụ nha khoa thẩm mỹ.', '2026-12-10 21:39:02.111427', '2026-12-10 21:41:24.911461');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `doctor_reviews`
--

CREATE TABLE `doctor_reviews` (
  `id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `doctor_id` bigint(20) NOT NULL,
  `rating` tinyint(4) NOT NULL,
  `comment` text NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `doctor_reviews`
--

INSERT INTO `doctor_reviews` (`id`, `appointment_id`, `patient_id`, `doctor_id`, `rating`, `comment`, `created_at`, `updated_at`) VALUES
(1, 12, 5, 8, 5, 'tốt, có tay nghề cao.', '2026-12-13 01:44:28', '2026-12-13 01:44:28');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `doctor_services`
--

CREATE TABLE `doctor_services` (
  `id` bigint(20) NOT NULL,
  `doctor_id` bigint(20) NOT NULL,
  `service_id` bigint(20) NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `doctor_services`
--

INSERT INTO `doctor_services` (`id`, `doctor_id`, `service_id`, `created_at`) VALUES
(1, 3, 1, '2026-12-10 21:42:09.487238'),
(2, 3, 2, '2026-12-10 21:42:09.487238'),
(3, 8, 1, '2026-12-10 21:42:09.499022'),
(4, 8, 3, '2026-12-10 21:42:09.499022');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `employees`
--

CREATE TABLE `employees` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `employee_code` varchar(20) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `department` varchar(80) NOT NULL,
  `position_title` varchar(80) NOT NULL,
  `employment_type` varchar(30) NOT NULL DEFAULT 'FULL_TIME',
  `contract_status` varchar(30) NOT NULL DEFAULT 'ACTIVE',
  `hire_date` date DEFAULT NULL,
  `base_salary` decimal(14,0) NOT NULL DEFAULT 0,
  `phone_number` varchar(15) DEFAULT NULL,
  `email` varchar(254) DEFAULT NULL,
  `address` text DEFAULT NULL,
  `admin_document_note` longtext DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `internal_announcements`
--

CREATE TABLE `internal_announcements` (
  `id` bigint(20) NOT NULL,
  `title` varchar(200) NOT NULL,
  `content` longtext NOT NULL,
  `category` varchar(40) NOT NULL DEFAULT 'GENERAL',
  `target_role` varchar(40) NOT NULL DEFAULT 'ALL',
  `is_pinned` tinyint(1) NOT NULL DEFAULT 0,
  `status` varchar(20) NOT NULL DEFAULT 'PUBLISHED',
  `created_by` bigint(20) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `invoices`
--

CREATE TABLE `invoices` (
  `id` bigint(20) NOT NULL,
  `invoice_code` varchar(30) NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) DEFAULT NULL,
  `subtotal` decimal(12,2) NOT NULL DEFAULT 0.00,
  `discount` decimal(12,2) NOT NULL DEFAULT 0.00,
  `total_amount` decimal(12,2) NOT NULL DEFAULT 0.00,
  `paid_amount` decimal(12,2) NOT NULL DEFAULT 0.00,
  `balance` decimal(12,2) NOT NULL DEFAULT 0.00,
  `status` varchar(20) NOT NULL DEFAULT 'UNPAID',
  `note` text DEFAULT NULL,
  `created_by` bigint(20) NOT NULL,
  `issued_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `updated_at` datetime(6) NOT NULL DEFAULT current_timestamp(6) ON UPDATE current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `invoices`
--

INSERT INTO `invoices` (`id`, `invoice_code`, `patient_id`, `appointment_id`, `subtotal`, `discount`, `total_amount`, `paid_amount`, `balance`, `status`, `note`, `created_by`, `issued_at`, `updated_at`) VALUES
(1, 'HD2026121519502074E4', 2, NULL, 100000.00, 0.00, 100000.00, 0.00, 100000.00, 'UNPAID', NULL, 11, '2026-12-15 19:50:20.365552', '2026-12-15 19:50:20.365552'),
(2, 'HD20261215224619702A', 3, NULL, 200000.00, 0.00, 200000.00, 200000.00, 0.00, 'PAID', NULL, 11, '2026-12-15 22:46:19.623633', '2026-12-15 22:46:19.623633');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `invoice_items`
--

CREATE TABLE `invoice_items` (
  `id` bigint(20) NOT NULL,
  `invoice_id` bigint(20) NOT NULL,
  `service_id` bigint(20) DEFAULT NULL,
  `description` varchar(255) NOT NULL,
  `quantity` int(11) NOT NULL DEFAULT 1,
  `unit_price` decimal(12,2) NOT NULL,
  `line_total` decimal(12,2) NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `invoice_items`
--

INSERT INTO `invoice_items` (`id`, `invoice_id`, `service_id`, `description`, `quantity`, `unit_price`, `line_total`, `created_at`) VALUES
(1, 1, 1, 'Khám răng tổng quát', 1, 100000.00, 100000.00, '2026-12-15 19:50:20.370052'),
(2, 2, 2, 'Lấy cao răng', 1, 200000.00, 200000.00, '2026-12-15 22:46:19.626630');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `management_permissions`
--

CREATE TABLE `management_permissions` (
  `user_id` bigint(20) NOT NULL,
  `permission_code` varchar(24) NOT NULL,
  `allowed` tinyint(1) NOT NULL,
  `changed_by` bigint(20) NOT NULL,
  `changed_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `medical_records`
--

CREATE TABLE `medical_records` (
  `id` bigint(20) NOT NULL,
  `examination_date` datetime(6) NOT NULL,
  `service_name` varchar(150) NOT NULL,
  `diagnosis` longtext NOT NULL,
  `result` longtext NOT NULL,
  `treatment` longtext NOT NULL,
  `follow_up_date` date DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `appointment_id` bigint(20) DEFAULT NULL,
  `doctor_id` bigint(20) NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `is_visible_to_patient` tinyint(1) NOT NULL DEFAULT 0 COMMENT 'Bac si cho phep benh nhan xem ho so'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `medical_records`
--

INSERT INTO `medical_records` (`id`, `examination_date`, `service_name`, `diagnosis`, `result`, `treatment`, `follow_up_date`, `created_at`, `appointment_id`, `doctor_id`, `patient_id`, `is_visible_to_patient`) VALUES
(1, '2026-11-24 10:00:00.000000', 'Khám răng tổng quát', 'Răng có mảng bám', 'Chưa phát hiện vấn đề nghiêm trọng', 'Vệ sinh răng miệng định kỳ', '2027-01-24', '2026-11-24 16:02:07.538491', 1, 3, 1, 1),
(2, '2026-12-10 00:37:53.433334', 'Lấy cao răng', 'sâu răng', '', '', NULL, '2026-12-10 00:37:53.433334', 3, 4, 2, 1),
(3, '2026-12-13 13:49:26.134381', 'Khám răng tổng quát', 'tủy bị sâu', 'sâu răng', 'đục tủy', '2026-12-22', '2026-12-13 13:49:26.134381', 12, 8, 5, 1),
(4, '2026-12-13 15:17:16.875472', 'Tẩy trắng răng', 'cao răng', 'nhức, khó chịu', 'lấy cao', '2026-12-24', '2026-12-13 15:17:16.875472', 22, 8, 5, 1),
(5, '2026-12-14 23:52:30.661634', 'Khám răng tổng quát', 'Sâu răng, mọc răng khôn', 'Đau, nhức hàm', 'nhổ răng khôn, lấy tủy', '2026-12-25', '2026-12-14 23:52:30.661634', 21, 8, 6, 1);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `nurse_appointment_assignments`
--

CREATE TABLE `nurse_appointment_assignments` (
  `id` bigint(20) NOT NULL,
  `nurse_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) NOT NULL,
  `assigned_by` bigint(20) DEFAULT NULL,
  `assigned_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `status` varchar(20) NOT NULL DEFAULT 'ASSIGNED'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `nurse_appointment_assignments`
--

INSERT INTO `nurse_appointment_assignments` (`id`, `nurse_id`, `appointment_id`, `assigned_by`, `assigned_at`, `status`) VALUES
(1, 6, 2, NULL, '2026-12-13 22:27:58.608272', 'ASSIGNED'),
(2, 12, 20, NULL, '2026-12-16 01:17:21.000000', 'ASSIGNED');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `operational_tasks`
--

CREATE TABLE `operational_tasks` (
  `id` bigint(20) NOT NULL,
  `title` varchar(150) NOT NULL,
  `description` longtext NOT NULL,
  `assigned_to_employee_id` bigint(20) DEFAULT NULL,
  `created_by` bigint(20) NOT NULL,
  `priority` varchar(20) NOT NULL DEFAULT 'MEDIUM',
  `status` varchar(20) NOT NULL DEFAULT 'PENDING',
  `due_date` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `patients`
--

CREATE TABLE `patients` (
  `id` bigint(20) NOT NULL,
  `patient_code` varchar(20) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `date_of_birth` date DEFAULT NULL,
  `gender` varchar(10) NOT NULL,
  `address` longtext NOT NULL,
  `occupation` varchar(100) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `user_id` bigint(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `patients`
--

INSERT INTO `patients` (`id`, `patient_code`, `full_name`, `date_of_birth`, `gender`, `address`, `occupation`, `created_at`, `updated_at`, `user_id`) VALUES
(1, 'BN740A77EEAA', 'Nguyen Van Anh', '2000-05-15', 'MALE', 'Cam Le, Da Nang', 'Nhan vien', '2026-11-24 15:12:01.466379', '2026-11-28 17:48:31.037378', 2),
(2, 'BN5D85635D8E', 'hêhehe', NULL, '', '', '', '2026-11-29 13:33:08.609642', '2026-11-29 13:33:08.609656', 4),
(3, 'BN190F7C7313', 'hjhjjh', NULL, '', '', '', '2026-11-29 13:40:22.480335', '2026-11-29 13:40:22.480347', 5),
(4, 'BN1F5E9C0C4B', 'nguyễn ngọc ánh', NULL, '', '', '', '2026-11-29 13:56:22.528424', '2026-11-29 13:56:22.528444', 6),
(5, 'BNB0230DE621', 'ngoc anh', '2005-03-16', '', '', '', '2026-12-05 01:04:32.061965', '2026-12-13 02:14:09.454328', 7),
(6, 'BNB42C5DD44D', 'ngọc ánh', '2005-03-16', 'female', '27 đường 3 tháng 4 đà nẵng', 'tự do', '2026-12-13 10:30:31.239878', '2026-12-13 10:43:22.836013', 9);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `patient_email_logs`
--

CREATE TABLE `patient_email_logs` (
  `id` bigint(20) NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `email_key` varchar(190) NOT NULL,
  `recipient` varchar(255) NOT NULL,
  `subject` varchar(255) NOT NULL,
  `sent_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `patient_email_logs`
--

INSERT INTO `patient_email_logs` (`id`, `patient_id`, `email_key`, `recipient`, `subject`, `sent_at`) VALUES
(1, 6, 'BOOKING-20', 'kimchingonqua38@gmail.com', 'Dental Care - Da tiep nhan yeu cau dat lich', '2026-12-13 22:01:00'),
(2, 6, 'PATIENT-RESCHEDULE-20-20261215081752', 'kimchingonqua38@gmail.com', 'Dental Care - Lich kham da thay doi', '2026-12-14 08:18:02'),
(3, 6, 'BOOKING-21', 'kimchingonqua38@gmail.com', 'Dental Care - Da tiep nhan yeu cau dat lich', '2026-12-14 08:18:39');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `patient_loyalty_accounts`
--

CREATE TABLE `patient_loyalty_accounts` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `points` int(11) NOT NULL DEFAULT 0,
  `tier` varchar(20) NOT NULL DEFAULT 'DONG',
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `updated_at` datetime(6) NOT NULL DEFAULT current_timestamp(6) ON UPDATE current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `patient_loyalty_accounts`
--

INSERT INTO `patient_loyalty_accounts` (`id`, `patient_id`, `points`, `tier`, `created_at`, `updated_at`) VALUES
(1, 6, 10, 'DONG', '2026-12-13 20:42:49.932305', '2026-12-14 15:30:00.491425'),
(4, 5, 170, 'DONG', '2026-12-13 21:06:11.094712', '2026-12-14 17:05:57.362440');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `patient_loyalty_transactions`
--

CREATE TABLE `patient_loyalty_transactions` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) NOT NULL,
  `amount` decimal(12,2) NOT NULL DEFAULT 0.00,
  `points` int(11) NOT NULL DEFAULT 0,
  `description` varchar(255) NOT NULL DEFAULT '',
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `patient_loyalty_transactions`
--

INSERT INTO `patient_loyalty_transactions` (`id`, `patient_id`, `appointment_id`, `amount`, `points`, `description`, `created_at`) VALUES
(1, 5, 22, 1500000.00, 150, 'Tích điểm sau khi hoàn thành lịch khám', '2026-12-13 15:03:00.000000'),
(2, 5, 23, 100000.00, 10, 'Tích điểm sau khi hoàn thành lịch khám', '2026-12-13 15:35:52.000000'),
(3, 6, 21, 100000.00, 10, 'Tích điểm sau khi hoàn thành lịch khám', '2026-12-14 15:30:00.000000'),
(4, 5, 16, 100000.00, 10, 'Tích điểm sau khi hoàn thành lịch khám', '2026-12-14 17:05:57.000000');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `patient_notifications`
--

CREATE TABLE `patient_notifications` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `notification_key` varchar(190) NOT NULL,
  `title` varchar(255) NOT NULL,
  `content` text NOT NULL,
  `is_read` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `patient_notifications`
--

INSERT INTO `patient_notifications` (`id`, `patient_id`, `notification_key`, `title`, `content`, `is_read`, `created_at`) VALUES
(1, 6, 'BOOKING-20', 'Đã tiếp nhận yêu cầu đặt lịch', 'Yêu cầu khám Khám răng tổng quát đã được gửi và đang chờ xác nhận.', 0, '2026-12-13 22:00:53'),
(2, 6, 'PATIENT-RESCHEDULE-20-20261215081752', 'Lịch khám đã được thay đổi', 'Lịch Khám răng tổng quát của bạn đã được đổi sang 15/12/2026 08:17.', 0, '2026-12-14 08:17:57'),
(3, 6, 'BOOKING-21', 'Đã tiếp nhận yêu cầu đặt lịch', 'Yêu cầu khám Khám răng tổng quát đã được gửi và đang chờ xác nhận.', 0, '2026-12-14 08:18:34'),
(4, 5, 'BOOKING-22', 'Đã tiếp nhận yêu cầu đặt lịch', 'Yêu cầu khám Tẩy trắng răng đã được gửi và đang chờ xác nhận.', 1, '2026-12-13 14:56:40'),
(5, 5, 'STATUS-22-COMPLETED', 'Cập nhật lịch khám', 'Lịch Tẩy trắng răng của bạn đã hoàn thành.', 0, '2026-12-13 15:03:00'),
(6, 5, 'BOOKING-23', 'Đã tiếp nhận yêu cầu đặt lịch', 'Yêu cầu khám Khám răng tổng quát đã được gửi và đang chờ xác nhận.', 0, '2026-12-13 15:35:21'),
(7, 5, 'STATUS-23-COMPLETED', 'Cập nhật lịch khám', 'Lịch Khám răng tổng quát của bạn đã hoàn thành.', 0, '2026-12-13 15:35:52'),
(8, 6, 'REMINDER-20', 'Nhac lich kham', 'Ban co lich Khám răng tổng quát vao 2026-12-15 08:17:52.837000.', 0, '2026-12-14 10:49:37'),
(9, 6, 'REMINDER-21', 'Nhac lich kham', 'Ban co lich Khám răng tổng quát vao 2026-12-15 08:00:00.', 0, '2026-12-14 10:49:37'),
(10, 6, 'STATUS-21-COMPLETED', 'Cập nhật lịch khám', 'Lịch Khám răng tổng quát của bạn đã hoàn thành.', 0, '2026-12-14 15:30:00'),
(11, 5, 'STATUS-16-COMPLETED', 'Cập nhật lịch khám', 'Lịch Khám răng tổng quát của bạn đã hoàn thành.', 0, '2026-12-14 17:05:57');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `patient_otp_codes`
--

CREATE TABLE `patient_otp_codes` (
  `id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `channel` varchar(10) NOT NULL,
  `purpose` varchar(30) NOT NULL,
  `code_hash` char(64) NOT NULL,
  `salt` char(32) NOT NULL,
  `expires_at` datetime NOT NULL,
  `used_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `patient_otp_codes`
--

INSERT INTO `patient_otp_codes` (`id`, `user_id`, `channel`, `purpose`, `code_hash`, `salt`, `expires_at`, `used_at`, `created_at`) VALUES
(2, 9, 'EMAIL', 'RESET_PASSWORD', 'a9f9b63913b64bb7b871ed6f4a1da2e843ba90fe9b9d8d570ee716100d2dc713', 'a53a8c90e8234e204e3f13195f708f05', '2026-12-13 10:58:39', '2026-12-13 10:54:24', '2026-12-13 10:53:39');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `payments`
--

CREATE TABLE `payments` (
  `id` bigint(20) NOT NULL,
  `payment_code` varchar(30) NOT NULL,
  `invoice_id` bigint(20) NOT NULL,
  `amount` decimal(12,2) NOT NULL,
  `payment_method` varchar(30) NOT NULL,
  `reference_code` varchar(100) DEFAULT NULL,
  `note` text DEFAULT NULL,
  `received_by` bigint(20) NOT NULL,
  `paid_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `payments`
--

INSERT INTO `payments` (`id`, `payment_code`, `invoice_id`, `amount`, `payment_method`, `reference_code`, `note`, `received_by`, `paid_at`, `created_at`) VALUES
(1, 'GD2026121522461955C6', 2, 200000.00, 'CASH', NULL, NULL, 11, '2026-12-15 22:46:19.632385', '2026-12-15 22:46:19.632385');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `purchase_requests`
--

CREATE TABLE `purchase_requests` (
  `id` bigint(20) NOT NULL,
  `request_code` varchar(30) NOT NULL,
  `supply_id` bigint(20) DEFAULT NULL,
  `item_name` varchar(150) NOT NULL,
  `category` varchar(60) NOT NULL DEFAULT 'Vật tư tiêu hao',
  `unit` varchar(30) NOT NULL DEFAULT 'Cái',
  `requested_quantity` int(11) NOT NULL,
  `estimated_unit_price` decimal(14,0) NOT NULL DEFAULT 0,
  `total_estimated_cost` decimal(16,0) NOT NULL DEFAULT 0,
  `reason` longtext NOT NULL,
  `urgency` varchar(20) NOT NULL DEFAULT 'NORMAL',
  `status` varchar(20) NOT NULL DEFAULT 'PENDING',
  `requested_by` bigint(20) NOT NULL,
  `reviewed_by` bigint(20) DEFAULT NULL,
  `review_note` text DEFAULT NULL,
  `reviewed_at` datetime(6) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `reception_activity_log`
--

CREATE TABLE `reception_activity_log` (
  `id` bigint(20) NOT NULL,
  `actor_id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) DEFAULT NULL,
  `action` varchar(50) NOT NULL,
  `details` text DEFAULT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `reception_activity_log`
--

INSERT INTO `reception_activity_log` (`id`, `actor_id`, `appointment_id`, `action`, `details`, `created_at`) VALUES
(1, 4, NULL, 'PATIENT_CREATE', 'patient_id=2; patient_code=BN10F2CED54A', '2026-12-08 23:39:40.498569'),
(2, 4, 2, 'APPOINTMENT_CREATE', 'Tẩy trắng răng', '2026-12-08 23:49:56.519020'),
(3, 4, 3, 'APPOINTMENT_CREATE', 'Tẩy trắng răng', '2026-12-08 23:50:45.840292'),
(4, 4, 4, 'APPOINTMENT_CREATE', 'Lấy cao răng', '2026-12-08 23:56:12.402468'),
(5, 4, 4, 'APPOINTMENT_STATUS', 'CONFIRMED', '2026-12-08 23:56:48.277402'),
(6, 4, 4, 'APPOINTMENT_STATUS', 'CONFIRMED', '2026-12-08 23:56:53.527274'),
(7, 4, 4, 'APPOINTMENT_STATUS', 'WAITING', '2026-12-08 23:56:58.279228'),
(8, 4, 4, 'APPOINTMENT_STATUS', 'NO_SHOW', '2026-12-08 23:57:02.919149'),
(9, 4, 4, 'APPOINTMENT_STATUS', 'CONFIRMED', '2026-12-08 23:57:06.208833'),
(10, 4, 3, 'APPOINTMENT_STATUS', 'NO_SHOW', '2026-12-08 23:57:09.122446'),
(11, 4, 4, 'APPOINTMENT_STATUS', 'WAITING', '2026-12-10 00:38:53.377715'),
(12, 4, 2, 'CHECK_IN', 'Lễ tân xác nhận bệnh nhân đã đến.', '2026-12-13 10:23:43.019629'),
(13, 4, 2, 'CHECK_IN', 'Lễ tân xác nhận bệnh nhân đã đến.', '2026-12-13 13:15:41.899193'),
(14, 4, 4, 'UPDATE_APPOINTMENT_STATUS', 'WAITING -> CONFIRMED', '2026-12-14 12:35:25.570548'),
(15, 11, 20, 'UPDATE_APPOINTMENT_STATUS', 'PENDING -> CONFIRMED', '2026-12-16 01:25:32.944485');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `reception_intake`
--

CREATE TABLE `reception_intake` (
  `id` bigint(20) NOT NULL,
  `appointment_id` bigint(20) NOT NULL,
  `preparation_status` varchar(20) NOT NULL DEFAULT 'NOT_STARTED',
  `temperature` varchar(20) DEFAULT NULL,
  `blood_pressure` varchar(30) DEFAULT NULL,
  `initial_note` text NOT NULL,
  `recorded_by` bigint(20) NOT NULL,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6),
  `updated_at` datetime(6) NOT NULL DEFAULT current_timestamp(6) ON UPDATE current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `reception_intake`
--

INSERT INTO `reception_intake` (`id`, `appointment_id`, `preparation_status`, `temperature`, `blood_pressure`, `initial_note`, `recorded_by`, `created_at`, `updated_at`) VALUES
(1, 2, 'IN_PROGRESS', NULL, NULL, '', 4, '2026-12-13 10:23:43.015508', '2026-12-14 10:45:47.353930');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `recruitment_candidates`
--

CREATE TABLE `recruitment_candidates` (
  `id` bigint(20) NOT NULL,
  `full_name` varchar(120) NOT NULL,
  `email` varchar(254) NOT NULL,
  `phone` varchar(25) NOT NULL,
  `position` varchar(100) NOT NULL,
  `status` varchar(20) NOT NULL DEFAULT 'NEW',
  `interview_at` datetime DEFAULT NULL,
  `interviewer_id` bigint(20) DEFAULT NULL,
  `interview_location` varchar(160) DEFAULT NULL,
  `interview_note` varchar(500) DEFAULT NULL,
  `submitted_at` datetime(6) DEFAULT NULL,
  `reviewed_by` bigint(20) DEFAULT NULL,
  `reviewed_at` datetime(6) DEFAULT NULL,
  `review_note` varchar(500) DEFAULT NULL,
  `version` int(11) NOT NULL DEFAULT 1,
  `created_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `recruitment_candidates`
--

INSERT INTO `recruitment_candidates` (`id`, `full_name`, `email`, `phone`, `position`, `status`, `interview_at`, `interviewer_id`, `interview_location`, `interview_note`, `submitted_at`, `reviewed_by`, `reviewed_at`, `review_note`, `version`, `created_at`) VALUES
(1, '[Demo] Minh Anh', 'mod10-demo-new@example.invalid', '', 'Phụ tá nha khoa', 'NEW', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 1, '2026-12-15 16:23:07.248394'),
(2, '[Demo] Hoài An', 'mod10-demo-interview@example.invalid', '', 'Lễ tân', 'SCHEDULED', '2026-12-15 15:23:07', NULL, 'Phòng demo A', NULL, NULL, NULL, NULL, NULL, 1, '2026-12-15 16:23:07.248394'),
(3, '[Demo] Hải Linh', 'mod10-demo-passed@example.invalid', '', 'Phụ tá nha khoa', 'PASSED', '2026-12-14 16:23:07', NULL, 'Phòng demo A', 'Đạt yêu cầu phỏng vấn.', NULL, NULL, NULL, NULL, 1, '2026-12-15 16:23:07.248394'),
(4, '[Demo] Đức Nam', 'mod10-demo-review@example.invalid', '', 'Lễ tân', 'SUBMITTED', '2026-12-13 16:23:07', NULL, 'Phòng demo A', 'Đạt yêu cầu phỏng vấn.', '2026-12-15 16:23:07.000000', NULL, NULL, NULL, 1, '2026-12-15 16:23:07.248394');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `recruitment_candidate_events`
--

CREATE TABLE `recruitment_candidate_events` (
  `id` bigint(20) NOT NULL,
  `candidate_id` bigint(20) NOT NULL,
  `actor_id` bigint(20) NOT NULL,
  `action` varchar(24) NOT NULL,
  `status` varchar(20) NOT NULL,
  `occurred_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `recruitment_review_permissions`
--

CREATE TABLE `recruitment_review_permissions` (
  `user_id` bigint(20) NOT NULL,
  `can_review` tinyint(1) NOT NULL,
  `changed_by` bigint(20) NOT NULL,
  `changed_at` datetime(6) NOT NULL DEFAULT current_timestamp(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `recruitment_room_slots`
--

CREATE TABLE `recruitment_room_slots` (
  `candidate_id` bigint(20) NOT NULL,
  `slot_at` datetime NOT NULL,
  `room_key` varchar(160) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `recruitment_room_slots`
--

INSERT INTO `recruitment_room_slots` (`candidate_id`, `slot_at`, `room_key`) VALUES
(2, '2026-12-15 15:23:07', 'phòng demo a');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `reviews`
--

CREATE TABLE `reviews` (
  `id` bigint(20) NOT NULL,
  `rating` smallint(5) UNSIGNED NOT NULL CHECK (`rating` >= 0),
  `comment` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `patient_id` bigint(20) NOT NULL,
  `service_id` bigint(20) NOT NULL,
  `appointment_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Đang đổ dữ liệu cho bảng `reviews`
--

INSERT INTO `reviews` (`id`, `rating`, `comment`, `created_at`, `updated_at`, `patient_id`, `service_id`, `appointment_id`) VALUES
(2, 5, 'bác sĩ tận tâm', '2026-11-28 18:32:09.976284', '2026-11-28 18:32:09.976284', 1, 1, NULL),
(3, 5, 'tốt', '2026-12-14 11:27:27.947419', '2026-12-14 11:27:27.947419', 5, 3, 22);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `services`
--

CREATE TABLE `services` (
  `id` bigint(20) NOT NULL,
  `name` varchar(150) NOT NULL,
  `category` varchar(30) NOT NULL,
  `description` longtext NOT NULL,
  `price` decimal(12,0) NOT NULL,
  `duration` int(10) UNSIGNED NOT NULL CHECK (`duration` >= 0),
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `services`
--

INSERT INTO `services` (`id`, `name`, `category`, `description`, `price`, `duration`, `is_active`, `created_at`, `updated_at`) VALUES
(1, 'Khám răng tổng quát', 'GENERAL', 'Kiểm tra tổng quát tình trạng răng và nướu.', 100000, 30, 1, '2026-11-24 15:49:03.952817', '2026-11-24 15:49:03.952817'),
(2, 'Lấy cao răng', 'CLEANING', 'Làm sạch mảng bám và cao răng.', 200000, 30, 1, '2026-11-24 15:49:34.724935', '2026-11-24 15:49:34.724935'),
(3, 'Tẩy trắng răng', 'COSMETIC', 'Dịch vụ cải thiện màu sắc răng.', 1500000, 60, 1, '2026-11-24 15:50:29.398867', '2026-11-24 15:50:29.398867');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `supplies`
--

CREATE TABLE `supplies` (
  `id` bigint(20) NOT NULL,
  `supply_code` varchar(30) NOT NULL,
  `name` varchar(150) NOT NULL,
  `category` varchar(60) NOT NULL,
  `unit` varchar(30) NOT NULL,
  `quantity` int(11) NOT NULL DEFAULT 0,
  `min_quantity` int(11) NOT NULL DEFAULT 10,
  `unit_price` decimal(14,0) NOT NULL DEFAULT 0,
  `supplier_name` varchar(150) NOT NULL DEFAULT '',
  `status` varchar(20) NOT NULL DEFAULT 'AVAILABLE',
  `note` text DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `users`
--

CREATE TABLE `users` (
  `id` bigint(20) NOT NULL,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `role` varchar(30) NOT NULL,
  `phone_number` varchar(15) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `email_verified` tinyint(1) NOT NULL DEFAULT 0,
  `phone_verified` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `users`
--

INSERT INTO `users` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `date_joined`, `role`, `phone_number`, `created_at`, `updated_at`, `email_verified`, `phone_verified`) VALUES
(1, 'pbkdf2_sha256$720000$qmgpz9hf7JdtAfVdGqpobg$hx04jtfZ+pOdgRaTSjaqCN46ly2n02Jee6pnrsnhmvE=', '2026-11-24 14:09:59.000000', 1, 'admin', '', '', 'nnanhs22@gmail.com', 1, 1, '2026-11-24 14:08:53.000000', 'SYSTEM_ADMIN', NULL, '2026-11-24 14:08:53.939046', '2026-11-24 14:28:10.028542', 0, 0),
(2, 'pbkdf2_sha256$600000$5YPGARapMTTjgftwCi1O1v$iaxBOdAxMcTMcK8k+waKbWdEQva72lrXkPQS0sFlEw0=', NULL, 0, 'patient01', '', '', 'patient01@gmail.com', 0, 1, '2026-11-24 15:12:01.000000', 'PATIENT', '0912345678', '2026-11-24 15:12:01.451952', '2026-11-28 17:48:31.036374', 0, 0),
(3, 'pbkdf2_sha256$720000$fWYKV_aUM-TQn50r$xaoSR/v02v9iywomgxIoAsvjExpSvuKO+2/r9TEO10A=', NULL, 0, 'doctor01', 'B', 'Nguyễn Văn', 'nnanhs21@gmail.com', 0, 1, '2026-11-24 15:37:41.776788', 'DOCTOR', '0123456789', '2026-11-24 15:37:42.202431', '2026-11-24 15:37:42.202431', 0, 0),
(4, 'pbkdf2_sha256$600000$xmujFl9RszPIPmSeMCXgXV$rvIZZ2H7v8wlKSLjZtfSuOq4ESFPAj+bjQEu/BXgvMo=', NULL, 0, 'heheh', '', '', '', 0, 1, '2026-11-29 13:33:08.399640', 'PATIENT', '', '2026-11-29 13:33:08.594125', '2026-11-29 13:33:08.594132', 0, 0),
(5, 'pbkdf2_sha256$600000$lH0zDC8MmUfMvdKbXO2w3l$VLgIx2dWw6OoaqFDSH/PSWOKATxqC5NWk9sExyU3pgU=', NULL, 0, 'hjhjhj', '', '', 'linhnguyenlala1@gmail.com', 0, 1, '2026-11-29 13:40:22.285984', 'PATIENT', '0935363244', '2026-11-29 13:40:22.478527', '2026-11-29 13:40:22.478533', 0, 0),
(6, 'pbkdf2_sha256$600000$jYVBQ9LogMeAOq4CQuoCel$GT9gMpTNs6RNhHLF98RWSdCeRXtDxv+KaqOiy4kSJ68=', NULL, 0, 'ngoc_anh', '', '', 'ngocanh2@gmail.com', 0, 1, '2026-11-29 13:56:22.228031', 'PATIENT', '0835605552', '2026-11-29 13:56:22.512314', '2026-11-29 13:56:22.512326', 0, 0),
(7, 'pbkdf2_sha256$720000$vm7C55NSDG4UwP0F$dHxB8t7UTztqhmmlynQLRpNeHaN/IisBzcEVNGn3rko=', NULL, 0, 'ngocanh', '', '', 'nnanhs222@gmaill.com', 0, 1, '2026-12-05 01:04:32.061965', 'PATIENT', '0748565643', '2026-12-05 01:04:32.061965', '2026-12-13 02:14:09.461600', 0, 0),
(8, 'pbkdf2_sha256$720000$EdMWa3jETCvkdR68$G5RfMZu6Q/f02X//7dj8kwEdiVn30mwTfqyEvRUChQo=', NULL, 0, 'doctor', 'C', 'Nguyễn Văn', 'doctor_c@dental.local', 0, 1, '2026-12-10 00:26:59.821485', 'DOCTOR', NULL, '2026-12-10 00:26:59.821485', '2026-12-10 00:30:17.563736', 0, 0),
(9, 'pbkdf2_sha256$720000$La9JDVau8o5_g-Nm$4B1Z4sQk/QAxVkDcTSXea60EV9N8EDk1eLMvXhuRtPA=', NULL, 0, 'nguyenngocanh', '', '', 'kimchingonqua38@gmail.com', 0, 1, '2026-12-13 10:30:31.239878', 'PATIENT', '0835605553', '2026-12-13 10:30:31.239878', '2026-12-13 10:54:24.531627', 0, 0),
(10, 'pbkdf2_sha256$720000$AI25V6WhW3zB71Xx$bw2ANRypOmRYWroPaksXaiSjEy6OHo6UzxrK7oSOvWk=', NULL, 0, 'assistant01', 'Phụ tá', 'Nha khoa', 'assistant01@gmail.com', 0, 1, '2026-12-13 16:05:49.304870', 'DENTAL_ASSISTANT', NULL, '2026-12-13 16:05:49.304870', '2026-12-13 16:05:49.304870', 0, 0),
(11, 'pbkdf2_sha256$720000$5gU0e-5sD0yCitA3$ylwnd3gJ4TlbZ7ZPB/KdfHSsP7u4RJnKQQU4AK3BZl8=', NULL, 0, 'reception01', 'Le tan', '', 'reception01@dental.local', 0, 1, '2026-12-08 23:36:40.419539', 'RECEPTIONIST', NULL, '2026-12-08 23:36:40.419539', '2026-12-08 23:36:40.419539', 0, 0),
(12, 'pbkdf2_sha256$720000$ds0tTL1Ow2NDAbUn$sf/IhDPWe4piCO8fDUUA1T1GzhHlOEh60q1OQgrggh8=', NULL, 0, 'Thùy Linh', 'Linh', 'Nguyễn Thùy', 'linhnguyen@gmail.com', 0, 1, '2026-12-09 10:48:33.086179', 'NURSE', NULL, '2026-12-09 10:48:33.086179', '2026-12-09 10:48:33.086179', 0, 0),
(13, 'pbkdf2_sha256$720000$EZP5nV7X7FcAOzVbQAsLOt$QDx9PbkL5ru+WHY0L7znIpAYEVN+wfNXObn/nNUuNZM=', NULL, 0, 'manager01', 'Dental', 'Manager', 'manager01@gmail.com', 0, 1, '2026-12-15 16:45:14.517347', 'CLINIC_MANAGER', NULL, '2026-12-15 16:45:14.517347', '2026-12-15 16:45:14.517347', 1, 0),
(14, 'pbkdf2_sha256$720000$EZP5nV7X7FcAOzVbQAsLOt$QDx9PbkL5ru+WHY0L7znIpAYEVN+wfNXObn/nNUuNZM=', NULL, 0, 'nhansu_demo', '', '', 'nhansu_demo@gmail.com', 0, 1, '0000-00-00 00:00:00.000000', 'HR_STAFF', NULL, '0000-00-00 00:00:00.000000', '0000-00-00 00:00:00.000000', 0, 0),
(15, 'pbkdf2_sha256$720000$EZP5nV7X7FcAOzVbQAsLOt$QDx9PbkL5ru+WHY0L7znIpAYEVN+wfNXObn/nNUuNZM=', NULL, 1, 'admin_demo', '', '', 'admin_demo@gmail.com', 0, 1, '0000-00-00 00:00:00.000000', 'SYSTEM_ADMIN', NULL, '0000-00-00 00:00:00.000000', '0000-00-00 00:00:00.000000', 0, 0);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `users_groups`
--

CREATE TABLE `users_groups` (
  `id` int(11) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `users_user_permissions`
--

CREATE TABLE `users_user_permissions` (
  `id` int(11) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `work_schedules`
--

CREATE TABLE `work_schedules` (
  `id` bigint(20) NOT NULL,
  `employee_id` bigint(20) NOT NULL,
  `work_date` date NOT NULL,
  `shift_name` varchar(40) NOT NULL,
  `start_time` varchar(10) NOT NULL,
  `end_time` varchar(10) NOT NULL,
  `room_or_area` varchar(80) NOT NULL DEFAULT '',
  `assigned_task` varchar(200) NOT NULL DEFAULT '',
  `status` varchar(20) NOT NULL DEFAULT 'SCHEDULED',
  `note` text DEFAULT NULL,
  `created_by` bigint(20) DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Chỉ mục cho các bảng đã đổ
--

--
-- Chỉ mục cho bảng `administrative_records`
--
ALTER TABLE `administrative_records`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_admin_records_code` (`record_code`),
  ADD KEY `fk_admin_records_employee` (`employee_id`),
  ADD KEY `fk_admin_records_creator` (`created_by`);

--
-- Chỉ mục cho bảng `admin_audit`
--
ALTER TABLE `admin_audit`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_admin_audit_time` (`occurred_at`),
  ADD KEY `idx_admin_audit_actor` (`user_id`,`occurred_at`);

--
-- Chỉ mục cho bảng `admin_catalog`
--
ALTER TABLE `admin_catalog`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_admin_catalog_label` (`category`,`label`);

--
-- Chỉ mục cho bảng `admin_login_guard`
--
ALTER TABLE `admin_login_guard`
  ADD PRIMARY KEY (`user_id`);

--
-- Chỉ mục cho bảng `admin_permissions`
--
ALTER TABLE `admin_permissions`
  ADD PRIMARY KEY (`user_id`,`permission_code`);

--
-- Chỉ mục cho bảng `admin_settings`
--
ALTER TABLE `admin_settings`
  ADD PRIMARY KEY (`setting_key`);

--
-- Chỉ mục cho bảng `appointments`
--
ALTER TABLE `appointments`
  ADD PRIMARY KEY (`id`),
  ADD KEY `appointments_doctor_id_96635781_fk_users_id` (`doctor_id`),
  ADD KEY `appointments_patient_id_b2db55d3_fk_patients_id` (`patient_id`);

--
-- Chỉ mục cho bảng `assistant_appointment_assignments`
--
ALTER TABLE `assistant_appointment_assignments`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_assistant_appointment` (`assistant_id`,`appointment_id`),
  ADD KEY `fk_assignment_appointment` (`appointment_id`);

--
-- Chỉ mục cho bảng `assistant_equipment_handover`
--
ALTER TABLE `assistant_equipment_handover`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_handover_assistant` (`assistant_id`),
  ADD KEY `idx_handover_appointment` (`appointment_id`);

--
-- Chỉ mục cho bảng `assistant_equipment_handover_items`
--
ALTER TABLE `assistant_equipment_handover_items`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_handover_item` (`handover_id`);

--
-- Chỉ mục cho bảng `assistant_equipment_reports`
--
ALTER TABLE `assistant_equipment_reports`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_equipment_report_assistant` (`assistant_id`),
  ADD KEY `idx_equipment_report_appointment` (`appointment_id`);

--
-- Chỉ mục cho bảng `assistant_preparation_tasks`
--
ALTER TABLE `assistant_preparation_tasks`
  ADD PRIMARY KEY (`id`),
  ADD KEY `fk_task_assistant` (`assistant_id`),
  ADD KEY `fk_task_appointment` (`appointment_id`);

--
-- Chỉ mục cho bảng `assistant_supply_reports`
--
ALTER TABLE `assistant_supply_reports`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_supply_report_assistant` (`assistant_id`),
  ADD KEY `idx_supply_report_status` (`status`);

--
-- Chỉ mục cho bảng `assistant_support_logs`
--
ALTER TABLE `assistant_support_logs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_support_appointment` (`appointment_id`),
  ADD KEY `idx_support_assistant` (`assistant_id`),
  ADD KEY `idx_support_created_at` (`created_at`);

--
-- Chỉ mục cho bảng `auth_group`
--
ALTER TABLE `auth_group`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Chỉ mục cho bảng `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  ADD KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`);

--
-- Chỉ mục cho bảng `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`);

--
-- Chỉ mục cho bảng `django_admin_log`
--
ALTER TABLE `django_admin_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  ADD KEY `django_admin_log_user_id_c564eba6_fk_users_id` (`user_id`);

--
-- Chỉ mục cho bảng `django_content_type`
--
ALTER TABLE `django_content_type`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`);

--
-- Chỉ mục cho bảng `django_migrations`
--
ALTER TABLE `django_migrations`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `django_session`
--
ALTER TABLE `django_session`
  ADD PRIMARY KEY (`session_key`),
  ADD KEY `django_session_expire_date_a5c62663` (`expire_date`);

--
-- Chỉ mục cho bảng `doctor_profiles`
--
ALTER TABLE `doctor_profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_doctor_profiles_doctor` (`doctor_id`);

--
-- Chỉ mục cho bảng `doctor_reviews`
--
ALTER TABLE `doctor_reviews`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_doctor_reviews_appointment` (`appointment_id`),
  ADD KEY `idx_doctor_reviews_doctor` (`doctor_id`),
  ADD KEY `idx_doctor_reviews_patient` (`patient_id`);

--
-- Chỉ mục cho bảng `doctor_services`
--
ALTER TABLE `doctor_services`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_doctor_service` (`doctor_id`,`service_id`),
  ADD KEY `idx_doctor_services_service` (`service_id`);

--
-- Chỉ mục cho bảng `employees`
--
ALTER TABLE `employees`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_employees_user_id` (`user_id`),
  ADD UNIQUE KEY `uq_employees_code` (`employee_code`);

--
-- Chỉ mục cho bảng `internal_announcements`
--
ALTER TABLE `internal_announcements`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_announcements_status_pinned` (`status`,`is_pinned`),
  ADD KEY `fk_announcements_creator` (`created_by`);

--
-- Chỉ mục cho bảng `invoices`
--
ALTER TABLE `invoices`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_invoice_code` (`invoice_code`),
  ADD UNIQUE KEY `uq_invoice_appointment` (`appointment_id`),
  ADD KEY `idx_invoice_patient` (`patient_id`),
  ADD KEY `idx_invoice_status` (`status`),
  ADD KEY `idx_invoice_issued_at` (`issued_at`),
  ADD KEY `fk_invoice_creator` (`created_by`);

--
-- Chỉ mục cho bảng `invoice_items`
--
ALTER TABLE `invoice_items`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_invoice_item_invoice` (`invoice_id`),
  ADD KEY `idx_invoice_item_service` (`service_id`);

--
-- Chỉ mục cho bảng `management_permissions`
--
ALTER TABLE `management_permissions`
  ADD PRIMARY KEY (`user_id`,`permission_code`),
  ADD KEY `fk_management_permission_actor` (`changed_by`);

--
-- Chỉ mục cho bảng `medical_records`
--
ALTER TABLE `medical_records`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `appointment_id` (`appointment_id`),
  ADD KEY `medical_records_doctor_id_eac1d872_fk_users_id` (`doctor_id`),
  ADD KEY `medical_records_patient_id_a9bed619_fk_patients_id` (`patient_id`);

--
-- Chỉ mục cho bảng `nurse_appointment_assignments`
--
ALTER TABLE `nurse_appointment_assignments`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_nurse_appointment` (`nurse_id`,`appointment_id`),
  ADD KEY `idx_nurse_id` (`nurse_id`),
  ADD KEY `idx_appointment_id` (`appointment_id`),
  ADD KEY `idx_assigned_by` (`assigned_by`);

--
-- Chỉ mục cho bảng `operational_tasks`
--
ALTER TABLE `operational_tasks`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_operational_tasks_status` (`status`),
  ADD KEY `fk_operational_tasks_emp` (`assigned_to_employee_id`),
  ADD KEY `fk_operational_tasks_creator` (`created_by`);

--
-- Chỉ mục cho bảng `patients`
--
ALTER TABLE `patients`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `patient_code` (`patient_code`),
  ADD UNIQUE KEY `user_id` (`user_id`);

--
-- Chỉ mục cho bảng `patient_email_logs`
--
ALTER TABLE `patient_email_logs`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email_key` (`email_key`),
  ADD KEY `idx_patient_email_logs_patient` (`patient_id`);

--
-- Chỉ mục cho bảng `patient_loyalty_accounts`
--
ALTER TABLE `patient_loyalty_accounts`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_patient_loyalty_patient` (`patient_id`);

--
-- Chỉ mục cho bảng `patient_loyalty_transactions`
--
ALTER TABLE `patient_loyalty_transactions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_loyalty_transaction_appointment` (`appointment_id`),
  ADD KEY `idx_loyalty_transactions_patient_created` (`patient_id`,`created_at`);

--
-- Chỉ mục cho bảng `patient_notifications`
--
ALTER TABLE `patient_notifications`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_patient_notification_key` (`patient_id`,`notification_key`),
  ADD KEY `idx_patient_notifications_patient_created` (`patient_id`,`created_at`);

--
-- Chỉ mục cho bảng `patient_otp_codes`
--
ALTER TABLE `patient_otp_codes`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_patient_otp_user_purpose` (`user_id`,`purpose`,`expires_at`);

--
-- Chỉ mục cho bảng `payments`
--
ALTER TABLE `payments`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_payment_code` (`payment_code`),
  ADD KEY `idx_payment_invoice` (`invoice_id`),
  ADD KEY `idx_payment_paid_at` (`paid_at`),
  ADD KEY `idx_payment_receiver` (`received_by`);

--
-- Chỉ mục cho bảng `purchase_requests`
--
ALTER TABLE `purchase_requests`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_purchase_requests_code` (`request_code`),
  ADD KEY `idx_purchase_requests_status` (`status`),
  ADD KEY `fk_purchase_requests_supply` (`supply_id`),
  ADD KEY `fk_purchase_requests_requester` (`requested_by`),
  ADD KEY `fk_purchase_requests_reviewer` (`reviewed_by`);

--
-- Chỉ mục cho bảng `reception_activity_log`
--
ALTER TABLE `reception_activity_log`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_reception_activity_appointment` (`appointment_id`),
  ADD KEY `idx_reception_activity_actor` (`actor_id`);

--
-- Chỉ mục cho bảng `reception_intake`
--
ALTER TABLE `reception_intake`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `appointment_id` (`appointment_id`),
  ADD KEY `fk_reception_intake_user` (`recorded_by`);

--
-- Chỉ mục cho bảng `recruitment_candidates`
--
ALTER TABLE `recruitment_candidates`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_recruitment_interview` (`interviewer_id`,`interview_at`),
  ADD KEY `idx_recruitment_status` (`status`,`id`);

--
-- Chỉ mục cho bảng `recruitment_candidate_events`
--
ALTER TABLE `recruitment_candidate_events`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_recruitment_event_candidate` (`candidate_id`,`id`),
  ADD KEY `fk_recruitment_event_actor` (`actor_id`);

--
-- Chỉ mục cho bảng `recruitment_review_permissions`
--
ALTER TABLE `recruitment_review_permissions`
  ADD PRIMARY KEY (`user_id`),
  ADD KEY `fk_recruitment_permission_actor` (`changed_by`);

--
-- Chỉ mục cho bảng `recruitment_room_slots`
--
ALTER TABLE `recruitment_room_slots`
  ADD PRIMARY KEY (`candidate_id`),
  ADD UNIQUE KEY `uq_recruitment_room_slot` (`slot_at`,`room_key`);

--
-- Chỉ mục cho bảng `reviews`
--
ALTER TABLE `reviews`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_patient_service_review` (`patient_id`,`service_id`),
  ADD UNIQUE KEY `uq_reviews_appointment_id` (`appointment_id`),
  ADD KEY `reviews_service_id_00992c02_fk_services_id` (`service_id`);

--
-- Chỉ mục cho bảng `services`
--
ALTER TABLE `services`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `supplies`
--
ALTER TABLE `supplies`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_supplies_code` (`supply_code`);

--
-- Chỉ mục cho bảng `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Chỉ mục cho bảng `users_groups`
--
ALTER TABLE `users_groups`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `users_groups_user_id_group_id_fc7788e8_uniq` (`user_id`,`group_id`),
  ADD KEY `users_groups_group_id_2f3517aa_fk_auth_group_id` (`group_id`);

--
-- Chỉ mục cho bảng `users_user_permissions`
--
ALTER TABLE `users_user_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `users_user_permissions_user_id_permission_id_3b86cbdf_uniq` (`user_id`,`permission_id`),
  ADD KEY `users_user_permissio_permission_id_6d08dcd2_fk_auth_perm` (`permission_id`);

--
-- Chỉ mục cho bảng `work_schedules`
--
ALTER TABLE `work_schedules`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_work_schedules_emp_date` (`employee_id`,`work_date`),
  ADD KEY `fk_work_schedules_creator` (`created_by`);

--
-- AUTO_INCREMENT cho các bảng đã đổ
--

--
-- AUTO_INCREMENT cho bảng `administrative_records`
--
ALTER TABLE `administrative_records`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `admin_audit`
--
ALTER TABLE `admin_audit`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=133;

--
-- AUTO_INCREMENT cho bảng `admin_catalog`
--
ALTER TABLE `admin_catalog`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT cho bảng `appointments`
--
ALTER TABLE `appointments`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=25;

--
-- AUTO_INCREMENT cho bảng `assistant_appointment_assignments`
--
ALTER TABLE `assistant_appointment_assignments`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `assistant_equipment_handover`
--
ALTER TABLE `assistant_equipment_handover`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `assistant_equipment_handover_items`
--
ALTER TABLE `assistant_equipment_handover_items`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `assistant_equipment_reports`
--
ALTER TABLE `assistant_equipment_reports`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `assistant_preparation_tasks`
--
ALTER TABLE `assistant_preparation_tasks`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT cho bảng `assistant_supply_reports`
--
ALTER TABLE `assistant_supply_reports`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `assistant_support_logs`
--
ALTER TABLE `assistant_support_logs`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `auth_group`
--
ALTER TABLE `auth_group`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `auth_permission`
--
ALTER TABLE `auth_permission`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=45;

--
-- AUTO_INCREMENT cho bảng `django_admin_log`
--
ALTER TABLE `django_admin_log`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT cho bảng `django_content_type`
--
ALTER TABLE `django_content_type`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT cho bảng `django_migrations`
--
ALTER TABLE `django_migrations`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=26;

--
-- AUTO_INCREMENT cho bảng `doctor_profiles`
--
ALTER TABLE `doctor_profiles`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `doctor_reviews`
--
ALTER TABLE `doctor_reviews`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `doctor_services`
--
ALTER TABLE `doctor_services`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT cho bảng `employees`
--
ALTER TABLE `employees`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `internal_announcements`
--
ALTER TABLE `internal_announcements`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `invoices`
--
ALTER TABLE `invoices`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `invoice_items`
--
ALTER TABLE `invoice_items`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `medical_records`
--
ALTER TABLE `medical_records`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT cho bảng `nurse_appointment_assignments`
--
ALTER TABLE `nurse_appointment_assignments`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `operational_tasks`
--
ALTER TABLE `operational_tasks`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `patients`
--
ALTER TABLE `patients`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT cho bảng `patient_email_logs`
--
ALTER TABLE `patient_email_logs`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `patient_loyalty_accounts`
--
ALTER TABLE `patient_loyalty_accounts`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT cho bảng `patient_loyalty_transactions`
--
ALTER TABLE `patient_loyalty_transactions`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT cho bảng `patient_notifications`
--
ALTER TABLE `patient_notifications`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT cho bảng `patient_otp_codes`
--
ALTER TABLE `patient_otp_codes`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `payments`
--
ALTER TABLE `payments`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `purchase_requests`
--
ALTER TABLE `purchase_requests`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `reception_activity_log`
--
ALTER TABLE `reception_activity_log`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;

--
-- AUTO_INCREMENT cho bảng `reception_intake`
--
ALTER TABLE `reception_intake`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `recruitment_candidates`
--
ALTER TABLE `recruitment_candidates`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT cho bảng `recruitment_candidate_events`
--
ALTER TABLE `recruitment_candidate_events`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `reviews`
--
ALTER TABLE `reviews`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `services`
--
ALTER TABLE `services`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `supplies`
--
ALTER TABLE `supplies`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `users`
--
ALTER TABLE `users`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=16;

--
-- AUTO_INCREMENT cho bảng `users_groups`
--
ALTER TABLE `users_groups`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `users_user_permissions`
--
ALTER TABLE `users_user_permissions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `work_schedules`
--
ALTER TABLE `work_schedules`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- Các ràng buộc cho các bảng đã đổ
--

--
-- Các ràng buộc cho bảng `administrative_records`
--
ALTER TABLE `administrative_records`
  ADD CONSTRAINT `fk_admin_records_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_admin_records_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`);

--
-- Các ràng buộc cho bảng `admin_login_guard`
--
ALTER TABLE `admin_login_guard`
  ADD CONSTRAINT `fk_admin_login_guard_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `admin_permissions`
--
ALTER TABLE `admin_permissions`
  ADD CONSTRAINT `fk_admin_permission_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `appointments`
--
ALTER TABLE `appointments`
  ADD CONSTRAINT `appointments_doctor_id_96635781_fk_users_id` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `appointments_patient_id_b2db55d3_fk_patients_id` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`);

--
-- Các ràng buộc cho bảng `assistant_appointment_assignments`
--
ALTER TABLE `assistant_appointment_assignments`
  ADD CONSTRAINT `fk_assignment_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `fk_assignment_assistant` FOREIGN KEY (`assistant_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `assistant_equipment_handover`
--
ALTER TABLE `assistant_equipment_handover`
  ADD CONSTRAINT `fk_handover_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `fk_handover_assistant` FOREIGN KEY (`assistant_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `assistant_equipment_handover_items`
--
ALTER TABLE `assistant_equipment_handover_items`
  ADD CONSTRAINT `fk_handover_item` FOREIGN KEY (`handover_id`) REFERENCES `assistant_equipment_handover` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `assistant_equipment_reports`
--
ALTER TABLE `assistant_equipment_reports`
  ADD CONSTRAINT `fk_equipment_report_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `fk_equipment_report_assistant` FOREIGN KEY (`assistant_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `assistant_preparation_tasks`
--
ALTER TABLE `assistant_preparation_tasks`
  ADD CONSTRAINT `fk_task_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `fk_task_assistant` FOREIGN KEY (`assistant_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `assistant_supply_reports`
--
ALTER TABLE `assistant_supply_reports`
  ADD CONSTRAINT `fk_supply_report_assistant` FOREIGN KEY (`assistant_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);

--
-- Các ràng buộc cho bảng `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);

--
-- Các ràng buộc cho bảng `django_admin_log`
--
ALTER TABLE `django_admin_log`
  ADD CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  ADD CONSTRAINT `django_admin_log_user_id_c564eba6_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `doctor_profiles`
--
ALTER TABLE `doctor_profiles`
  ADD CONSTRAINT `fk_doctor_profiles_user` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `doctor_reviews`
--
ALTER TABLE `doctor_reviews`
  ADD CONSTRAINT `fk_doctor_reviews_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_doctor_reviews_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_doctor_reviews_patient` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `doctor_services`
--
ALTER TABLE `doctor_services`
  ADD CONSTRAINT `fk_doctor_services_service` FOREIGN KEY (`service_id`) REFERENCES `services` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_doctor_services_user` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `employees`
--
ALTER TABLE `employees`
  ADD CONSTRAINT `fk_employees_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `internal_announcements`
--
ALTER TABLE `internal_announcements`
  ADD CONSTRAINT `fk_announcements_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `invoices`
--
ALTER TABLE `invoices`
  ADD CONSTRAINT `fk_invoice_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `fk_invoice_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_invoice_patient` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`);

--
-- Các ràng buộc cho bảng `invoice_items`
--
ALTER TABLE `invoice_items`
  ADD CONSTRAINT `fk_invoice_item_invoice` FOREIGN KEY (`invoice_id`) REFERENCES `invoices` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_invoice_item_service` FOREIGN KEY (`service_id`) REFERENCES `services` (`id`);

--
-- Các ràng buộc cho bảng `management_permissions`
--
ALTER TABLE `management_permissions`
  ADD CONSTRAINT `fk_management_permission_actor` FOREIGN KEY (`changed_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_management_permission_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `medical_records`
--
ALTER TABLE `medical_records`
  ADD CONSTRAINT `medical_records_appointment_id_3d2abcab_fk_appointments_id` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `medical_records_doctor_id_eac1d872_fk_users_id` FOREIGN KEY (`doctor_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `medical_records_patient_id_a9bed619_fk_patients_id` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`);

--
-- Các ràng buộc cho bảng `nurse_appointment_assignments`
--
ALTER TABLE `nurse_appointment_assignments`
  ADD CONSTRAINT `fk_nurse_assignment_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`),
  ADD CONSTRAINT `fk_nurse_assignment_manager` FOREIGN KEY (`assigned_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_nurse_assignment_user` FOREIGN KEY (`nurse_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `operational_tasks`
--
ALTER TABLE `operational_tasks`
  ADD CONSTRAINT `fk_operational_tasks_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_operational_tasks_emp` FOREIGN KEY (`assigned_to_employee_id`) REFERENCES `employees` (`id`);

--
-- Các ràng buộc cho bảng `patients`
--
ALTER TABLE `patients`
  ADD CONSTRAINT `patients_user_id_11c42fa7_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `patient_otp_codes`
--
ALTER TABLE `patient_otp_codes`
  ADD CONSTRAINT `fk_patient_otp_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `payments`
--
ALTER TABLE `payments`
  ADD CONSTRAINT `fk_payment_invoice` FOREIGN KEY (`invoice_id`) REFERENCES `invoices` (`id`),
  ADD CONSTRAINT `fk_payment_receiver` FOREIGN KEY (`received_by`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `purchase_requests`
--
ALTER TABLE `purchase_requests`
  ADD CONSTRAINT `fk_purchase_requests_requester` FOREIGN KEY (`requested_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_purchase_requests_reviewer` FOREIGN KEY (`reviewed_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_purchase_requests_supply` FOREIGN KEY (`supply_id`) REFERENCES `supplies` (`id`);

--
-- Các ràng buộc cho bảng `reception_activity_log`
--
ALTER TABLE `reception_activity_log`
  ADD CONSTRAINT `fk_reception_activity_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`) ON DELETE SET NULL,
  ADD CONSTRAINT `fk_reception_activity_user` FOREIGN KEY (`actor_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `reception_intake`
--
ALTER TABLE `reception_intake`
  ADD CONSTRAINT `fk_reception_intake_appointment` FOREIGN KEY (`appointment_id`) REFERENCES `appointments` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_reception_intake_user` FOREIGN KEY (`recorded_by`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `recruitment_candidate_events`
--
ALTER TABLE `recruitment_candidate_events`
  ADD CONSTRAINT `fk_recruitment_event_actor` FOREIGN KEY (`actor_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_recruitment_event_candidate` FOREIGN KEY (`candidate_id`) REFERENCES `recruitment_candidates` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `recruitment_review_permissions`
--
ALTER TABLE `recruitment_review_permissions`
  ADD CONSTRAINT `fk_recruitment_permission_actor` FOREIGN KEY (`changed_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_recruitment_permission_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `recruitment_room_slots`
--
ALTER TABLE `recruitment_room_slots`
  ADD CONSTRAINT `fk_recruitment_room_candidate` FOREIGN KEY (`candidate_id`) REFERENCES `recruitment_candidates` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `reviews`
--
ALTER TABLE `reviews`
  ADD CONSTRAINT `reviews_patient_id_0223ebbf_fk_patients_id` FOREIGN KEY (`patient_id`) REFERENCES `patients` (`id`),
  ADD CONSTRAINT `reviews_service_id_00992c02_fk_services_id` FOREIGN KEY (`service_id`) REFERENCES `services` (`id`);

--
-- Các ràng buộc cho bảng `users_groups`
--
ALTER TABLE `users_groups`
  ADD CONSTRAINT `users_groups_group_id_2f3517aa_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  ADD CONSTRAINT `users_groups_user_id_f500bee5_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `users_user_permissions`
--
ALTER TABLE `users_user_permissions`
  ADD CONSTRAINT `users_user_permissio_permission_id_6d08dcd2_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `users_user_permissions_user_id_92473840_fk_users_id` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`);

--
-- Các ràng buộc cho bảng `work_schedules`
--
ALTER TABLE `work_schedules`
  ADD CONSTRAINT `fk_work_schedules_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `fk_work_schedules_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
