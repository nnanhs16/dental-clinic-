CREATE TABLE IF NOT EXISTS recruitment_candidates (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(254) NOT NULL,
    phone VARCHAR(25) NOT NULL,
    position VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'NEW',
    interview_at DATETIME NULL,
    interviewer_id BIGINT NULL,
    interview_location VARCHAR(160) NULL,
    interview_note VARCHAR(500) NULL,
    submitted_at DATETIME(6) NULL,
    reviewed_by BIGINT NULL,
    reviewed_at DATETIME(6) NULL,
    review_note VARCHAR(500) NULL,
    version INT NOT NULL DEFAULT 1,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    UNIQUE KEY uq_recruitment_interview (interviewer_id, interview_at),
    KEY idx_recruitment_status (status, id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS recruitment_candidate_events (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    candidate_id BIGINT NOT NULL,
    actor_id BIGINT NOT NULL,
    action VARCHAR(24) NOT NULL,
    status VARCHAR(20) NOT NULL,
    occurred_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    KEY idx_recruitment_event_candidate (candidate_id, id),
    CONSTRAINT fk_recruitment_event_candidate FOREIGN KEY (candidate_id)
        REFERENCES recruitment_candidates(id) ON DELETE CASCADE,
    CONSTRAINT fk_recruitment_event_actor FOREIGN KEY (actor_id)
        REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS recruitment_review_permissions (
    user_id BIGINT PRIMARY KEY,
    can_review BOOLEAN NOT NULL,
    changed_by BIGINT NOT NULL,
    changed_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    CONSTRAINT fk_recruitment_permission_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_recruitment_permission_actor FOREIGN KEY (changed_by)
        REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS recruitment_room_slots (
    candidate_id BIGINT PRIMARY KEY,
    slot_at DATETIME NOT NULL,
    room_key VARCHAR(160) NOT NULL,
    UNIQUE KEY uq_recruitment_room_slot (slot_at,room_key),
    CONSTRAINT fk_recruitment_room_candidate FOREIGN KEY (candidate_id)
        REFERENCES recruitment_candidates(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS management_permissions (
    user_id BIGINT NOT NULL,
    permission_code VARCHAR(24) NOT NULL,
    allowed BOOLEAN NOT NULL,
    changed_by BIGINT NOT NULL,
    changed_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    PRIMARY KEY (user_id, permission_code),
    CONSTRAINT fk_management_permission_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_management_permission_actor FOREIGN KEY (changed_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
