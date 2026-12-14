-- Additive schema for assistant equipment and supply reports.
-- These tables are already present in the current database dump; IF NOT EXISTS
-- also allows older installations to apply this migration safely.

CREATE TABLE IF NOT EXISTS assistant_equipment_reports (
  id BIGINT NOT NULL AUTO_INCREMENT,
  assistant_id BIGINT NOT NULL,
  appointment_id BIGINT DEFAULT NULL,
  equipment_name VARCHAR(150) NOT NULL,
  report_type ENUM('MISSING','DAMAGED') NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  description TEXT NOT NULL,
  status ENUM('PENDING','PROCESSING','RESOLVED','REJECTED') NOT NULL DEFAULT 'PENDING',
  resolution_note TEXT DEFAULT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_assistant_equipment_report_user_created (assistant_id, created_at),
  KEY idx_assistant_equipment_report_status_created (status, created_at),
  KEY idx_assistant_equipment_report_appointment (appointment_id),
  CONSTRAINT fk_assistant_equipment_report_user
    FOREIGN KEY (assistant_id) REFERENCES users (id),
  CONSTRAINT fk_assistant_equipment_report_appointment
    FOREIGN KEY (appointment_id) REFERENCES appointments (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS assistant_equipment_handover (
  id BIGINT NOT NULL AUTO_INCREMENT,
  assistant_id BIGINT NOT NULL,
  appointment_id BIGINT DEFAULT NULL,
  handover_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  receiver_name VARCHAR(150) NOT NULL,
  handover_note TEXT DEFAULT NULL,
  status ENUM('DRAFT','COMPLETED','CANCELLED') NOT NULL DEFAULT 'DRAFT',
  confirmed_at DATETIME DEFAULT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_assistant_equipment_handover_user_created (assistant_id, created_at),
  KEY idx_assistant_equipment_handover_appointment (appointment_id),
  CONSTRAINT fk_assistant_equipment_handover_user
    FOREIGN KEY (assistant_id) REFERENCES users (id),
  CONSTRAINT fk_assistant_equipment_handover_appointment
    FOREIGN KEY (appointment_id) REFERENCES appointments (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS assistant_equipment_handover_items (
  id BIGINT NOT NULL AUTO_INCREMENT,
  handover_id BIGINT NOT NULL,
  equipment_name VARCHAR(150) NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  condition_status ENUM('GOOD','NEEDS_CLEANING','DAMAGED','MISSING') NOT NULL DEFAULT 'GOOD',
  note TEXT DEFAULT NULL,
  PRIMARY KEY (id),
  KEY idx_assistant_equipment_handover_items_parent (handover_id),
  CONSTRAINT fk_assistant_equipment_handover_items_parent
    FOREIGN KEY (handover_id) REFERENCES assistant_equipment_handover (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS assistant_supply_reports (
  id BIGINT NOT NULL AUTO_INCREMENT,
  assistant_id BIGINT NOT NULL,
  supply_name VARCHAR(150) NOT NULL,
  current_quantity INT NOT NULL DEFAULT 0,
  minimum_quantity INT NOT NULL DEFAULT 0,
  requested_quantity INT NOT NULL DEFAULT 0,
  unit VARCHAR(30) NOT NULL,
  report_type ENUM('LOW_STOCK','OUT_OF_STOCK','RESTOCK') NOT NULL DEFAULT 'LOW_STOCK',
  description TEXT DEFAULT NULL,
  status ENUM('PENDING','PROCESSING','COMPLETED','REJECTED') NOT NULL DEFAULT 'PENDING',
  resolution_note TEXT DEFAULT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_assistant_supply_report_user_created (assistant_id, created_at),
  KEY idx_assistant_supply_report_status_created (status, created_at),
  CONSTRAINT fk_assistant_supply_report_user
    FOREIGN KEY (assistant_id) REFERENCES users (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
