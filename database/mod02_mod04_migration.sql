-- Migration bổ sung cho MOD-02 (Lễ tân) và MOD-04 (Y tá).
-- Chạy một lần trên database dental_clinic hiện có. Không drop dữ liệu cũ.
CREATE TABLE IF NOT EXISTS reception_intake (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    appointment_id BIGINT NOT NULL UNIQUE,
    preparation_status VARCHAR(20) NOT NULL DEFAULT 'NOT_STARTED',
    temperature VARCHAR(20) NULL,
    blood_pressure VARCHAR(30) NULL,
    initial_note TEXT NOT NULL,
    recorded_by BIGINT NOT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_reception_intake_appointment FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE CASCADE,
    CONSTRAINT fk_reception_intake_user FOREIGN KEY (recorded_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS reception_activity_log (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    actor_id BIGINT NOT NULL,
    appointment_id BIGINT NULL,
    action VARCHAR(50) NOT NULL,
    details TEXT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX idx_reception_activity_appointment (appointment_id),
    INDEX idx_reception_activity_actor (actor_id),
    CONSTRAINT fk_reception_activity_user FOREIGN KEY (actor_id) REFERENCES users(id),
    CONSTRAINT fk_reception_activity_appointment FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS nurse_appointment_assignments (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    nurse_id BIGINT NOT NULL,
    appointment_id BIGINT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ASSIGNED',
    assigned_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    UNIQUE KEY uq_nurse_appointment (nurse_id, appointment_id),
    CONSTRAINT fk_nurse_assignment_user FOREIGN KEY (nurse_id) REFERENCES users(id),
    CONSTRAINT fk_nurse_assignment_appointment FOREIGN KEY (appointment_id)
        REFERENCES appointments(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
