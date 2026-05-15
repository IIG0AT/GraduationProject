CREATE DATABASE IF NOT EXISTS medical_image_ai
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE medical_image_ai;

CREATE TABLE IF NOT EXISTS user (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(50) NOT NULL UNIQUE,
  password VARCHAR(100) NOT NULL,
  name VARCHAR(50) NOT NULL,
  role VARCHAR(30) NOT NULL DEFAULT 'doctor',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS patient (
  id INT PRIMARY KEY,
  patient_no VARCHAR(50) NOT NULL DEFAULT '',
  name VARCHAR(50) NOT NULL,
  gender VARCHAR(10) NOT NULL DEFAULT '',
  age INT NULL,
  phone VARCHAR(30) NOT NULL DEFAULT '',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_patient_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS image_record (
  id INT PRIMARY KEY,
  patient_id INT NOT NULL,
  image_path VARCHAR(255) NOT NULL,
  heatmap_path VARCHAR(255) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_image_record_patient_id (patient_id),
  INDEX idx_image_record_created_at (created_at),
  CONSTRAINT fk_image_record_patient
    FOREIGN KEY (patient_id) REFERENCES patient(id)
    ON UPDATE CASCADE
    ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ai_result (
  id INT PRIMARY KEY AUTO_INCREMENT,
  record_id INT NOT NULL UNIQUE,
  result VARCHAR(50) NOT NULL,
  confidence FLOAT NOT NULL,
  model_name VARCHAR(100) NOT NULL DEFAULT 'Mock-DenseNet121',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_ai_result_record_id (record_id),
  CONSTRAINT fk_ai_result_image_record
    FOREIGN KEY (record_id) REFERENCES image_record(id)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS diagnosis_report (
  id INT PRIMARY KEY AUTO_INCREMENT,
  record_id INT NOT NULL UNIQUE,
  report_text TEXT NOT NULL,
  doctor_note TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_diagnosis_report_record_id (record_id),
  CONSTRAINT fk_diagnosis_report_image_record
    FOREIGN KEY (record_id) REFERENCES image_record(id)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

