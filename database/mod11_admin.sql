CREATE TABLE IF NOT EXISTS admin_settings (
    setting_key VARCHAR(40) PRIMARY KEY,
    setting_value INT NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS admin_permissions (
    user_id BIGINT NOT NULL,
    permission_code VARCHAR(30) NOT NULL,
    PRIMARY KEY (user_id, permission_code),
    CONSTRAINT fk_admin_permission_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS admin_catalog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(40) NOT NULL,
    label VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE KEY uq_admin_catalog_label (category, label)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS admin_audit (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    occurred_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    user_id BIGINT NULL,
    action VARCHAR(80) NOT NULL,
    outcome VARCHAR(10) NOT NULL,
    target VARCHAR(100) NULL,
    KEY idx_admin_audit_time (occurred_at),
    KEY idx_admin_audit_actor (user_id, occurred_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS admin_login_guard (
    user_id BIGINT PRIMARY KEY,
    failures INT NOT NULL,
    window_started_at DATETIME(6) NOT NULL,
    locked_until DATETIME(6) NULL,
    CONSTRAINT fk_admin_login_guard_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
