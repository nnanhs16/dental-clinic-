"""Khởi tạo các bảng dữ liệu cho phân hệ Chủ phòng khám, Quản lý và Hành chính - Nhân sự."""

MANAGEMENT_TABLES_SQL = [
    """
    CREATE TABLE IF NOT EXISTS `employees` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `user_id` BIGINT NOT NULL,
        `employee_code` VARCHAR(20) NOT NULL,
        `full_name` VARCHAR(100) NOT NULL,
        `department` VARCHAR(80) NOT NULL,
        `position_title` VARCHAR(80) NOT NULL,
        `employment_type` VARCHAR(30) NOT NULL DEFAULT 'FULL_TIME',
        `contract_status` VARCHAR(30) NOT NULL DEFAULT 'ACTIVE',
        `hire_date` DATE DEFAULT NULL,
        `base_salary` DECIMAL(14,0) NOT NULL DEFAULT 0,
        `phone_number` VARCHAR(15) DEFAULT NULL,
        `email` VARCHAR(254) DEFAULT NULL,
        `address` TEXT DEFAULT NULL,
        `admin_document_note` LONGTEXT DEFAULT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        UNIQUE KEY `uq_employees_user_id` (`user_id`),
        UNIQUE KEY `uq_employees_code` (`employee_code`),
        CONSTRAINT `fk_employees_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS `work_schedules` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `employee_id` BIGINT NOT NULL,
        `work_date` DATE NOT NULL,
        `shift_name` VARCHAR(40) NOT NULL,
        `start_time` VARCHAR(10) NOT NULL,
        `end_time` VARCHAR(10) NOT NULL,
        `room_or_area` VARCHAR(80) NOT NULL DEFAULT '',
        `assigned_task` VARCHAR(200) NOT NULL DEFAULT '',
        `status` VARCHAR(20) NOT NULL DEFAULT 'SCHEDULED',
        `note` TEXT DEFAULT NULL,
        `created_by` BIGINT DEFAULT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        KEY `idx_work_schedules_emp_date` (`employee_id`, `work_date`),
        CONSTRAINT `fk_work_schedules_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`),
        CONSTRAINT `fk_work_schedules_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS `operational_tasks` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `title` VARCHAR(150) NOT NULL,
        `description` LONGTEXT NOT NULL,
        `assigned_to_employee_id` BIGINT DEFAULT NULL,
        `created_by` BIGINT NOT NULL,
        `priority` VARCHAR(20) NOT NULL DEFAULT 'MEDIUM',
        `status` VARCHAR(20) NOT NULL DEFAULT 'PENDING',
        `due_date` DATETIME(6) DEFAULT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        KEY `idx_operational_tasks_status` (`status`),
        CONSTRAINT `fk_operational_tasks_emp` FOREIGN KEY (`assigned_to_employee_id`) REFERENCES `employees` (`id`),
        CONSTRAINT `fk_operational_tasks_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS `supplies` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `supply_code` VARCHAR(30) NOT NULL,
        `name` VARCHAR(150) NOT NULL,
        `category` VARCHAR(60) NOT NULL,
        `unit` VARCHAR(30) NOT NULL,
        `quantity` INT NOT NULL DEFAULT 0,
        `min_quantity` INT NOT NULL DEFAULT 10,
        `unit_price` DECIMAL(14,0) NOT NULL DEFAULT 0,
        `supplier_name` VARCHAR(150) NOT NULL DEFAULT '',
        `status` VARCHAR(20) NOT NULL DEFAULT 'AVAILABLE',
        `note` TEXT DEFAULT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        UNIQUE KEY `uq_supplies_code` (`supply_code`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS `purchase_requests` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `request_code` VARCHAR(30) NOT NULL,
        `supply_id` BIGINT DEFAULT NULL,
        `item_name` VARCHAR(150) NOT NULL,
        `category` VARCHAR(60) NOT NULL DEFAULT 'Vật tư tiêu hao',
        `unit` VARCHAR(30) NOT NULL DEFAULT 'Cái',
        `requested_quantity` INT NOT NULL,
        `estimated_unit_price` DECIMAL(14,0) NOT NULL DEFAULT 0,
        `total_estimated_cost` DECIMAL(16,0) NOT NULL DEFAULT 0,
        `reason` LONGTEXT NOT NULL,
        `urgency` VARCHAR(20) NOT NULL DEFAULT 'NORMAL',
        `status` VARCHAR(20) NOT NULL DEFAULT 'PENDING',
        `requested_by` BIGINT NOT NULL,
        `reviewed_by` BIGINT DEFAULT NULL,
        `review_note` TEXT DEFAULT NULL,
        `reviewed_at` DATETIME(6) DEFAULT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        UNIQUE KEY `uq_purchase_requests_code` (`request_code`),
        KEY `idx_purchase_requests_status` (`status`),
        CONSTRAINT `fk_purchase_requests_supply` FOREIGN KEY (`supply_id`) REFERENCES `supplies` (`id`),
        CONSTRAINT `fk_purchase_requests_requester` FOREIGN KEY (`requested_by`) REFERENCES `users` (`id`),
        CONSTRAINT `fk_purchase_requests_reviewer` FOREIGN KEY (`reviewed_by`) REFERENCES `users` (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS `internal_announcements` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `title` VARCHAR(200) NOT NULL,
        `content` LONGTEXT NOT NULL,
        `category` VARCHAR(40) NOT NULL DEFAULT 'GENERAL',
        `target_role` VARCHAR(40) NOT NULL DEFAULT 'ALL',
        `is_pinned` TINYINT(1) NOT NULL DEFAULT 0,
        `status` VARCHAR(20) NOT NULL DEFAULT 'PUBLISHED',
        `created_by` BIGINT NOT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        KEY `idx_announcements_status_pinned` (`status`, `is_pinned`),
        CONSTRAINT `fk_announcements_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS `administrative_records` (
        `id` BIGINT NOT NULL AUTO_INCREMENT,
        `record_code` VARCHAR(30) NOT NULL,
        `title` VARCHAR(200) NOT NULL,
        `record_type` VARCHAR(50) NOT NULL,
        `employee_id` BIGINT DEFAULT NULL,
        `effective_date` DATE DEFAULT NULL,
        `expiry_date` DATE DEFAULT NULL,
        `status` VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
        `content` LONGTEXT NOT NULL,
        `created_by` BIGINT NOT NULL,
        `created_at` DATETIME(6) NOT NULL,
        `updated_at` DATETIME(6) NOT NULL,
        PRIMARY KEY (`id`),
        UNIQUE KEY `uq_admin_records_code` (`record_code`),
        CONSTRAINT `fk_admin_records_employee` FOREIGN KEY (`employee_id`) REFERENCES `employees` (`id`),
        CONSTRAINT `fk_admin_records_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
]


def ensure_management_schema(cursor):
    """Tạo các bảng quản trị và điều hành nếu chưa tồn tại trong database."""
    for statement in MANAGEMENT_TABLES_SQL:
        cursor.execute(statement)
